"""One-time: load matches already downloaded on the laptop into BigQuery, same rules as collect.py.

Usage: python load_local.py <raw_dir> <ranked_index.csv> <gcp_project>
Writes newline-delimited JSON to a temp dir and loads it with the bq CLI.
"""
import csv
import json
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import requests

from extract import SCHEMAS, is_remake, patch_of, rows

raw, index, project = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
versions = requests.get("https://ddragon.leagueoflegends.com/api/versions.json", timeout=20).json()
base = f"https://ddragon.leagueoflegends.com/cdn/{versions[0]}/data/en_US"
items = {int(k): v["name"] for k, v in requests.get(f"{base}/item.json", timeout=20).json()["data"].items()}
champs = {int(c["key"]): c["id"] for c in requests.get(f"{base}/champion.json", timeout=20).json()["data"].values()}

out = {t: [] for t in SCHEMAS}
stats = {"kept": 0, "remake": 0, "missing": 0}
now = datetime.now(timezone.utc).isoformat()
for r in csv.DictReader(index.open()):
    mid = r["match_id"]
    try:
        match = json.loads((raw / f"match_{mid}.json").read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        stats["missing"] += 1
        continue
    if is_remake(match["info"]):
        out["match_log"].append({"match_id": mid, "status": "remake", "seen_at": now})
        stats["remake"] += 1
        continue
    try:
        timeline = json.loads((raw / f"timeline_{mid}.json").read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        timeline = None
    tier = "Master+" if r["seed_tier"] == "MASTER+" else r["seed_tier"].title()
    m, js, bans = rows(match, timeline, tier, items, champs)
    out["matches"].append(m)
    out["junglers"] += js
    out["bans"] += bans
    out["match_log"].append({"match_id": mid, "status": "kept", "seen_at": now})
    stats["kept"] += 1

tmp = Path(tempfile.mkdtemp())
for table, data in out.items():
    f = tmp / f"{table}.json"
    f.write_text("\n".join(json.dumps(d) for d in data) + "\n")
    schema = ",".join(f"{n}:{t}" for n, t in SCHEMAS[table])
    subprocess.run(["bq", "load", f"--project_id={project}", "--source_format=NEWLINE_DELIMITED_JSON",
                    f"lol_jungle.{table}", str(f), schema], check=True)
print(stats, {t: len(d) for t, d in out.items()})
