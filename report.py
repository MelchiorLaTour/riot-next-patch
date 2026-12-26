"""Build the results from BigQuery: CSVs, one chart per rank tier and Riot group,
the proposed 26.24 jungle patch and the README. Runs on GitHub Actions after each collection.

Rule: Riot's published Champion Balance Framework (see RIOT_PATCH_PROCESS.md).
A champion is flagged only with 100+ games and a 95% Wilson interval fully past the line.
"""
import json
import math
import os
import subprocess
from datetime import date
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import requests

TIERS = ["Iron", "Bronze", "Silver", "Gold", "Platinum", "Emerald", "Diamond", "Master+"]
GROUPS = {"Average": "Iron to Gold", "Skilled": "Platinum to Diamond", "Elite": "Master+"}
PATCHES = ["26.20", "26.21", "26.22", "26.23"]
TARGET = 750  # matches per tier x patch, same as collect.py
# (line below the average ban rate, line at 5x the average ban rate)
NERF = {"Average": (0.545, 0.525), "Skilled": (0.54, 0.52)}
BUFF = 0.49
# Chosen from past changes (change_types.py), locked 2026-12-26 before comparing with Riot's own 26.24.
# Default: a base stat buff, the type with the best record. Exception: if a champion fell clearly after a
# recent nerf, undo part of that nerf.
DECISIONS = {
    "Qiyana": "undo half of the 26.21 nerf: Edge of Ixtal (Q) base damage 70/100/130/160/190 -> 75/105/135/165/195. "
              "She fell from 48.9% to 40.3% after it. Only half, because she is banned in 28.8% of Master+ games",
    "Lee Sin": "health per level 108 -> 113 (base stat buff)",
    "Hecarim": "health per level 106 -> 111 (base stat buff)",
    "Nidalee": "base health 610 -> 630 (base stat buff)",
    "Pantheon": "base health 650 -> 670 (base stat buff)",
}
RED, BLUE, GREY, INK, MUTED = "#e34948", "#2a78d6", "#8a8a86", "#1a1a19", "#6b6a65"


def query(sql):
    project = os.environ.get("GCP_PROJECT")
    if project:
        from google.cloud import bigquery
        return pd.DataFrame([dict(r) for r in bigquery.Client(project=project).query(sql).result()])
    out = subprocess.run(["bq", "query", "--use_legacy_sql=false", "--format=json", "--max_rows=2000000"],
                         input=sql, capture_output=True, text=True, check=True).stdout
    return pd.DataFrame(json.loads(out))


def wilson(wins, n, z=1.96):
    if not n:
        return (float("nan"),) * 3
    p = wins / n
    d = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, mid - half, mid + half


def nerf_line(group, ban_rate, average_ban_rate):
    """Riot publishes the two end points. The straight line between them is our reading."""
    high, low = NERF[group]
    share = min(max((ban_rate / average_ban_rate - 1) / 4, 0), 1) if average_ban_rate else 0
    return high - (high - low) * share


def champion_data():
    base = "https://ddragon.leagueoflegends.com/cdn/16.23.1/data/en_US/champion.json"
    return {c["id"].lower(): c for c in requests.get(base, timeout=20).json()["data"].values()}


