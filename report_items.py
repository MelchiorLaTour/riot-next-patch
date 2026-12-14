"""Top core items of the strongest and weakest junglers, and whether an ITEM (not the champion) looks broken.

Core items = first three completed items bought (see extract.item_rows). Needs the jungler_items table,
filled by the item backfill in collect.py. Writes ITEMS.md and results/champion_items.csv.
Recommendations name the item and the direction only, never a specific numbers change.
"""
import re
from pathlib import Path

import pandas as pd

from report import champion_data, query, wilson

MIN_SIDE = 30          # games with and without the item, per champion, before a lift is read
MIN_LENGTH_S = 1500    # only 25+ minute games, so both sides had time to finish three items
LIFT_PTS = 1.5         # weighted average lift needed to point at the item
AGREE = 0.75           # share of champions whose own lift points the same way
MIN_CHAMPS = 3         # champions that must run the item in their top 3 (default rule, Mel may change)
SEASON_NOTE = ("Different seasons have different items, which complicates every comparison. This page uses "
               "only 26.20-26.23 (one item set).")


def analyze(df, strong, weak, display):
    """df: one row per jungler game with champ, win, core (list), long (bool). Returns (rows, verdicts)."""
    rows = []
    for side, champs in (("strong", strong), ("weak", weak)):
        for c in champs:
            g = df[df.champ == c]
            if g.empty:
                continue
            counts = pd.Series([i for core in g.core for i in core]).value_counts()
            for item in counts.head(3).index:
                has = g.core.map(lambda core: item in core)
                lg = g[g.long]
                lh = lg.core.map(lambda core: item in core)
                nw, no = int(lh.sum()), int((~lh).sum())
                wr_with = lg[lh].win.mean() if nw else float("nan")
                wr_without = lg[~lh].win.mean() if no else float("nan")
                rows.append({"champion": display.get(c, c), "champ": c, "side": side, "item": item,
                             "games": len(g), "share_in_core": has.mean(), "n_with": nw, "n_without": no,
                             "wr_with": wr_with, "wr_without": wr_without,
                             "lift_pts": (wr_with - wr_without) * 100 if nw >= MIN_SIDE and no >= MIN_SIDE else float("nan")})
    out = pd.DataFrame(rows)
    verdicts = []
    if out.empty:
        return out, verdicts
    for side, sign in (("strong", 1), ("weak", -1)):
        sub = out[out.side == side]
        for item, g in sub.groupby("item"):
            if len(g) < MIN_CHAMPS:
                continue
            ok = g.dropna(subset=["lift_pts"])
            if len(ok) < MIN_CHAMPS:
                verdicts.append({"item": item, "side": side, "flag": "not enough games to tell", "champs": list(g.champion),
                                 "lift": float("nan"), "driven": [], "also": []})
                continue
            w = ok[["n_with", "n_without"]].min(axis=1)
            lift = (ok.lift_pts * w).sum() / w.sum()
            agree = ((ok.lift_pts * sign) > 0).mean()
            hit = lift * sign >= LIFT_PTS and agree >= AGREE
            driven, also = [], []
            if hit:
                for r in ok.itertuples():
                    (also if (r.wr_without - 0.5) * sign * 100 >= 1 else driven).append(r.champion)
            verdicts.append({"item": item, "side": side, "flag": "item" if hit else "champions",
                             "champs": list(g.champion), "lift": lift, "agree": agree, "driven": driven, "also": also})
    return out, verdicts


