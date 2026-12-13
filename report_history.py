"""Before/after history for every common jungler: win rate per patch, the changes Riot made
(reference/changes_part*.psv, read from the LoL wiki), and what each change did to win rate.

Writes results/champion_history.csv, results/change_effects.csv, dossiers/<champion>.md and a
chart per dossier champion. Runs on GitHub Actions (report_history.yml) after collection.
"""
import glob
import math
import os
import re
import statistics
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from report import GROUPS, INK, MUTED, BLUE, RED, GREY, champion_data, query, wilson

TIERS_N = 8
MIN_N = 100          # games needed on each side before an effect is read
SEASON = lambda n: 1 if n <= 8 else 2 if n <= 14 else 3   # wiki: S1 26.1-8, S2 26.9-14, S3 26.15+
PATCHES = [f"26.{n}" for n in range(1, 24)]
TARGET = {p: 750 if p in ("26.20", "26.21", "26.22", "26.23") else 300 for p in PATCHES}
LEVERS = [("base stats", r"base stat|health|armor|magic resist|attack damage|move(ment)? speed|regen|growth|per level"),
          ("cooldown", r"cooldown"), ("cost", r"mana|energy|cost"),
          ("attack speed", r"attack speed"), ("passive", r"passive"),
          ("damage", r"damage|ratio|ad |ap |scaling|heal|shield"), ("other", r".")]
SEASON_NOTE = ("Different seasons have different items, which complicates every comparison. "
               "Effects that span a season boundary (26.8/26.9 or 26.14/26.15) are flagged.")


def lever_class(text):
    t = text.lower()
    return next(name for name, pat in LEVERS if re.search(pat, t))


def num(p):
    return int(p.split(".")[1])


def load_changes():
    rows = []
    for f in sorted(glob.glob("reference/changes_part*.psv")):
        for line in Path(f).read_text().splitlines():
            parts = [x.strip() for x in line.split("|")]
            if len(parts) >= 5 and re.fullmatch(r"26\.\d+", parts[1]):
                rows.append({"champion": parts[0], "patch": parts[1], "direction": parts[2].upper(),
                             "lever_text": parts[3], "wiki_text": "|".join(parts[4:])})
    return pd.DataFrame(rows)