def build(raw, champs):
    for col in ["matches", "games", "wins", "banned"]:
        raw[col] = raw[col].astype(int)
    for col in ["gold_diff_15", "cs_15"]:
        raw[col] = pd.to_numeric(raw[col])
    # Average ban rate over every champion in the game, as Riot defines it.
    abr = (raw.groupby(["level", "name", "patch"]).banned.sum()
           / raw.groupby(["level", "name", "patch"]).matches.first() / len(champs))
    rows = []
    for r in raw[(raw.games > 0) & raw.champ.notna()].itertuples():
        p, lo, hi = wilson(r.wins, r.games)
        a = abr[(r.level, r.name, r.patch)]
        ban_rate = r.banned / r.matches
        flag, line = "", None
        if r.level == "group" and r.name in NERF:
            line = nerf_line(r.name, ban_rate, a)
            if r.games >= 100 and lo > line:
                flag = "NERF"
            elif r.games >= 100 and hi < BUFF:
                flag = "BUFF"
            elif r.games >= 100 and p > line:
                flag = "watch (nerf)"
            elif r.games >= 100 and p < BUFF:
                flag = "watch (buff)"
        rows.append({
            "level": r.level, "name": r.name, "patch": r.patch,
            "champion": champs.get(r.champ, {}).get("name", r.champ), "champ": r.champ,
            "games": r.games, "wins": r.wins, "win_rate": p, "ci_low": lo, "ci_high": hi,
            "pick_rate": r.games / r.matches, "ban_rate": ban_rate, "average_ban_rate": a,
            "nerf_line": line, "gold_diff_15": r.gold_diff_15, "cs_15": r.cs_15, "matches": r.matches,
            "sample": "do not interpret" if r.games < 20 else "small" if r.games < 100 else "ok",
            "flag": flag})
    return pd.DataFrame(rows).sort_values(["level", "name", "patch", "win_rate"],
                                          ascending=[True, True, True, False])


def chart(data, title, path):
    shown = data[data.games >= 20].sort_values("win_rate")
    fig, ax = plt.subplots(figsize=(9, max(3, 0.27 * len(shown) + 1.8)), dpi=150)
    ax.set_title(title, loc="left", fontsize=12, color=INK, pad=12)
    if shown.empty:
        ax.text(0.5, 0.5, "No jungler has 20 games yet", ha="center", va="center", color=MUTED,
                transform=ax.transAxes)
        ax.set_axis_off()
    else:
        for y, r in enumerate(shown.itertuples()):
            colour = RED if r.flag == "NERF" else BLUE if r.flag == "BUFF" else GREY if r.level == "group" else BLUE
            ax.plot([r.ci_low * 100, r.ci_high * 100], [y, y], color=colour, lw=2, alpha=0.45)
            ax.plot(r.win_rate * 100, y, "o", color=colour, ms=6)
        labels = [f"{r.champion}  (n={r.games})" + (f"  {r.flag}" if r.flag in ("NERF", "BUFF") else "")
                  for r in shown.itertuples()]
        ax.set_yticks(range(len(shown)), labels, fontsize=8, color=INK)
        ax.axvline(50, color=MUTED, lw=1, ls="--")
        ax.set_xlabel("Win rate %, line = 95% Wilson interval (strongest at top)", fontsize=9, color=MUTED)
        ax.grid(axis="x", color="#e8e7e2", lw=0.6)
        ax.set_axisbelow(True)
        ax.tick_params(length=0)
        for side in ax.spines.values():
            side.set_visible(False)
    hidden = len(data) - len(shown)
    fig.text(0.01, 0.005, f"{hidden} champions with fewer than 20 games are left out (listed in results/).",
             fontsize=7, color=MUTED)
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(path)
    plt.close(fig)


def pct(x):
    return f"{x * 100:.1f}%"


def lever(r, direction, champs):
    """A starting-point change on one real base stat. A design hypothesis, not a measured effect."""
    stats = champs[r.champ]["stats"]
    ahead = pd.notna(r.gold_diff_15) and r.gold_diff_15 > 0
    # Nerf the phase the champion wins in; buff the phase it loses in.
    early = ahead if direction == "NERF" else not ahead
    if direction == "NERF":
        key, label, step = ("attackdamage", "base attack damage", -3) if early else ("hpperlevel", "health per level", -5)
    else:
        key, label, step = ("hp", "base health", 20) if early else ("hpperlevel", "health per level", 5)
    return f"{label} {stats[key]:g} -> {stats[key] + step:g}"


