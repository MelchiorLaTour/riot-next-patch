"""Cloud collector: Ranked Solo/Duo junglers from the last 4 patches -> BigQuery.

Runs on GitHub Actions (see .github/workflows/collect.yml), never on a laptop.
Each run: seed players from every rank tier (league-v4, NA), pull their queue-420 games
from the last 60 days, skip anything already in match_log, drop remakes and games older
than the newest 4 patches, write jungler / ban / match rows to BigQuery, stop before the
time budget. Raw match files are never stored.

Env: RIOT_API_KEY, GCP_PROJECT (GitHub secrets), RUN_HOURS (optional time budget).
"""
import os
import random
import time
from datetime import datetime, timedelta, timezone

import requests
from google.cloud import bigquery

from extract import SCHEMAS, is_remake, patch_of, rows

KEY = os.environ["RIOT_API_KEY"]
PROJECT = os.environ["GCP_PROJECT"]
DATASET = "lol_jungle"
BUDGET = float(os.environ.get("RUN_HOURS", 5.3)) * 3600
MATCH = "https://americas.api.riotgames.com/lol/match/v5/matches"
LEAGUE = "https://na1.api.riotgames.com/lol/league/v4"
TIERS = ["IRON", "BRONZE", "SILVER", "GOLD", "PLATINUM", "EMERALD", "DIAMOND", "MASTER+"]
IDS_PER_PLAYER = 5
FLUSH_EVERY = 200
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
    patches = []
    for v in versions:
        p = patch_of(v)
        if p not in patches:
            patches.append(p)
        if len(patches) == 4:
            break
    base = f"https://ddragon.leagueoflegends.com/cdn/{versions[0]}/data/en_US"
    items = {int(k): v["name"] for k, v in requests.get(f"{base}/item.json", timeout=20).json()["data"].items()}
    champs = {int(c["key"]): c["id"] for c in requests.get(f"{base}/champion.json", timeout=20).json()["data"].values()}
    return set(patches), items, champs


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
    patches, items, champs = ddragon()
    print(f"start: {len(seen)} matches already logged; patches in scope {sorted(patches)}", flush=True)

    buf = {t: [] for t in SCHEMAS}
    stats = {"kept": 0, "remake": 0, "old_patch": 0, "not_420": 0, "error": 0}
    since = int((datetime.now(timezone.utc) - timedelta(days=60)).timestamp())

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

    pools = {t: [] for t in TIERS}
    while time.time() - START < BUDGET:
        for tier in TIERS:
            if time.time() - START >= BUDGET:
                break
            if not pools[tier]:
                pools[tier] = seed_players(tier)
                if not pools[tier]:
                    continue
            puuid = pools[tier].pop()
            ids = get(f"{MATCH}/by-puuid/{puuid}/ids",
                      {"queue": 420, "startTime": since, "count": IDS_PER_PLAYER}) or []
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
                elif patch_of(info["gameVersion"]) not in patches:
                    log(mid, "old_patch")
                elif is_remake(info):
                    log(mid, "remake")
                else:
                    timeline = get(f"{MATCH}/{mid}/timeline")
                    tier_label = "Master+" if tier == "MASTER+" else tier.title()
                    m, js, bans = rows(match, timeline, tier_label, items, champs)
                    buf["matches"].append(m)
                    buf["junglers"] += js
                    buf["bans"] += bans
                    log(mid, "kept")
                if len(buf["match_log"]) >= FLUSH_EVERY:
                    flush()
                    print(f"{(time.time() - START) / 60:.0f} min: {stats} calls={calls}", flush=True)
    flush()
    print(f"done: {stats} calls={calls}", flush=True)


if __name__ == "__main__":
    main()