def main():
    champs = champion_data()
    display = {k: v["name"] for k, v in champs.items()}
    raw = query("SELECT patch, LOWER(champion) AS champ, COUNT(*) AS games, COUNTIF(win) AS wins "
                "FROM (SELECT DISTINCT * FROM lol_jungle.junglers) GROUP BY 1, 2")
    cov = query("SELECT patch, rank_tier, COUNT(DISTINCT match_id) AS n FROM lol_jungle.matches GROUP BY 1, 2")
    cov["n"] = cov.n.astype(int)
    done = {p for p in PATCHES if (cov[cov.patch == p].n >= TARGET[p]).sum() == TIERS_N}
    raw["games"], raw["wins"] = raw.games.astype(int), raw.wins.astype(int)
    raw = raw[raw.patch.isin(done)]
    hist = {}
    for r in raw.itertuples():
        p, lo, hi = wilson(r.wins, r.games)
        hist[(r.champ, r.patch)] = (r.games, r.wins, p, lo, hi)
    Path("results").mkdir(exist_ok=True)
    pd.DataFrame([{"champion": display.get(c, c), "patch": p, "season": SEASON(num(p)), "games": v[0],
                   "win_rate": v[2], "ci_low": v[3], "ci_high": v[4]} for (c, p), v in hist.items()]
                 ).sort_values(["champion", "patch"], key=lambda s: s.map(lambda x: num(x) if x.startswith("26.") else x)
                 ).to_csv("results/champion_history.csv", index=False, float_format="%.4f")

    ch = load_changes()
    by_name = {re.sub(r"[^a-z]", "", v.lower()): k for k, v in display.items()}
    effects = []
    if not ch.empty:
        ch = ch[ch.direction.isin(["BUFF", "NERF", "MIXED"])].copy()
        ch["champ"] = ch.champion.map(lambda n: by_name.get(re.sub(r"[^a-z]", "", n.lower())))
        ch["lever"] = ch.lever_text.map(lever_class)   # the short lever label, not the long wiki text
        for r in ch.dropna(subset=["champ"]).itertuples():
            n = num(r.patch)
            before, p0, p1 = f"26.{n - 1}", r.patch, f"26.{n + 1}"
            if not all((r.champ, q) in hist for q in (before, p0, p1)):
                continue
            b, a0, a1 = hist[(r.champ, before)], hist[(r.champ, p0)], hist[(r.champ, p1)]
            after_n, after_w = a0[0] + a1[0], a0[1] + a1[1]
            if b[0] < MIN_N or after_n < MIN_N:
                continue
            # Any other listed change for this champion in the three patches (same patch included) muddies the read.
            same = ch[(ch.champ == r.champ) & ch.patch.isin([before, p0, p1]) & (ch.index != r.Index)]
            span = {SEASON(num(q)) for q in (before, p0, p1)}
            effects.append({
                "champion": display[r.champ], "patch": r.patch, "direction": r.direction, "lever": r.lever,
                "wiki_text": r.wiki_text, "wr_before": b[2], "n_before": b[0],
                "wr_after": after_w / after_n, "n_after": after_n,
                "delta_pts": (after_w / after_n - b[2]) * 100,
                "other_change_nearby": not same.empty, "crosses_season": len(span) > 1})
    eff = pd.DataFrame(effects)
    eff.to_csv("results/change_effects.csv", index=False, float_format="%.4f")

    # Lever evidence across all junglers, using only clean cases (no nearby change, no season crossing).
    clean = eff[~eff.other_change_nearby & ~eff.crosses_season] if not eff.empty else eff
    lever_stats = {}
    for (d, lv), g in (clean.groupby(["direction", "lever"]) if not clean.empty else []):
        lever_stats[(d, lv)] = (len(g), statistics.median(g.delta_pts), g.delta_pts.tolist())

    def overwhelming(d, lv):
        """Default rule (Mel may change it): 3+ clean cases, all moved win rate the right way, median >= 1 point."""
        if (d, lv) not in lever_stats:
            return False
        n, med, vals = lever_stats[(d, lv)]
        right = [v for v in vals if (v < 0 if d == "NERF" else v > 0)]
        return n >= 3 and len(right) == n and abs(med) >= 1

    # Dossiers: strongest and weakest junglers on 26.20-26.23.
    recent = raw[raw.patch.isin(["26.20", "26.21", "26.22", "26.23"])].groupby("champ")[["games", "wins"]].sum()
    recent = recent[recent.games >= MIN_N]
    recent["wr"] = recent.wins / recent.games
    recent["lo"] = [wilson(w, g)[1] for w, g in zip(recent.wins, recent.games)]
    recent["hi"] = [wilson(w, g)[2] for w, g in zip(recent.wins, recent.games)]
    picks = list(recent.sort_values("wr", ascending=False).head(10).index) + list(recent.sort_values("wr").head(10).index)
    Path("dossiers").mkdir(exist_ok=True)
    index = [f"# Champion dossiers: strongest and weakest junglers", "", SEASON_NOTE, "",
             "Top items and whether an item (not the champion) looks broken: [ITEMS.md](ITEMS.md).", "",
             "Each file: win rate by patch, every 2026 change Riot made, what happened to win rate "
             "over the patch it shipped and the next one, and what that suggests. **Mel makes the final call** "
             "unless the evidence for one lever is overwhelming (default rule: 3+ clean past cases, all in the "
             "right direction, median at least 1 point).", ""]
    for c in dict.fromkeys(picks):
        name = display.get(c, c)
        side = "NERF" if recent.loc[c, "wr"] > 0.5 else "BUFF"
        mine = eff[eff.champion == name] if not eff.empty else eff
        lines = [f"# {name}: {'strong' if side == 'NERF' else 'weak'} jungler", "", SEASON_NOTE, "",
                 f"**Now (26.20-26.23):** {recent.loc[c, 'wr'] * 100:.1f}% win rate over {int(recent.loc[c, 'games'])} games "
                 f"(95% range {recent.loc[c, 'lo'] * 100:.1f}% to {recent.loc[c, 'hi'] * 100:.1f}%). "
                 f"Direction suggested by win rate: **{side}**.", "", f"![{name} win rate by patch](charts/{c}.png)", "",
                 "## What past changes did", ""]
        if mine.empty:
            lines.append("No measurable past change (none listed in 2026, or too few games around it).")
        for r in mine.sort_values("patch", key=lambda s: s.map(num)).itertuples():
            flags = [x for x, on in (("other change nearby", r.other_change_nearby),
                                     ("crosses a season boundary, items differ", r.crosses_season)) if on]
            lines.append(f"- **{r.patch} {r.direction}, {r.lever}:** {r.wiki_text}  "
                         f"Win rate {r.wr_before * 100:.1f}% (n={r.n_before}) -> {r.wr_after * 100:.1f}% (n={r.n_after}) "
                         f"over the next two patches: **{r.delta_pts:+.1f} pts**." + (f" ({'; '.join(flags)})" if flags else ""))
        lines += ["", f"## Evidence for a {side}", ""]
        rows = [(lv, *lever_stats[(side, lv)]) for _, lv in LEVERS if (side, lv) in lever_stats]
        if not rows:
            lines.append("Not enough clean past changes across junglers yet.")
        for lv, n, med, _ in sorted(rows, key=lambda x: -x[1]):
            tag = "  **overwhelming**" if overwhelming(side, lv) else ""
            lines.append(f"- {side} on {lv}: {n} clean cases, median {med:+.1f} pts.{tag}")
        winners = [lv for _, lv in LEVERS if overwhelming(side, lv)]
        lines += ["", "## Decision", "",
                  (f"The data clearly favors a {side} on **{', '.join(winners)}**." if winners else
                   "The data does not clearly favor one lever. **Mel decides which change fits this champion.**")]
        Path(f"dossiers/{c}.md").write_text("\n".join(lines) + "\n")
        index.append(f"- [{name}](dossiers/{c}.md): {recent.loc[c, 'wr'] * 100:.1f}% ({side})")
        draw(c, name, hist, ch if not ch.empty else ch)
    Path("DOSSIERS.md").write_text("\n".join(index) + "\n")
    print("patches complete:", len(done), "effects:", len(eff), "dossiers:", len(set(picks)))


