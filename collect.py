"""Cloud collector: Ranked Solo/Duo junglers from patches 26.20-26.23 -> BigQuery.

Runs on GitHub Actions (see .github/workflows/collect.yml), never on a laptop.
Each run: seed players from every rank tier (league-v4, NA), pull their queue-420 games
from one patch window at a time, skip anything already in match_log, drop remakes and games
outside the pinned patches, write jungler / ban / match rows to BigQuery, and stop at the
time budget or once every tier x patch cell has its TARGETS count. Raw match files are never stored.

Env: RIOT_API_KEY, GCP_PROJECT (GitHub secrets), RUN_HOURS (optional time budget).
"""
import os
from pathlib import Path
import random
import time
from datetime import datetime, timezone

import requests
from google.cloud import bigquery

from extract import SCHEMAS, is_remake, item_rows, patch_of, rows

KEY = os.environ["RIOT_API_KEY"]
PROJECT = os.environ["GCP_PROJECT"]
DATASET = "lol_jungle"
BUDGET = float(os.environ.get("RUN_HOURS", 5.3)) * 3600
MATCH = "https://americas.api.riotgames.com/lol/match/v5/matches"
LEAGUE = "https://na1.api.riotgames.com/lol/league/v4"
TIERS = ["IRON", "BRONZE", "SILVER", "GOLD", "PLATINUM", "EMERALD", "DIAMOND", "MASTER+"]
IDS_PER_PLAYER = 5
FLUSH_EVERY = 200
# Release dates are in reference/patch_dates.csv (from the LoL wiki). A window runs from one release to the next.
RELEASES = """26.1 2026-01-08
26.2 2026-01-22
26.3 2026-02-04
26.4 2026-02-18
26.5 2026-03-04
26.6 2026-03-18
26.7 2026-04-01
26.8 2026-04-14
26.9 2026-04-29
26.10 2026-05-13
26.11 2026-05-28
26.12 2026-06-10
26.13 2026-06-24
26.14 2026-07-15
26.15 2026-07-29
26.16 2026-08-12
26.17 2026-08-26
26.18 2026-09-10
26.19 2026-09-23
26.20 2026-10-07
26.21 2026-10-21
26.22 2026-11-04
26.23 2026-11-18
26.24 2026-12-08""".split("\n")
_dates = [(r.split()[0], datetime.strptime(r.split()[1], "%Y-%m-%d")) for r in RELEASES]
# Patches 26.1-26.23 only: 26.24 is the patch we design, so it is never collected.
WINDOWS = {p: (d, _dates[i + 1][1]) for i, (p, d) in enumerate(_dates[:-1])}
# Matches wanted per tier x patch. 26.20-26.23 are done (750); the 2026 history is lighter.
TARGETS = {p: 750 if p in ("26.20", "26.21", "26.22", "26.23") else 300 for p in WINDOWS}
STUDY = ("26.20", "26.21", "26.22", "26.23")
PACE = 1.25  # personal key: 100 requests / 2 minutes
START = time.time()
calls = 0
_last = 0.0


def get(url, params=None):
    """Paced GET; honours Retry-After on 429. Returns JSON or None. Never logs the key."""
    global calls, _last
    for attempt in range(4):
        wait = PACE - (time.time() - _last)
        if wait > 0:
            time.sleep(wait)
        _last = time.time()
        calls += 1
        try:
            r = requests.get(url, headers={"X-Riot-Token": KEY}, params=params, timeout=15)
        except requests.RequestException:
            time.sleep(2 ** attempt)
            continue
        if r.status_code == 200:
            return r.json()
        if r.status_code == 429:
            time.sleep(int(r.headers.get("Retry-After", 0)) or 2 ** (attempt + 1))
            continue
        if r.status_code in (401, 403):
            raise SystemExit("Riot rejected the API key (401/403).")
        return None
    return None


def ddragon():
    versions = requests.get("https://ddragon.leagueoflegends.com/api/versions.json", timeout=20).json()
    base = f"https://ddragon.leagueoflegends.com/cdn/{versions[0]}/data/en_US"
    raw_items = requests.get(f"{base}/item.json", timeout=20).json()["data"]
    items = {int(k): v["name"] for k, v in raw_items.items()}
    # Heuristic: a completed Summoner's Rift item has nothing to build into and costs 2000+ gold;
    # boots and consumables are not core items.
    completed = {int(k) for k, v in raw_items.items()
                 if not v.get("into") and v.get("gold", {}).get("purchasable") and v["gold"]["total"] >= 2000
                 and v.get("maps", {}).get("11") and "Boots" not in v.get("tags", [])
                 and "Consumable" not in v.get("tags", [])}
    champs = {int(c["key"]): c["id"] for c in requests.get(f"{base}/champion.json", timeout=20).json()["data"].values()}
    return items, champs, completed


def seed_players(tier):
    if tier == "MASTER+":
        out = []
        for league in ("challengerleagues", "grandmasterleagues", "masterleagues"):
            out += [e["puuid"] for e in (get(f"{LEAGUE}/{league}/by-queue/RANKED_SOLO_5x5") or {}).get("entries", [])]
    else:
        div = random.choice(["I", "II", "III", "IV"])
        out = [e["puuid"] for e in get(f"{LEAGUE}/entries/RANKED_SOLO_5x5/{tier}/{div}",
                                        {"page": random.randint(1, 5)}) or []]
    random.shuffle(out)
    return [p for p in out if p]


