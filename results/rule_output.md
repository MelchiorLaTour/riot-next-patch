# Proposed Patch 26.24: jungle changes (FINAL)

Built 2026-12-26 from Ranked Solo/Duo, NA, patches 26.20 to 26.23. 24,588 matches.

A change is proposed only with 100+ games and a 95% interval fully past Riot's published line. The stat numbers are our design hypotheses on real base stats; the data shows who is strong or weak, not what a change will do.

**How the type was chosen:** across 2026, junglers gained 3.3 points on average after a buff that included base stats (8 of 9 went up) and 0.3 after one that included ability damage (9 of 21 went up). Part of that is normal drift back to 50%: the base stat edge left over is 1.5 points, plus or minus 2.7, so it is a lean, not proof. See change_types.py.

## Changes

### Hecarim: BUFF

- Skilled (Platinum to Diamond): 44.4% win rate (40.1% to 48.9%, n=484), ban rate 7.3%, buff line 49.0%.
- **Change:** health per level 106 -> 111 (base stat buff). Target win rate: about 50%.

### Lee Sin: BUFF

- Average (Iron to Gold): 43.8% win rate (39.3% to 48.4%, n=454), ban rate 1.4%, buff line 49.0%.
- **Change:** health per level 108 -> 113 (base stat buff). Target win rate: about 50%.

### Nidalee: BUFF

- Average (Iron to Gold): 37.1% win rate (28.8% to 46.1%, n=116), ban rate 0.2%, buff line 49.0%.
- **Change:** base health 610 -> 630 (base stat buff). Target win rate: about 50%.

### Pantheon: BUFF

- Skilled (Platinum to Diamond): 39.2% win rate (30.3% to 48.9%, n=102), ban rate 3.8%, buff line 49.0%.
- **Change:** base health 650 -> 670 (base stat buff). Target win rate: about 50%.

### Qiyana: BUFF

- Average (Iron to Gold): 39.4% win rate (33.6% to 45.6%, n=251), ban rate 1.5%, buff line 49.0%.
- Skilled (Platinum to Diamond): 43.3% win rate (38.4% to 48.2%, n=393), ban rate 9.4%, buff line 49.0%.
- **Change:** undo half of the 26.21 nerf: Edge of Ixtal (Q) base damage 70/100/130/160/190 -> 75/105/135/165/195. She fell from 48.9% to 40.3% after it. Only half, because she is banned in 28.8% of Master+ games. Target win rate: about 50%.

## Watch list (past the line, interval not clear of it)