def draw(c, name, hist, ch):
    pts = [(num(p), hist[(c, p)]) for p in PATCHES if (c, p) in hist]
    fig, ax = plt.subplots(figsize=(9, 3.6), dpi=150)
    ax.set_title(f"{name}: jungle win rate by patch", loc="left", fontsize=11, color=INK)
    if pts:
        xs = [x for x, _ in pts]
        ax.fill_between(xs, [v[3] * 100 for _, v in pts], [v[4] * 100 for _, v in pts], color=BLUE, alpha=0.15, lw=0)
        ax.plot(xs, [v[2] * 100 for _, v in pts], "-o", color=BLUE, ms=4, lw=1.5)
    ax.axhline(50, color=MUTED, lw=1, ls="--")
    for x, lab in ((8.5, "S1 | S2"), (14.5, "S2 | S3")):
        ax.axvline(x, color=GREY, lw=0.8, ls=":")
        ax.text(x, 0.02, lab + " (items change)", transform=ax.get_xaxis_transform(), fontsize=6, color=MUTED, ha="center")
    if not ch.empty and "champ" in ch:
        for r in ch[ch.champ == c].itertuples():
            ax.plot(num(r.patch), 0.97, marker="v" if r.direction == "NERF" else "^", color=RED if r.direction == "NERF" else BLUE,
                    ms=7, transform=ax.get_xaxis_transform(), clip_on=False)
    ax.set_xticks(range(1, 24), [str(i) for i in range(1, 24)], fontsize=7)
    ax.set_xlabel("2026 patch (26.N). Triangle down = nerf, up = buff.", fontsize=8, color=MUTED)
    ax.set_ylabel("Win rate %", fontsize=8, color=MUTED)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    Path("charts").mkdir(exist_ok=True)
    fig.savefig(f"charts/{c}.png")
    plt.close(fig)


if __name__ == "__main__":
    main()