def main():
    bq = bigquery.Client(project=PROJECT)
    seen = {r.match_id for r in bq.query(f"SELECT match_id FROM `{PROJECT}.{DATASET}.match_log`").result()}
    items, champs, completed = ddragon()
    count = {(r.rank_tier, r.patch): r.n for r in bq.query(
        f"SELECT rank_tier, patch, COUNT(*) n FROM `{PROJECT}.{DATASET}.matches` GROUP BY 1, 2").result()}
    print(f"start: {len(seen)} matches already logged; patches in scope {sorted(WINDOWS)}", flush=True)

    buf = {t: [] for t in SCHEMAS}
    stats = {"kept": 0, "remake": 0, "old_patch": 0, "not_420": 0, "error": 0}

    def flush():
        for table, data in buf.items():
            if data:
                cfg = bigquery.LoadJobConfig(schema=[bigquery.SchemaField(n, t) for n, t in SCHEMAS[table]],
                                             write_disposition="WRITE_APPEND")
                bq.load_table_from_json(data, f"{PROJECT}.{DATASET}.{table}", job_config=cfg).result()
                data.clear()

    def log(mid, status):
        seen.add(mid)
        stats[status] += 1
        buf["match_log"].append({"match_id": mid, "status": status,
                                 "seen_at": datetime.now(timezone.utc).isoformat()})

    # Phase 1: core items for the games of the dossier champions (needs match + timeline, 2 calls each).
    focus = [c.strip() for c in Path("reference/dossier_champions.txt").read_text().split() if c.strip()]
    try:
        todo = [r.match_id for r in bq.query(
            f"SELECT DISTINCT match_id FROM `{PROJECT}.{DATASET}.junglers` "
            f"WHERE patch IN ('26.20','26.21','26.22','26.23') AND LOWER(champion) IN UNNEST(@c) "
            f"AND match_id NOT IN (SELECT match_id FROM `{PROJECT}.{DATASET}.jungler_items`)",
            job_config=bigquery.QueryJobConfig(query_parameters=[bigquery.ArrayQueryParameter("c", "STRING", focus)])
        ).result()]
    except Exception:   # table not created yet: everything is still to do
        todo = [r.match_id for r in bq.query(
            f"SELECT DISTINCT match_id FROM `{PROJECT}.{DATASET}.junglers` "
            f"WHERE patch IN ('26.20','26.21','26.22','26.23') AND LOWER(champion) IN UNNEST(@c)",
            job_config=bigquery.QueryJobConfig(query_parameters=[bigquery.ArrayQueryParameter("c", "STRING", focus)])
        ).result()]
    random.shuffle(todo)
    print(f"items backfill: {len(todo)} matches to do", flush=True)
    for n, mid in enumerate(todo):
        if time.time() - START >= BUDGET:
            break
        match, timeline = get(f"{MATCH}/{mid}"), get(f"{MATCH}/{mid}/timeline")
        rows_ = item_rows(match, timeline, completed, items) if match else []
        # A marker row when the match cannot be fetched, so it is not retried every day.
        buf["jungler_items"] += rows_ or [{"match_id": mid, "champion": "", "core_items": "", "final_items": ""}]
        if (n + 1) % 200 == 0:
            flush()
            print(f"{(time.time() - START) / 60:.0f} min: items backfill {n + 1}/{len(todo)}", flush=True)
    flush()

    pools = {t: [] for t in TIERS}
    def full():
        return all(count.get(("Master+" if t == "MASTER+" else t.title(), p), 0) >= TARGETS[p]
                   for t in TIERS for p in WINDOWS)

    while time.time() - START < BUDGET and not full():
        for tier in TIERS:
            if time.time() - START >= BUDGET:
                break
            label = "Master+" if tier == "MASTER+" else tier.title()
            short = [p for p in WINDOWS if count.get((label, p), 0) < TARGETS[p]]
            if not short:
                continue
            patch = max(short, key=lambda p: int(p.split(".")[1]))  # newest first, so whole patches finish early
            first, last = (int(d.replace(tzinfo=timezone.utc).timestamp()) for d in WINDOWS[patch])
            if not pools[tier]:
                pools[tier] = seed_players(tier)
                if not pools[tier]:
                    continue
            puuid = pools[tier].pop()
            ids = get(f"{MATCH}/by-puuid/{puuid}/ids",
                      {"queue": 420, "startTime": first, "endTime": last, "count": IDS_PER_PLAYER}) or []
            for mid in ids:
                if mid in seen:
                    continue
                match = get(f"{MATCH}/{mid}")
                if not match:
                    stats["error"] += 1
                    continue
                info = match["info"]
                if info.get("queueId") != 420:
                    log(mid, "not_420")
                elif patch_of(info["gameVersion"]) not in WINDOWS:
                    log(mid, "old_patch")
                elif is_remake(info):
                    log(mid, "remake")
                else:
                    # History patches only need win rates, so they skip the timeline call (twice as fast).
                    timeline = get(f"{MATCH}/{mid}/timeline") if patch_of(info["gameVersion"]) in STUDY else None
                    m, js, bans = rows(match, timeline, label, items, champs)
                    count[(label, m["patch"])] = count.get((label, m["patch"]), 0) + 1
                    buf["matches"].append(m)
                    buf["junglers"] += js
                    buf["bans"] += bans
                    if timeline:
                        buf["jungler_items"] += item_rows(match, timeline, completed, items)
                    log(mid, "kept")
                if len(buf["match_log"]) >= FLUSH_EVERY:
                    flush()
                    print(f"{(time.time() - START) / 60:.0f} min: {stats} calls={calls}", flush=True)
    flush()
    print(f"done: {stats} calls={calls}", flush=True)


if __name__ == "__main__":
    main()
