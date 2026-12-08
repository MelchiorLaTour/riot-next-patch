# Riot Next Patch: designing the next jungle patch from Ranked data

**Question:** if we were shipping League of Legends patch 26.24, which junglers would we buff or nerf?

**Answer:** see [the proposed patch](PATCH_26.24.md). Status: **PRELIMINARY, still collecting** (updated 2026-12-08).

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
- **Iron:** 26.20: 754, 26.21: 752, 26.22: 752, 26.23: 753
- **Bronze:** 26.20: 734, 26.21: 729, 26.22: 732, 26.23: 730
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