- Dr. Mundo, Average: 57.6% (n=144), nerf line 54.4%. About 899 games would settle it if the rate holds.
- Tryndamere, Average: 57.2% (n=145), nerf line 54.3%. About 1,073 games would settle it if the rate holds.
- Shyvana, Average: 55.7% (n=945), nerf line 54.1%. About 3,798 games would settle it if the rate holds.
- Briar, Average: 53.5% (n=878), nerf line 52.9%. About 26,419 games would settle it if the rate holds.
- Teemo, Average: 53.1% (n=160), nerf line 52.5%. About 24,491 games would settle it if the rate holds.
- Viego, Average: 48.7% (n=957), buff line 49.0%. About 102,387 games would settle it if the rate holds.
- Jarvan IV, Average: 48.5% (n=515), buff line 49.0%. About 46,086 games would settle it if the rate holds.
- Elise, Average: 47.9% (n=117), buff line 49.0%. About 7,419 games would settle it if the rate holds.
- Vi, Average: 47.6% (n=540), buff line 49.0%. About 4,838 games would settle it if the rate holds.
- Diana, Average: 47.3% (n=412), buff line 49.0%. About 3,435 games would settle it if the rate holds.
- Nunu & Willump, Average: 47.3% (n=389), buff line 49.0%. About 3,317 games would settle it if the rate holds.
- Xin Zhao, Average: 47.3% (n=296), buff line 49.0%. About 3,303 games would settle it if the rate holds.
- Graves, Average: 47.2% (n=506), buff line 49.0%. About 3,068 games would settle it if the rate holds.
- Skarner, Average: 47.0% (n=100), buff line 49.0%. About 2,393 games would settle it if the rate holds.
- Pantheon, Average: 46.9% (n=145), buff line 49.0%. About 2,163 games would settle it if the rate holds.
- Nocturne, Average: 46.2% (n=732), buff line 49.0%. About 1,197 games would settle it if the rate holds.
- Mordekaiser, Average: 46.2% (n=130), buff line 49.0%. About 1,179 games would settle it if the rate holds.
- Volibear, Average: 45.7% (n=392), buff line 49.0%. About 857 games would settle it if the rate holds.
- Rengar, Average: 45.5% (n=319), buff line 49.0%. About 758 games would settle it if the rate holds.
- Kha'Zix, Average: 44.8% (n=373), buff line 49.0%. About 532 games would settle it if the rate holds.
- Karthus, Average: 44.7% (n=170), buff line 49.0%. About 516 games would settle it if the rate holds.
- Cho'Gath, Skilled: 56.2% (n=614), nerf line 53.5%. About 1,325 games would settle it if the rate holds.
- Warwick, Skilled: 55.8% (n=339), nerf line 54.0%. About 3,087 games would settle it if the rate holds.
- Sejuani, Skilled: 55.6% (n=198), nerf line 54.0%. About 3,921 games would settle it if the rate holds.
- Gwen, Skilled: 55.3% (n=123), nerf line 54.0%. About 5,756 games would settle it if the rate holds.
- Xin Zhao, Skilled: 54.9% (n=264), nerf line 54.0%. About 11,134 games would settle it if the rate holds.
- Taliyah, Skilled: 48.9% (n=137), buff line 49.0%. About 959,940 games would settle it if the rate holds.
- Nidalee, Skilled: 48.9% (n=137), buff line 49.0%. About 959,940 games would settle it if the rate holds.
- Vi, Skilled: 48.9% (n=348), buff line 49.0%. About 429,907 games would settle it if the rate holds.
- Kindred, Skilled: 48.8% (n=328), buff line 49.0%. About 199,195 games would settle it if the rate holds.
- Skarner, Skilled: 48.6% (n=107), buff line 49.0%. About 59,422 games would settle it if the rate holds.
- Volibear, Skilled: 48.6% (n=140), buff line 49.0%. About 52,246 games would settle it if the rate holds.
- Ekko, Skilled: 48.1% (n=374), buff line 49.0%. About 12,623 games would settle it if the rate holds.
- Bel'Veth, Skilled: 47.7% (n=327), buff line 49.0%. About 5,728 games would settle it if the rate holds.
- Master Yi, Skilled: 47.5% (n=531), buff line 49.0%. About 4,027 games would settle it if the rate holds.
- Rengar, Skilled: 47.4% (n=392), buff line 49.0%. About 3,982 games would settle it if the rate holds.
- Diana, Skilled: 47.4% (n=268), buff line 49.0%. About 3,687 games would settle it if the rate holds.
- Evelynn, Skilled: 46.4% (n=263), buff line 49.0%. About 1,401 games would settle it if the rate holds.
- Jayce, Skilled: 43.9% (n=139), buff line 49.0%. About 362 games would settle it if the rate holds.
- Karthus, Skilled: 43.7% (n=119), buff line 49.0%. About 337 games would settle it if the rate holds.

## Elite (Master+)

Riot judges this group by ban rate and presence, not win rate. We could not verify its exact lines, so no changes are flagged from it. Most contested junglers:

- Qiyana: presence 35.1% (ban 28.8%, jungle pick 6.3%), 3,533 matches
- Graves: presence 31.6% (ban 20.5%, jungle pick 11.1%), 3,533 matches
- Rengar: presence 29.2% (ban 23.0%, jungle pick 6.2%), 3,533 matches
- Draven: presence 28.3% (ban 28.3%, jungle pick 0.0%), 3,533 matches
- Sylas: presence 25.9% (ban 20.3%, jungle pick 5.6%), 3,533 matches