def patch_notes(df, coverage, status, champs):
    pooled = df[(df.level == "group") & (df.patch == "all") & df.name.isin(NERF)]
    flagged = pooled[pooled.flag.isin(["NERF", "BUFF"])]
    out = [f"# Proposed Patch 26.24: jungle changes ({status})", "",
           f"Built {date.today()} from Ranked Solo/Duo, NA, patches 26.20 to 26.23. "
           f"{coverage.matches.sum():,} matches.", "",
           "A change is proposed only with 100+ games and a 95% interval fully past Riot's published line. "
           "The stat numbers are our design hypotheses on real base stats; the data shows who is "
           "strong or weak, not what a change will do.", "",
           "**How the type was chosen:** across 2026, junglers gained 3.3 points on average after a buff that included "
           "base stats (8 of 9 went up) and 0.3 after one that included ability damage (9 of 21 went up). Part of that is "
           "normal drift back to 50%: the base stat edge left over is 1.5 points, plus or minus 2.7, so it is a lean, "
           "not proof. See change_types.py.", "", "## Changes", ""]
    if flagged.empty:
        out += ["**No jungler clears the bar yet.** No change is proposed from this data.", ""]
    for champ, g in flagged.groupby("champion"):
        directions = set(g.flag)
        out.append(f"### {champ}: " + (directions.pop() if len(directions) == 1 else "NO CHANGE (groups disagree)"))
        out.append("")
        for r in g.itertuples():
            line = r.nerf_line if r.flag == "NERF" else BUFF
            out.append(f"- {r.name} ({GROUPS[r.name]}): {pct(r.win_rate)} win rate "
                       f"({pct(r.ci_low)} to {pct(r.ci_high)}, n={r.games}), ban rate {pct(r.ban_rate)}, "
                       f"{r.flag.lower()} line {pct(line)}.")
        if len(set(g.flag)) == 1:
            r = g.sort_values("games").iloc[-1]
            r = next(g[g.games == r.games].itertuples())
            target = f"about {pct(r.nerf_line - 0.01)}" if r.flag == "NERF" else "about 50%"
            change = DECISIONS.get(champ) if r.flag == "BUFF" else None
            out.append(f"- **Change:** {change or lever(r, r.flag, champs)}. Target win rate: {target}.")
        out.append("")
    watch = pooled[pooled.flag.str.startswith("watch")].copy()
    out += ["## Watch list (past the line, interval not clear of it)", ""]
    if watch.empty:
        out.append("None with at least 100 games.")
    for r in watch.itertuples():
        line = r.nerf_line if "nerf" in r.flag else BUFF
        need = math.ceil(1.96 ** 2 * r.win_rate * (1 - r.win_rate) / max((r.win_rate - line) ** 2, 1e-6))
        out.append(f"- {r.champion}, {r.name}: {pct(r.win_rate)} (n={r.games}), {r.flag[7:-1]} line "
                   f"{pct(line)}. About {need:,} games would settle it if the rate holds.")
    out += ["", "## Elite (Master+)", "",
            "Riot judges this group by ban rate and presence, not win rate. We could not verify its exact "
            "lines, so no changes are flagged from it. Most contested junglers:", ""]
    elite = df[(df.level == "group") & (df.name == "Elite") & (df.patch == "all")].copy()
    elite["presence"] = elite.pick_rate + elite.ban_rate
    if elite.empty or elite.matches.max() < 100:
        out.append("Fewer than 100 matches so far: too few to read.")
        elite = elite.head(0)
    for r in elite.sort_values("presence", ascending=False).head(5).itertuples():
        out.append(f"- {r.champion}: presence {pct(r.presence)} (ban {pct(r.ban_rate)}, "
                   f"jungle pick {pct(r.pick_rate)}), {r.matches:,} matches")
    return "\n".join(out) + "\n"


