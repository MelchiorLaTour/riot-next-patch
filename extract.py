"""Turn one Riot match + timeline into BigQuery rows. Shared by collect.py and load_local.py.

Jungler = a player carrying Smite (summoner spell 11), whatever lane Riot assigned.
Remakes (Riot's early-surrender flag) are never turned into rows.
"""
from datetime import datetime, timezone

SMITE = 11
ROLES = {"TOP": "Top", "JUNGLE": "Jungle", "MIDDLE": "Mid", "BOTTOM": "ADC", "UTILITY": "Support"}

# BigQuery schemas (name, type). Used to create the tables and for load jobs.
SCHEMAS = {
    "matches": [("match_id", "STRING"), ("patch", "STRING"), ("game_version", "STRING"),
                ("game_start", "TIMESTAMP"), ("game_date", "DATE"), ("queue_id", "INTEGER"),
                ("duration_s", "INTEGER"), ("winning_team", "INTEGER"), ("rank_tier", "STRING"),
                ("surrender", "BOOLEAN")],
    "junglers": [("match_id", "STRING"), ("patch", "STRING"), ("rank_tier", "STRING"), ("team_id", "INTEGER"),
                 ("champion", "STRING"), ("team_position", "STRING"), ("win", "BOOLEAN"),
                 ("kills", "INTEGER"), ("deaths", "INTEGER"), ("assists", "INTEGER"),
                 ("gold_earned", "INTEGER"), ("total_cs", "INTEGER"), ("damage_to_champions", "INTEGER"),
                 ("gold_15", "INTEGER"), ("cs_15", "INTEGER"), ("xp_15", "INTEGER"), ("gold_diff_15", "INTEGER"),
                 ("first_item_id", "INTEGER"), ("first_item_name", "STRING")],
    "bans": [("match_id", "STRING"), ("patch", "STRING"), ("rank_tier", "STRING"), ("team_id", "INTEGER"),
             ("champion_id", "INTEGER"), ("champion", "STRING")],
    # Every match we looked at, kept or not, so no run downloads it twice.
    # Core items (first three completed items bought) and final completed items, per jungler.
    "jungler_items": [("match_id", "STRING"), ("champion", "STRING"), ("core_items", "STRING"),
                      ("final_items", "STRING")],
    "match_log": [("match_id", "STRING"), ("status", "STRING"), ("seen_at", "TIMESTAMP")],
}


def patch_of(game_version):
    # The API reports 2026 patches as 16.x (verified 2026-12-01: 16.23 = patch 26.23).
    major, minor = game_version.split(".")[:2]
    return f"{int(major) + 10}.{minor}"


def is_remake(info):
    return any(p.get("gameEndedInEarlySurrender") for p in info["participants"])


def rows(match, timeline, tier, item_names, champ_names):
    info = match["info"]
    mid = match["metadata"]["matchId"]
    patch = patch_of(info["gameVersion"])
    start = datetime.fromtimestamp(info["gameStartTimestamp"] / 1000, timezone.utc)
    winner = next((t["teamId"] for t in info.get("teams", []) if t.get("win")), None)
    m = {"match_id": mid, "patch": patch, "game_version": info["gameVersion"], "game_start": start.isoformat(),
         "game_date": start.date().isoformat(), "queue_id": info["queueId"], "duration_s": info.get("gameDuration"),
         "winning_team": winner, "rank_tier": tier,
         "surrender": any(p.get("gameEndedInSurrender") for p in info["participants"])}

    frame15, first_item = None, {}
    if timeline:
        frames = timeline["info"]["frames"]
        if len(frames) > 15:
            frame15 = frames[15]["participantFrames"]
        for frame in frames:
            for ev in frame.get("events", []):
                if ev.get("type") == "ITEM_PURCHASED" and ev["participantId"] not in first_item:
                    first_item[ev["participantId"]] = ev["itemId"]

    junglers = []
    for p in info["participants"]:
        if SMITE not in (p.get("summoner1Id"), p.get("summoner2Id")):
            continue
        pf = frame15.get(str(p["participantId"])) if frame15 else None
        fid = first_item.get(p["participantId"])
        junglers.append({
            "match_id": mid, "patch": patch, "rank_tier": tier, "team_id": p["teamId"],
            "champion": p.get("championName"), "team_position": ROLES.get(p.get("teamPosition") or ""),
            "win": bool(p["win"]), "kills": p.get("kills"), "deaths": p.get("deaths"), "assists": p.get("assists"),
            "gold_earned": p.get("goldEarned"),
            "total_cs": p.get("totalMinionsKilled", 0) + p.get("neutralMinionsKilled", 0),
            "damage_to_champions": p.get("totalDamageDealtToChampions"),
            "gold_15": pf.get("totalGold") if pf else None,
            "cs_15": pf.get("minionsKilled", 0) + pf.get("jungleMinionsKilled", 0) if pf else None,
            "xp_15": pf.get("xp") if pf else None, "gold_diff_15": None,
            "first_item_id": fid, "first_item_name": item_names.get(fid)})
    # Gold lead at 15 over the enemy jungler, only when there is exactly one per team.
    by_team = {}
    for j in junglers:
        by_team.setdefault(j["team_id"], []).append(j)
    if len(by_team) == 2 and all(len(v) == 1 for v in by_team.values()):
        a, b = (v[0] for v in by_team.values())
        if a["gold_15"] is not None and b["gold_15"] is not None:
            a["gold_diff_15"], b["gold_diff_15"] = a["gold_15"] - b["gold_15"], b["gold_15"] - a["gold_15"]

    bans = [{"match_id": mid, "patch": patch, "rank_tier": tier, "team_id": t["teamId"],
             "champion_id": b["championId"], "champion": champ_names.get(b["championId"])}
            for t in info.get("teams", []) for b in t.get("bans", []) if b["championId"] > 0]
    return m, junglers, bans


def item_rows(match, timeline, completed, item_names):
    """Core items = the first three completed items a jungler bought, in purchase order.

    A "completed" item is one in `completed` (see collect.completed_items). Undone purchases are
    removed. Final items = completed items in the end-of-game inventory (trinket slot excluded).
    """
    mid = match["metadata"]["matchId"]
    bought = {}
    if timeline:
        for frame in timeline["info"]["frames"]:
            for ev in frame.get("events", []):
                pid = ev.get("participantId")
                if ev.get("type") == "ITEM_PURCHASED":
                    bought.setdefault(pid, []).append(ev["itemId"])
                elif ev.get("type") == "ITEM_UNDO" and ev.get("beforeId") in bought.get(pid, []):
                    seq = bought[pid]
                    seq.pop(len(seq) - 1 - seq[::-1].index(ev["beforeId"]))
    out = []
    for p in match["info"]["participants"]:
        if SMITE not in (p.get("summoner1Id"), p.get("summoner2Id")):
            continue
        core = []
        for i in bought.get(p["participantId"], []):
            if i in completed and i not in core:
                core.append(i)
        final = [p.get(f"item{k}") for k in range(6) if p.get(f"item{k}") in completed]
        out.append({"match_id": mid, "champion": p.get("championName"),
                    "core_items": ";".join(item_names.get(i, str(i)) for i in core[:3]),
                    "final_items": ";".join(item_names.get(i, str(i)) for i in final)})
    return out
