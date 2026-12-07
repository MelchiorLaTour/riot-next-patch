# Riot Next Patch: designing the next jungle patch from Ranked data

**Question:** if we were shipping League of Legends patch 26.24, which junglers would we buff or nerf?

**Answer:** see [the proposed patch](PATCH_26.24.md). Status: **PRELIMINARY, still collecting** (updated 2026-12-07).

## Data and method
- Ranked Solo/Duo (queue 420), NA, patches 26.20 to 26.23, public Riot API. Jungler = carries Smite. Remakes excluded.
- A match's rank is the rank of the player it was found through (an approximation).
- Win rate with 95% Wilson interval; n < 100 is small, n < 20 is not interpreted.
- Buff/nerf rule: Riot's published [balance framework](RIOT_PATCH_PROCESS.md), applied to the Average and Skilled groups.
- Correlation, not causation. The four patches are pooled, so mid-window champion changes are averaged together.

## Pipeline
GitHub Actions runs `collect.py` daily, rows go to BigQuery, then `report.py` + `analysis.sql` rebuild this page.
Collection stops at 750 matches per tier and patch. Tableau-ready data: [results/jungle_winrates.csv](results/jungle_winrates.csv).

## Matches collected
- **Iron:** 26.20: 648, 26.21: 649, 26.22: 647, 26.23: 646
- **Bronze:** 26.20: 472, 26.21: 473, 26.22: 475, 26.23: 472
- **Silver:** 26.20: 489, 26.21: 485, 26.22: 487, 26.23: 488
- **Gold:** 26.20: 482, 26.21: 484, 26.22: 484, 26.23: 481
- **Platinum:** 26.20: 550, 26.21: 546, 26.22: 547, 26.23: 545
- **Emerald:** 26.20: 564, 26.21: 565, 26.22: 560, 26.23: 561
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
