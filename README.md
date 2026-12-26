# Riot Next Patch: designing the next jungle patch from Ranked data

**Question:** if we were shipping League of Legends patch 26.24, which junglers would we buff or nerf?

**Answer:** see [the proposed patch](PATCH_26.24.md). Status: **FINAL** (updated 2026-12-26).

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
Collection stops at 750 matches per tier and patch. Tableau-ready data: [results/jungle_winrates.csv](results/jungle_winrates.csv).

## Matches collected
- **Iron:** 26.20: 754, 26.21: 752, 26.22: 752, 26.23: 753
- **Bronze:** 26.20: 752, 26.21: 750, 26.22: 751, 26.23: 751
- **Silver:** 26.20: 751, 26.21: 752, 26.22: 751, 26.23: 750
- **Gold:** 26.20: 754, 26.21: 752, 26.22: 754, 26.23: 753
- **Platinum:** 26.20: 753, 26.21: 753, 26.22: 752, 26.23: 750
- **Emerald:** 26.20: 752, 26.21: 754, 26.22: 750, 26.23: 751
- **Diamond:** 26.20: 752, 26.21: 752, 26.22: 753, 26.23: 751
- **Master+:** 26.20: 752, 26.21: 753, 26.22: 752, 26.23: 1276

## Riot player groups (where decisions are made)

### Average (Iron to Gold)

![Average](charts/group_Average.png)

### Skilled (Platinum to Diamond)

![Skilled](charts/group_Skilled.png)

### Elite (Master+)

![Elite](charts/group_Elite.png)

## Every rank tier

### Iron

![Iron](charts/Iron.png)

### Bronze

![Bronze](charts/Bronze.png)

### Silver

![Silver](charts/Silver.png)

### Gold

![Gold](charts/Gold.png)

### Platinum

![Platinum](charts/Platinum.png)

### Emerald

![Emerald](charts/Emerald.png)

### Diamond

![Diamond](charts/Diamond.png)

### Master+

![Master+](charts/Masterplus.png)

Not endorsed by Riot Games. This is public API data, not Riot internal data.