def write_page(out, verdicts, strong, weak, display, status):
    lines = ["# Is it the champion or the item?", "", SEASON_NOTE, "",
             f"Status: {status}. Core items = first three completed items bought. Lift = win rate with the item "
             "in the core minus win rate without it, same champion, 25+ minute games. Win rate also rises when a "
             "team is already winning, so this points at items to look at; it does not prove them. "
             "Recommendations give a direction only, never a specific change.", "",
             "## Items to look at", ""]
    flagged = [v for v in verdicts if v["flag"] == "item"]
    if not flagged and status.startswith("waiting"):
        lines.append("**Not yet:** the item data is still being downloaded.")
    elif not flagged:
        lines.append("**No item stands out yet.** No item is in the top 3 of enough strong (or weak) junglers "
                     "with a consistent win-rate lift.")
    for v in flagged:
        d = "nerf" if v["side"] == "strong" else "buff"
        who = ", ".join(v["champs"])
        lines += [f"### {v['item']}: review for a {d}", "",
                  f"- In the top 3 core items of {len(v['champs'])} of the {'strongest' if v['side'] == 'strong' else 'weakest'} "
                  f"junglers: {who}.",
                  f"- Average lift {v['lift']:+.1f} pts; same direction for {v['agree'] * 100:.0f}% of them.",
                  (f"- Their win rate falls back near 50% without it: {', '.join(v['driven'])}. "
                   f"So the item, not these champions, looks like the cause." if v["driven"] else
                   "- Every champion stays strong without it too, so the champions need a look as well."),
                  (f"- Still strong or weak without it, check the champion too: {', '.join(v['also'])}." if v["also"] and v["driven"] else ""),
                  ""]
    unclear = [v for v in verdicts if v["flag"] != "item"]
    if unclear:
        lines += ["## Shared items with no clear item effect", ""]
        lines += [f"- {v['item']} ({v['side']}): {'no consistent item effect' if v['flag'] == 'champions' else v['flag']}; used by {', '.join(v['champs'])}." for v in unclear]
        lines.append("")
    lines += ["## Top 3 core items per champion", ""]
    for side, champs in (("Strongest", strong), ("Weakest", weak)):
        lines += [f"### {side} junglers", ""]
        for c in champs:
            g = out[out.champ == c] if not out.empty else out
            if g.empty:
                lines.append(f"- **{display.get(c, c)}:** no item data yet.")
                continue
            parts = []
            for r in g.itertuples():
                lift = "n/a" if pd.isna(r.lift_pts) else f"{r.lift_pts:+.1f} pts"
                parts.append(f"{r.item} ({r.share_in_core * 100:.0f}% of games, lift {lift})")
            lines.append(f"- **{display.get(c, c)}** ({int(g.games.iloc[0])} games): " + "; ".join(parts))
        lines.append("")
    Path("ITEMS.md").write_text("\n".join(l for l in lines if l is not None) + "\n")


def main():
    champs = champion_data()
    display = {k: v["name"] for k, v in champs.items()}
    recent = query("SELECT LOWER(champion) AS champ, COUNT(*) AS games, COUNTIF(win) AS wins "
                   "FROM (SELECT DISTINCT * FROM lol_jungle.junglers) "
                   "WHERE patch IN ('26.20','26.21','26.22','26.23') GROUP BY 1")
    recent[["games", "wins"]] = recent[["games", "wins"]].astype(int)
    recent = recent[recent.games >= 100].assign(wr=lambda d: d.wins / d.games).sort_values("wr")
    weak, strong = list(recent.champ.head(10)), list(recent.champ.tail(10))[::-1]
    try:
        raw = query_items()
    except Exception:   # the item table does not exist until the backfill's first upload
        raw = pd.DataFrame()
    if raw.empty:
        status = "waiting for item data (collection backfill still running)"
        out, verdicts = pd.DataFrame(), []
    else:
        out, verdicts, status = process(raw, strong, weak, display)
    Path("results").mkdir(exist_ok=True)
    if not out.empty:
        out.drop(columns="champ").to_csv("results/champion_items.csv", index=False, float_format="%.4f")
    write_page(out, verdicts, strong, weak, display, status)
    print(status, "| flagged items:", [v["item"] for v in verdicts if v["flag"] == "item"])


def query_items():
    return query("SELECT LOWER(j.champion) AS champ, j.win, i.core_items, m.duration_s "
                "FROM (SELECT DISTINCT * FROM lol_jungle.junglers) j "
                "JOIN (SELECT DISTINCT * FROM lol_jungle.jungler_items) i "
                "ON i.match_id = j.match_id AND LOWER(i.champion) = LOWER(j.champion) "
                "JOIN (SELECT DISTINCT match_id, duration_s FROM lol_jungle.matches) m ON m.match_id = j.match_id "
                "WHERE j.patch IN ('26.20','26.21','26.22','26.23') AND i.champion != ''")


def process(raw, strong, weak, display):
    raw["win"] = raw.win.astype(str).str.lower().eq("true")
    raw["core"] = raw.core_items.fillna("").map(lambda s: [x for x in s.split(";") if x])
    raw["long"] = pd.to_numeric(raw.duration_s) >= MIN_LENGTH_S
    raw = raw[raw.core.map(len) > 0]
    out, verdicts = analyze(raw, strong, weak, display)
    return out, verdicts, f"{len(raw):,} jungler games with item data"


if __name__ == "__main__":
    main()
