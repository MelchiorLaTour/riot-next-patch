# Riot Next Patch: designing the next jungle patch from Ranked data

**Question:** if we were shipping League of Legends patch 26.24, which junglers would we buff or nerf?

**Answer:** see [the proposed patch](PATCH_26.24.md). Status: **PRELIMINARY, still collecting** (updated 2026-12-06).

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
- **Iron:** 26.20: 243, 26.21: 226, 26.22: 230, 26.23: 580
- **Bronze:** 26.20: 194, 26.21: 220, 26.22: 231, 26.23: 424
- **Silver:** 26.20: 137, 26.21: 136, 26.22: 171, 26.23: 400
- **Gold:** 26.20: 71, 26.21: 88, 26.22: 128, 26.23: 355
- **Platinum:** 26.20: 67, 26.21: 66, 26.22: 134, 26.23: 478
- **Emerald:** 26.20: 65, 26.21: 76, 26.22: 138, 26.23: 473
- **Diamond:** 26.20: 34, 26.21: 167, 26.22: 360, 26.23: 713
- **Master+:** 26.20: 2, 26.21: 2, 26.22: 10, 26.23: 1276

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