def readme(coverage, status):
    table = coverage.pivot_table(index="rank_tier", columns="patch", values="matches", fill_value=0)
    lines = [f"- **{t}:** " + ", ".join(f"{p}: {int(table.loc[t].get(p, 0))}" for p in PATCHES)
             for t in TIERS if t in table.index]
    charts = "\n".join(f"### {t}\n\n![{t}](charts/{t.replace('+', 'plus')}.png)\n" for t in TIERS)
    groups = "\n".join(f"### {g} ({d})\n\n![{g}](charts/group_{g}.png)\n" for g, d in GROUPS.items())
    return f"""# Riot Next Patch: designing the next jungle patch from Ranked data

**Question:** if we were shipping League of Legends patch 26.24, which junglers would we buff or nerf?

**Answer:** see [the proposed patch](PATCH_26.24.md). Status: **{status}** (updated {date.today()}).

## Champion history
For each strongest and weakest jungler, [the dossiers](DOSSIERS.md) show win rate on every 2026 patch, every change Riot made (from the League wiki, read by AI, so verify the wording) and what happened to win rate over the patch it shipped and the next one. **Different seasons have different items, which complicates every comparison**, so effects that cross a season boundary are flagged. [Is it the champion or the item?](ITEMS.md) checks the top 3 items of each. Where the history does not clearly favor one change, the final call is made by hand, using champion knowledge.

## Data and method
- Ranked Solo/Duo (queue 420), NA, patches 26.20 to 26.23, public Riot API. Jungler = carries Smite. Remakes excluded.
- A match's rank is the rank of the player it was found through (an approximation).
- Win rate with 95% Wilson interval; n < 100 is small, n < 20 is not interpreted.
- Buff/nerf rule: Riot's published [balance framework](RIOT_PATCH_PROCESS.md), applied to the Average and Skilled groups.
- Correlation, not causation. The four patches are pooled, so mid-window champion changes are averaged together.

## Pipeline
GitHub Actions ran `collect.py` until every rank and patch was full, rows went to BigQuery, then `report.py` + `analysis.sql` built this page. The collected rows are saved in `dataset/` (no player names or IDs).
Collection stops at {TARGET} matches per tier and patch. Tableau-ready data: [results/jungle_winrates.csv](results/jungle_winrates.csv).

## Matches collected
{chr(10).join(lines)}

## Riot player groups (where decisions are made)

{groups}
## Every rank tier

{charts}
Not endorsed by Riot Games. This is public API data, not Riot internal data.
"""


def main():
    champs = champion_data()
    df = build(query(Path("analysis.sql").read_text()), champs)
    coverage = query("SELECT rank_tier, patch, COUNT(DISTINCT match_id) AS matches FROM lol_jungle.matches "
                     "WHERE patch IN ('26.20','26.21','26.22','26.23') GROUP BY 1, 2")
    coverage["matches"] = coverage.matches.astype(int)
    full = len(coverage) == len(TIERS) * len(PATCHES) and (coverage.matches >= TARGET).all()
    status = "FINAL" if full else "PRELIMINARY, still collecting"
    Path("results").mkdir(exist_ok=True)
    Path("charts").mkdir(exist_ok=True)
    df.drop(columns="champ").to_csv("results/jungle_winrates.csv", index=False, float_format="%.4f")
    coverage.sort_values(["rank_tier", "patch"]).to_csv("results/coverage.csv", index=False)
    pooled = df[df.patch == "all"]
    for t in TIERS:
        d = pooled[(pooled.level == "tier") & (pooled.name == t)]
        chart(d, f"{t}: junglers, patches 26.20-26.23", f"charts/{t.replace('+', 'plus')}.png")
    for g, desc in GROUPS.items():
        d = pooled[(pooled.level == "group") & (pooled.name == g)]
        chart(d, f"{g} players ({desc}): junglers, patches 26.20-26.23", f"charts/group_{g}.png")
    Path("PATCH_26.24.md").write_text(patch_notes(df, coverage, status, champs))
    Path("README.md").write_text(readme(coverage, status))
    print(status, int(coverage.matches.sum()), "matches")


if __name__ == "__main__":
    assert abs(wilson(50, 100)[1] - 0.4038) < 1e-3 and nerf_line("Average", 0.5, 0.1) == 0.525
    main()
