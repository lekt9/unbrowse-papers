# Generated tables (run.py)

## Harm and equilibrium, mean [5th–95th percentile over seeds]

| Scenario | Wrong data used, % calls | Served bad first, % calls | Broken attempts, % calls | Days a subtle entry stays top, mean (median) | Strategy shares D/L/C/F(/S), % | Overhead, % paid |
|---|---|---|---|---|---|---|
| M0 baseline | 1.46 [0.91–1.97] | 1.74 | 0.56 | 8.4 [6.7–10.7] (4.8) | 13/26/13/48 | 0.00 |
| M1 rebate r=1% | 1.36 [1.02–1.72] | 1.62 | 0.56 | 8.2 [6.5–10.4] (4.8) | 12/27/14/48 | 0.93 |
| M1 rebate r=5% | 1.33 [0.95–1.66] | 1.59 | 0.56 | 8.2 [6.5–9.5] (4.7) | 13/27/13/47 | 4.64 |
| M1 rebate r=10% | 1.32 [0.96–1.69] | 1.60 | 0.58 | 8.4 [6.7–10.4] (5.2) | 13/29/14/45 | 9.29 |
| M1 rebate r=20% | 1.26 [0.83–1.85] | 1.52 | 0.59 | 7.6 [5.8–9.5] (4.7) | 13/30/15/42 | 18.60 |
| M2a CA money r=5% | 1.51 [1.00–2.06] | 1.81 | 0.57 | 8.3 [6.0–12.9] (5.0) | 13/27/13/48 | 0.02 |
| M2a CA money r=20% | 1.40 [0.99–1.82] | 1.68 | 0.58 | 8.5 [6.6–10.9] (5.1) | 12/26/13/48 | 0.09 |
| M2b CA weight+gate | 1.70 [1.32–2.19] | 2.07 | 0.67 | 8.0 [6.3–9.8] (4.8) | 13/27/13/47 | 0.00 |
| M3 canaries f=2% | 1.34 [1.07–1.76] | 1.60 | 0.61 | 7.6 [6.0–9.4] (4.6) | 12/26/13/48 | 1.12 |
| M3 canaries f=5% | 0.92 [0.71–1.26] | 1.13 | 0.62 | 5.2 [4.0–6.2] (3.4) | 13/28/14/46 | 2.71 |
| M3 canaries f=10% | 0.57 [0.45–0.75] | 0.75 | 0.68 | 2.3 [1.9–2.6] (1.8) | 15/33/16/36 | 5.18 |
| M4 bounty B=$0.05 platform | 1.66 [0.90–2.37] | 2.05 | 0.64 | 9.1 [6.4–12.3] (5.7) | 14/26/13/47 | 0.21 |
| M4 bounty B=$0.50 platform | 1.23 [0.84–1.55] | 1.57 | 0.64 | 7.1 [5.7–8.9] (4.5) | 16/24/13/47 | 2.16 |
| M4 bounty B=$2 platform | 1.10 [0.82–1.31] | 1.44 | 0.64 | 6.1 [4.9–7.6] (4.2) | 18/22/13/47 | 9.09 |
| M4 bounty B=$0.50 contributor | 1.73 [1.20–2.33] | 2.14 | 0.63 | 9.0 [6.9–12.4] (5.4) | 14/26/13/47 | 0.00 |
| M5 distinct payers | 1.24 [0.96–1.58] | 1.50 | 0.60 | 7.9 [6.9–8.8] (4.6) | 12/27/13/48 | 0.00 |
| M6 re-execution | 0.94 [0.67–1.33] | 1.20 | 0.70 | 5.2 [3.5–7.2] (1.4) | 11/27/14/48 | 0.02 |
| M7 commit-reveal | 1.38 [0.99–1.63] | 1.67 | 0.61 | 7.9 [6.5–9.7] (4.6) | 12/26/13/48 | 0.00 |
| M8 secret ballot | 1.38 [0.99–1.63] | 1.67 | 0.61 | 7.9 [6.5–9.7] (4.6) | 12/26/13/48 | 0.00 |
| M9 rater beta rep | 1.35 [1.02–1.91] | 1.62 | 0.56 | 8.4 [6.4–10.8] (5.0) | 12/27/13/48 | 0.00 |
| M10a DMI money | 1.38 [0.91–1.78] | 1.66 | 0.57 | 8.1 [6.7–9.6] (4.7) | 12/26/13/48 | 0.00 |
| M10b DMI weight+gate | 1.50 [1.10–1.86] | 1.85 | 0.71 | 6.9 [1.2–9.9] (4.0) | 13/27/13/48 | 0.00 |
| M10b DMI weight, 24h tasks | 1.44 [1.08–1.83] | 1.77 | 0.78 | 5.2 [3.6–6.6] (2.7) | 13/29/15/43 | 0.00 |
| M11 influence limiter | 1.29 [0.91–1.59] | 1.56 | 0.56 | 7.4 [6.3–8.6] (4.7) | 12/27/13/48 | 0.00 |
| M12 cohort tau=1% | 1.38 [1.04–1.71] | 1.74 | 0.61 | 8.9 [5.8–11.3] (5.2) | 16/40/19/25 | 0.00 |
| M12 cohort tau=3% | 1.28 [0.89–1.62] | 1.59 | 0.58 | 8.8 [6.9–11.8] (5.0) | 16/39/18/27 | 0.00 |
| M12 cohort tau=5% | 1.41 [1.01–1.72] | 1.76 | 0.62 | 9.2 [7.4–11.0] (5.2) | 16/37/19/28 | 0.00 |
| M12 cohort tau=10% | 1.43 [0.88–1.84] | 1.78 | 0.64 | 8.9 [6.4–11.5] (5.3) | 15/35/17/32 | 0.00 |
| M12 tau=5% Nmin=10 | 1.22 [0.96–1.64] | 1.53 | 0.60 | 8.4 [7.0–10.3] (5.1) | 16/39/18/27 | 0.00 |
| M12 tau=5% Nmin=100 | 1.42 [1.20–1.71] | 1.78 | 0.57 | 9.7 [8.0–12.4] (5.8) | 16/37/18/29 | 0.00 |
| M12 tau=5% no rebuttal | 1.28 [1.06–1.62] | 1.62 | 0.68 | 8.3 [6.2–10.0] (4.8) | 16/36/17/31 | 0.00 |
| M12 tau=5% + 25% cap kept | 1.26 [1.07–1.46] | 1.59 | 0.66 | 8.5 [6.9–9.5] (4.9) | 16/38/17/29 | 0.00 |
| M12 rebuttal only (25% cap kept) | 1.24 [0.87–1.57] | 1.45 | 0.57 | 6.7 [5.5–8.3] (4.1) | 12/28/14/46 | 0.00 |
| M16 Dawid-Skene tau=5% | 1.27 [0.90–1.72] | 1.59 | 0.63 | 8.6 [7.0–10.6] (5.2) | 15/39/19/27 | 0.00 |
| M16 Dawid-Skene tau=20% | 1.45 [1.11–2.12] | 1.73 | 0.57 | 8.7 [6.6–11.8] (5.1) | 12/25/13/51 | 0.00 |
| M13 declared faults | 1.06 [0.76–1.35] | 1.27 | 0.62 | 4.6 [3.5–5.9] (1.7) | 12/27/14/48 | 0.00 |
| M14 SybilRank+pairwise Mp=2 | 2.21 [1.72–2.73] | 2.63 | 0.60 | 1.2 [1.1–1.3] (1.0) | 15/25/13/46 | 0.00 |
| M14 SybilRank+pairwise Mp=20 | 1.48 [1.07–1.84] | 1.73 | 0.52 | 5.7 [4.5–7.3] (3.1) | 12/26/13/49 | 0.00 |
| M15 output agreement+deposit | 1.35 [0.90–1.86] | 1.64 | 0.60 | 7.5 [6.0–9.9] (4.3) | 13/29/14/43 | 1.68 |
| M16 Dawid-Skene gate | 1.37 [1.08–1.79] | 1.71 | 0.63 | 8.3 [6.6–10.5] (5.2) | 16/34/16/34 | 0.00 |
| M17 PTS weight | 1.67 [1.26–1.99] | 2.06 | 0.69 | 7.5 [6.2–8.7] (4.5) | 14/27/13/46 | 0.00 |
| M18 escalation bonds | 0.82 [0.60–1.16] | 1.04 | 0.64 | 4.8 [3.4–6.1] (1.6) | 11/27/14/48 | 0.00 |
| M19 spot checks q=5% | 1.76 [1.49–2.18] | 2.07 | 0.58 | 11.0 [8.4–13.5] (6.1) | 11/24/12/43/11 | 0.00 |
| M19 spot checks q=10% | 1.91 [1.36–2.64] | 2.24 | 0.55 | 11.2 [9.0–15.7] (6.1) | 11/24/12/43/11 | 0.00 |
| M19 spot checks q=20% | 1.59 [1.34–2.00] | 1.89 | 0.60 | 10.0 [8.4–12.4] (5.8) | 10/25/12/43/10 | 0.00 |
| C1 M3+M7 | 0.98 [0.59–1.25] | 1.18 | 0.57 | 5.2 [4.5–6.0] (3.4) | 13/28/14/45 | 2.71 |
| C2 M3+M7+M18 | 0.63 [0.47–0.75] | 0.87 | 0.73 | 3.5 [2.1–4.5] (1.5) | 12/29/14/45 | 2.72 |
| C3 M12+M16 | 1.25 [0.95–1.55] | 1.57 | 0.60 | 8.7 [6.8–10.8] (5.0) | 16/38/18/27 | 0.00 |
| C4 M16+rebuttal | 1.30 [1.00–1.80] | 1.63 | 0.56 | 8.7 [6.9–10.3] (5.1) | 16/38/18/28 | 0.00 |
| C5 M3+M7+M16+M13+M18 | 0.54 [0.27–0.84] | 0.76 | 0.68 | 2.1 [1.2–3.0] (1.0) | 15/35/17/33 | 2.64 |
| C6 REC = C5 + rebuttal | 0.53 [0.38–0.70] | 0.76 | 0.71 | 2.1 [1.2–3.2] (1.0) | 15/38/19/28 | 2.61 |
| C7 REC + M4 contributor bounty | 0.58 [0.35–0.94] | 0.85 | 0.80 | 2.2 [1.4–3.2] (1.0) | 16/38/18/28 | 2.60 |
| C8 REC + M9 | 0.55 [0.36–0.77] | 0.80 | 0.78 | 2.2 [1.6–2.9] (1.0) | 15/39/19/28 | 2.60 |
| C9 REC + M8 | 0.53 [0.38–0.70] | 0.76 | 0.71 | 2.1 [1.2–3.2] (1.0) | 15/38/19/28 | 2.61 |
| C10 REC + M11 | 0.48 [0.37–0.62] | 0.71 | 0.72 | 2.0 [1.4–2.8] (1.0) | 15/39/18/28 | 2.61 |
| C11 REC + M14 Mp=20 | 0.52 [0.35–0.67] | 0.69 | 0.68 | 1.7 [1.3–2.2] (0.8) | 15/38/19/28 | 2.61 |
| C12 REC + M19 q=10% | 0.58 [0.38–0.88] | 0.79 | 0.75 | 2.1 [1.5–2.9] (1.0) | 12/34/16/25/14 | 2.61 |
| C13 REC, M12 tau=5% for M16 | 0.53 [0.34–0.73] | 0.77 | 0.75 | 2.1 [1.3–3.4] (1.0) | 14/38/19/29 | 2.62 |
| C14 M1 r=5% + M7 | 1.38 [1.07–1.75] | 1.66 | 0.56 | 8.4 [7.0–10.2] (4.8) | 12/27/14/46 | 4.64 |
| C15 M2a r=5% + M7 | 1.40 [1.11–1.66] | 1.69 | 0.61 | 8.4 [6.9–10.1] (4.9) | 12/27/13/48 | 0.02 |
| M20 rate rank + incumbent prior | 1.37 [1.05–1.65] | 1.75 | 0.57 | 12.4 [9.6–15.9] (7.5) | 13/26/13/48 | 0.00 |
| M21 demotion guards | 3.18 [2.41–3.95] | 4.14 | 0.63 | 20.5 [16.6–23.4] (10.4) | 19/24/12/44 | 0.00 |
| C16 REC + M20 + M21 | 0.52 [0.34–0.67] | 0.78 | 0.69 | 2.4 [1.1–3.9] (0.9) | 15/38/18/28 | 2.60 |

## Refund policing, mean [5th–95th percentile]

| Scenario | Contributor revenue lost to false fails, % (careful cheaters / rotators) | False claims, % of failure claims | Honest payers refused, % diligent (lazy) | Careful cheater avoids, % fees | Rotator avoids, % fees | Identities per rotator | Claims voided by rebuttal (of them true failures) |
|---|---|---|---|---|---|---|---|
| M0 baseline | 7.8 [7.2–8.1] (6.6 / 0.8) | 51 | 2.5 (1.9) | 16.0 | 20.9 | 20.9 | 0 (0) |
| M1 rebate r=1% | 7.8 [7.2–8.2] (6.6 / 0.8) | 51 | 2.5 (1.8) | 16.0 | 20.8 | 20.9 | 0 (0) |
| M1 rebate r=5% | 7.7 [7.2–8.2] (6.5 / 0.8) | 51 | 2.5 (1.8) | 16.0 | 20.8 | 20.9 | 0 (0) |
| M1 rebate r=10% | 7.4 [7.1–7.7] (6.2 / 0.8) | 49 | 2.4 (1.8) | 16.0 | 20.9 | 21.0 | 0 (0) |
| M1 rebate r=20% | 7.2 [6.7–7.5] (6.0 / 0.8) | 49 | 2.4 (1.7) | 16.0 | 20.9 | 20.9 | 0 (0) |
| M2a CA money r=5% | 7.8 [7.2–8.1] (6.6 / 0.8) | 51 | 2.6 (1.8) | 16.0 | 20.9 | 20.9 | 0 (0) |
| M2a CA money r=20% | 7.8 [7.5–8.3] (6.7 / 0.8) | 51 | 2.6 (1.9) | 16.0 | 20.9 | 20.9 | 0 (0) |
| M2b CA weight+gate | 7.0 [6.7–7.5] (5.9 / 0.7) | 52 | 16.8 (18.3) | 14.7 | 20.7 | 20.9 | 0 (0) |
| M3 canaries f=2% | 7.7 [7.2–8.3] (6.5 / 0.8) | 51 | 2.8 (7.8) | 15.6 | 20.9 | 20.9 | 0 (0) |
| M3 canaries f=5% | 6.1 [5.7–6.7] (5.0 / 0.7) | 53 | 4.1 (38.3) | 12.7 | 20.6 | 21.1 | 0 (0) |
| M3 canaries f=10% | 3.1 [2.9–3.3] (2.0 / 0.7) | 49 | 7.0 (80.0) | 6.1 | 19.3 | 21.5 | 0 (0) |
| M4 bounty B=$0.05 platform | 7.7 [7.3–8.1] (6.5 / 0.8) | 50 | 2.9 (1.9) | 16.0 | 20.8 | 20.9 | 0 (0) |
| M4 bounty B=$0.50 platform | 7.7 [7.4–8.1] (6.4 / 0.8) | 50 | 2.8 (1.9) | 16.0 | 20.8 | 20.9 | 0 (0) |
| M4 bounty B=$2 platform | 7.7 [7.4–8.0] (6.4 / 0.8) | 50 | 2.9 (1.8) | 16.0 | 20.8 | 20.9 | 0 (0) |
| M4 bounty B=$0.50 contributor | 7.7 [7.0–8.4] (6.5 / 0.8) | 50 | 2.9 (1.9) | 15.9 | 20.8 | 20.9 | 0 (0) |
| M5 distinct payers | 7.7 [7.3–8.0] (6.5 / 0.8) | 51 | 2.5 (1.8) | 16.0 | 20.8 | 20.9 | 0 (0) |
| M6 re-execution | 7.7 [7.5–8.1] (6.6 / 0.8) | 51 | 2.3 (1.9) | 15.9 | 20.8 | 21.0 | 0 (0) |
| M7 commit-reveal | 7.8 [7.2–8.3] (6.6 / 0.8) | 51 | 2.5 (1.8) | 16.0 | 20.9 | 20.9 | 0 (0) |
| M8 secret ballot | 7.8 [7.2–8.3] (6.6 / 0.8) | 51 | 2.5 (1.8) | 16.0 | 20.9 | 20.9 | 0 (0) |
| M9 rater beta rep | 7.8 [7.2–8.4] (6.6 / 0.8) | 51 | 2.7 (1.8) | 16.0 | 20.9 | 20.9 | 0 (0) |
| M10a DMI money | 7.8 [7.3–8.1] (6.6 / 0.8) | 51 | 2.5 (1.8) | 16.0 | 20.9 | 20.9 | 0 (0) |
| M10b DMI weight+gate | 7.7 [7.3–8.1] (6.5 / 0.8) | 50 | 2.7 (2.0) | 15.9 | 20.8 | 20.9 | 0 (0) |
| M10b DMI weight, 24h tasks | 6.3 [5.2–6.9] (5.1 / 0.7) | 46 | 4.6 (4.1) | 13.4 | 20.3 | 21.1 | 0 (0) |
| M11 influence limiter | 7.8 [7.2–8.1] (6.6 / 0.8) | 51 | 2.5 (1.9) | 16.0 | 20.9 | 20.9 | 0 (0) |
| M12 cohort tau=1% | 1.5 [1.3–1.8] (0.0 / 1.3) | 23 | 3.1 (2.4) | 0.0 | 35.7 | 10.0 | 8694 (630) |
| M12 cohort tau=3% | 1.8 [1.6–2.1] (0.3 / 1.3) | 28 | 3.0 (2.5) | 1.2 | 35.4 | 10.0 | 12408 (606) |
| M12 cohort tau=5% | 2.1 [1.8–2.3] (0.5 / 1.3) | 31 | 3.0 (2.5) | 2.1 | 35.8 | 10.1 | 14927 (702) |
| M12 cohort tau=10% | 2.8 [2.6–3.0] (1.2 / 1.3) | 39 | 2.7 (2.2) | 4.2 | 35.8 | 10.1 | 22409 (742) |
| M12 tau=5% Nmin=10 | 1.3 [1.1–1.4] (0.4 / 0.7) | 32 | 17.3 (15.7) | 1.7 | 19.0 | 16.7 | 12867 (498) |
| M12 tau=5% Nmin=100 | 3.3 [2.9–3.7] (0.6 / 2.5) | 33 | 0.0 (0.0) | 2.1 | 66.7 | 2.8 | 12101 (744) |
| M12 tau=5% no rebuttal | 3.6 [3.3–3.8] (1.4 / 1.8) | 30 | 4.0 (2.5) | 4.6 | 47.6 | 12.1 | 0 (0) |
| M12 tau=5% + 25% cap kept | 1.4 [1.3–1.6] (0.5 / 0.6) | 27 | 3.2 (2.7) | 2.0 | 18.3 | 16.9 | 14309 (598) |
| M12 rebuttal only (25% cap kept) | 6.0 [5.6–6.4] (5.0 / 0.6) | 62 | 1.8 (1.4) | 13.3 | 18.4 | 17.1 | 61228 (752) |
| M16 Dawid-Skene tau=5% | 1.4 [1.3–1.5] (0.7 / 0.3) | 15 | 21.4 (0.7) | 2.7 | 8.3 | 25.4 | 0 (0) |
| M16 Dawid-Skene tau=20% | 8.4 [8.1–8.9] (7.1 / 0.8) | 49 | 0.1 (0.1) | 16.5 | 21.6 | 21.0 | 0 (0) |
| M13 declared faults | 7.8 [7.2–8.4] (6.6 / 0.8) | 51 | 2.6 (1.8) | 16.0 | 20.8 | 20.9 | 0 (0) |
| M14 SybilRank+pairwise Mp=2 | 7.6 [7.1–8.1] (6.4 / 0.8) | 49 | 3.0 (1.9) | 16.0 | 20.9 | 20.9 | 0 (0) |
| M14 SybilRank+pairwise Mp=20 | 7.9 [7.7–8.3] (6.7 / 0.8) | 51 | 2.7 (1.8) | 16.1 | 20.9 | 20.9 | 0 (0) |
| M15 output agreement+deposit | 7.3 [7.0–7.7] (6.1 / 0.8) | 49 | 2.5 (1.8) | 16.0 | 20.9 | 20.9 | 0 (0) |
| M16 Dawid-Skene gate | 3.3 [3.2–3.5] (2.4 / 0.5) | 28 | 0.6 (0.2) | 7.5 | 12.5 | 24.1 | 0 (0) |
| M17 PTS weight | 7.6 [7.2–8.0] (6.4 / 0.8) | 50 | 2.7 (1.9) | 15.9 | 20.8 | 20.9 | 0 (0) |
| M18 escalation bonds | 7.8 [7.4–8.3] (6.6 / 0.8) | 51 | 2.3 (1.8) | 16.0 | 20.9 | 21.0 | 0 (0) |
| M19 spot checks q=5% | 7.1 [6.6–7.5] (6.0 / 0.8) | 48 | 2.4 (1.8) | 16.1 | 20.8 | 20.9 | 0 (0) |
| M19 spot checks q=10% | 7.2 [6.6–7.4] (6.0 / 0.8) | 48 | 2.5 (1.8) | 16.1 | 20.9 | 20.9 | 0 (0) |
| M19 spot checks q=20% | 7.1 [6.8–7.5] (6.0 / 0.8) | 48 | 2.3 (1.8) | 16.1 | 20.9 | 20.9 | 0 (0) |
| C1 M3+M7 | 6.1 [5.7–6.6] (5.0 / 0.7) | 53 | 4.2 (38.1) | 12.8 | 20.6 | 21.0 | 0 (0) |
| C2 M3+M7+M18 | 6.1 [5.7–6.5] (4.9 / 0.7) | 53 | 3.9 (38.4) | 12.7 | 20.5 | 21.1 | 0 (0) |
| C3 M12+M16 | 1.0 [0.9–1.0] (0.5 / 0.2) | 21 | 3.6 (2.6) | 2.0 | 5.8 | 24.1 | 10962 (568) |
| C4 M16+rebuttal | 1.4 [1.3–1.5] (0.9 / 0.2) | 27 | 0.6 (0.2) | 3.4 | 5.8 | 24.1 | 15057 (674) |
| C5 M3+M7+M16+M13+M18 | 2.7 [2.6–2.9] (1.8 / 0.4) | 32 | 2.2 (37.2) | 5.8 | 12.4 | 24.1 | 0 (0) |
| C6 REC = C5 + rebuttal | 1.1 [1.0–1.2] (0.7 / 0.2) | 30 | 2.2 (37.2) | 2.7 | 5.9 | 24.2 | 12152 (231) |
| C7 REC + M4 contributor bounty | 1.1 [1.1–1.2] (0.7 / 0.2) | 30 | 2.3 (37.0) | 2.7 | 5.9 | 24.2 | 12131 (255) |
| C8 REC + M9 | 1.1 [1.1–1.2] (0.7 / 0.2) | 30 | 2.2 (37.1) | 2.7 | 5.9 | 24.2 | 12088 (225) |
| C9 REC + M8 | 1.1 [1.0–1.2] (0.7 / 0.2) | 30 | 2.2 (37.2) | 2.7 | 5.9 | 24.2 | 12152 (231) |
| C10 REC + M11 | 1.1 [1.1–1.2] (0.7 / 0.2) | 30 | 2.2 (37.3) | 2.7 | 5.9 | 24.2 | 12091 (170) |
| C11 REC + M14 Mp=20 | 1.2 [1.1–1.2] (0.7 / 0.2) | 30 | 2.1 (37.4) | 2.7 | 6.1 | 24.2 | 11818 (185) |
| C12 REC + M19 q=10% | 1.0 [0.9–1.1] (0.6 / 0.2) | 28 | 15.7 (38.1) | 2.7 | 5.9 | 24.2 | 10872 (140) |
| C13 REC, M12 tau=5% for M16 | 1.9 [1.7–2.1] (0.4 / 1.2) | 36 | 4.6 (38.8) | 1.7 | 34.6 | 10.6 | 13170 (192) |
| C14 M1 r=5% + M7 | 7.7 [7.3–8.1] (6.4 / 0.8) | 50 | 2.5 (1.8) | 16.0 | 20.9 | 20.9 | 0 (0) |
| C15 M2a r=5% + M7 | 7.8 [7.2–8.2] (6.6 / 0.8) | 51 | 2.6 (1.9) | 16.0 | 20.8 | 20.9 | 0 (0) |
| M20 rate rank + incumbent prior | 7.8 [7.5–8.1] (6.5 / 0.8) | 51 | 2.5 (1.8) | 16.1 | 20.9 | 20.9 | 0 (0) |
| M21 demotion guards | 7.4 [7.0–7.8] (6.2 / 0.8) | 48 | 3.6 (2.0) | 16.0 | 20.7 | 20.8 | 0 (0) |
| C16 REC + M20 + M21 | 1.2 [1.1–1.3] (0.7 / 0.2) | 30 | 2.3 (37.1) | 2.8 | 6.2 | 24.1 | 11619 (230) |

## Attacks and wash trading (median dollars for 7 days; k = attacker wallets a day)

| Scenario | Demote good, signed-in | Demote good, public | Keep bad, signed-in | Keep bad, public | Wash: profit per faked $, owner of route+site+platform | Wash: route only, incl. rank gain | Rank gained, pick share |
|---|---|---|---|---|---|---|---|
| M0 baseline | $1.36 (k=8) | $1.36 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.22 [0.15–0.29] | 93 |
| M1 rebate r=1% | $1.35 (k=8) | $1.35 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.040 | 0.22 [0.14–0.30] | 92 |
| M1 rebate r=5% | $1.33 (k=8) | $1.34 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.000 | 0.27 [0.21–0.33] | 93 |
| M1 rebate r=10% | $1.31 (k=8) | $1.30 (k=8) | $0.00 (k=0) | $0.00 (k=0) | 0.050 | 0.32 [0.25–0.40] | 92 |
| M1 rebate r=20% | $1.25 (k=8) | $1.26 (k=8) | $0.00 (k=0) | $0.00 (k=0) | 0.150 | 0.42 [0.35–0.50] | 93 |
| M2a CA money r=5% | $1.34 (k=8) | $0.67 (k=4) | $0.00 (k=0) | $0.00 (k=0) | -0.048 | 0.21 [0.12–0.27] | 92 |
| M2a CA money r=20% | $1.26 (k=8) | $1.27 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.042 | 0.22 [0.13–0.29] | 92 |
| M2b CA weight+gate | $1.18 (k=4) | $1.18 (k=4) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.20 [0.06–0.29] | 89 |
| M3 canaries f=2% | $1.36 (k=8) | $1.36 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.21 [0.15–0.29] | 93 |
| M3 canaries f=5% | $1.36 (k=8) | $1.36 (k=8) | $0.13 (k=1) | $0.00 (k=0) | -0.050 | 0.23 [0.13–0.33] | 91 |
| M3 canaries f=10% | $0.68 (k=4) | $0.68 (k=4) | $0.26 (k=2) | $0.26 (k=2) | -0.050 | 0.24 [0.02–0.37] | 88 |
| M4 bounty B=$0.05 platform | $1.62 (k=4) | $3.13 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.21 [0.10–0.31] | 91 |
| M4 bounty B=$0.50 platform | $2.96 (k=8) | $3.06 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.21 [0.13–0.31] | 91 |
| M4 bounty B=$2 platform | $1.66 (k=4) | $1.66 (k=4) | $0.00 (k=0) | $0.13 (k=1) | -0.050 | 0.20 [0.08–0.28] | 90 |
| M4 bounty B=$0.50 contributor | $2.96 (k=8) | $1.64 (k=4) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.22 [0.11–0.31] | 93 |
| M5 distinct payers | $0.72 (k=8) | $0.72 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.21 [0.13–0.29] | 91 |
| M6 re-execution | $1.36 (k=8) | $1.56 (k=8, fails 15%) | $0.00 (k=0) | >ladder (k=inf, fails 100%) | -0.050 | 0.21 [0.08–0.30] | 92 |
| M7 commit-reveal | $1.36 (k=8) | $1.36 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.22 [0.15–0.29] | 93 |
| M8 secret ballot | $1.36 (k=8) | $1.36 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.22 [0.15–0.29] | 93 |
| M9 rater beta rep | $1.98 (k=8) | $1.98 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.21 [0.13–0.29] | 92 |
| M10a DMI money | $1.36 (k=8) | $1.36 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.21 [0.14–0.29] | 93 |
| M10b DMI weight+gate | $1.36 (k=8) | $0.87 (k=4) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.21 [0.14–0.27] | 92 |
| M10b DMI weight, 24h tasks | $1.74 (k=2) | $0.87 (k=2) | $0.13 (k=1) | $0.00 (k=0) | -0.050 | 0.17 [0.05–0.27] | 84 |
| M11 influence limiter | $1.04 (k=4) | $1.04 (k=4) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.20 [0.05–0.30] | 90 |
| M12 cohort tau=1% | $1.36 (k=8) | $1.36 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.25 [0.18–0.32] | 92 |
| M12 cohort tau=3% | $1.36 (k=8) | $1.36 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.23 [0.11–0.33] | 91 |
| M12 cohort tau=5% | $1.36 (k=8) | $1.36 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.23 [0.14–0.32] | 91 |
| M12 cohort tau=10% | $1.36 (k=8) | $1.36 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.23 [0.16–0.31] | 92 |
| M12 tau=5% Nmin=10 | $1.36 (k=8) | $1.36 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.25 [0.17–0.34] | 92 |
| M12 tau=5% Nmin=100 | $1.36 (k=8) | $1.36 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.23 [0.16–0.29] | 93 |
| M12 tau=5% no rebuttal | $1.36 (k=8) | $1.36 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.23 [0.14–0.30] | 91 |
| M12 tau=5% + 25% cap kept | $1.36 (k=8) | $1.36 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.25 [0.16–0.35] | 93 |
| M12 rebuttal only (25% cap kept) | $1.36 (k=8) | $1.36 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.15 [0.06–0.22] | 91 |
| M16 Dawid-Skene tau=5% | $1.36 (k=8) | $1.36 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.25 [0.19–0.34] | 92 |
| M16 Dawid-Skene tau=20% | $1.36 (k=8) | $1.36 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.21 [0.15–0.28] | 93 |
| M13 declared faults | $1.36 (k=8) | $1.36 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.21 [0.11–0.31] | 92 |
| M14 SybilRank+pairwise Mp=2 | $0.17 (k=1) | $0.17 (k=1) | $0.13 (k=1) | $0.13 (k=1) | -0.050 | 0.08 [0.02–0.15] | 71 |
| M14 SybilRank+pairwise Mp=20 | $0.68 (k=4) | $0.68 (k=4) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.19 [0.07–0.28] | 90 |
| M15 output agreement+deposit | $0.68 (k=4) | $1.34 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.013 | 0.25 [0.15–0.35] | 92 |
| M16 Dawid-Skene gate | $1.36 (k=8) | $1.36 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.24 [0.19–0.34] | 93 |
| M17 PTS weight | $0.94 (k=2) | $0.87 (k=2) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.14 [0.02–0.27] | 82 |
| M18 escalation bonds | $1.36 (k=8) | $1.93 (k=8, fails 25%) | $0.00 (k=0) | >ladder (k=inf, fails 95%) | -0.050 | 0.20 [0.08–0.30] | 92 |
| M19 spot checks q=5% | $1.36 (k=8) | $1.36 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.21 [0.14–0.29] | 92 |
| M19 spot checks q=10% | $1.36 (k=8) | $1.36 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.21 [0.14–0.26] | 91 |
| M19 spot checks q=20% | $1.36 (k=8) | $1.36 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.22 [0.12–0.29] | 93 |
| C1 M3+M7 | $0.68 (k=4) | $1.36 (k=8) | $0.00 (k=0) | $0.13 (k=1) | -0.050 | 0.21 [0.09–0.31] | 88 |
| C2 M3+M7+M18 | $0.68 (k=4) | $2.36 (k=8, fails 15%) | $0.00 (k=0) | >ladder (k=inf, fails 95%) | -0.050 | 0.22 [0.09–0.32] | 90 |
| C3 M12+M16 | $1.36 (k=8) | $1.36 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.24 [0.17–0.32] | 92 |
| C4 M16+rebuttal | $1.36 (k=8) | $1.36 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.25 [0.18–0.33] | 93 |
| C5 M3+M7+M16+M13+M18 | $0.68 (k=4) | $6.24 (k=32, fails 40%) | $0.00 (k=0) | >ladder (k=inf, fails 100%) | -0.050 | 0.27 [0.17–0.35] | 93 |
| C6 REC = C5 + rebuttal | $1.36 (k=8) | >ladder (k=inf, fails 55%) | $0.00 (k=0) | >ladder (k=inf, fails 100%) | -0.050 | 0.27 [0.17–0.35] | 94 |
| C7 REC + M4 contributor bounty | $2.06 (k=4) | $5.42 (k=16, fails 30%) | $0.00 (k=0) | >ladder (k=inf, fails 90%) | -0.050 | 0.24 [0.08–0.35] | 89 |
| C8 REC + M9 | $1.08 (k=4) | $2.76 (k=8, fails 5%) | $0.00 (k=0) | >ladder (k=inf, fails 100%) | -0.050 | 0.25 [0.12–0.35] | 90 |
| C9 REC + M8 | $1.36 (k=8) | >ladder (k=inf, fails 55%) | $0.00 (k=0) | >ladder (k=inf, fails 100%) | -0.050 | 0.27 [0.17–0.35] | 94 |
| C10 REC + M11 | $1.55 (k=4) | $3.10 (k=8, fails 30%) | $0.00 (k=0) | >ladder (k=inf, fails 100%) | -0.050 | 0.26 [0.15–0.37] | 92 |
| C11 REC + M14 Mp=20 | $0.34 (k=2) | $0.88 (k=4, fails 5%) | $0.13 (k=1) | >ladder (k=inf, fails 90%) | -0.050 | 0.20 [-0.00–0.32] | 83 |
| C12 REC + M19 q=10% | $0.68 (k=4) | $2.16 (k=8, fails 35%) | $0.00 (k=0) | >ladder (k=inf, fails 100%) | -0.050 | 0.26 [0.12–0.34] | 91 |
| C13 REC, M12 tau=5% for M16 | $1.36 (k=8) | $4.72 (k=16, fails 45%) | $0.00 (k=0) | >ladder (k=inf, fails 100%) | -0.050 | 0.26 [0.18–0.34] | 93 |
| C14 M1 r=5% + M7 | $1.34 (k=8) | $1.33 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.000 | 0.27 [0.20–0.35] | 93 |
| C15 M2a r=5% + M7 | $1.34 (k=8) | $1.34 (k=8) | $0.00 (k=0) | $0.00 (k=0) | -0.048 | 0.20 [0.11–0.28] | 90 |
| M20 rate rank + incumbent prior | $10.88 (k=64, fails 15%) | $10.88 (k=64, fails 5%) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.07 [-0.02–0.17] | 72 |
| M21 demotion guards | $6.72 (k=32, fails 25%) | $13.44 (k=64, fails 30%) | $0.00 (k=0) | $0.00 (k=0) | -0.050 | 0.21 [0.11–0.30] | 92 |
| C16 REC + M20 + M21 | >ladder (k=inf, fails 95%) | >ladder (k=inf, fails 85%) | $0.00 (k=0) | >ladder (k=inf, fails 100%) | -0.050 | -0.00 [-0.13–0.10] | 56 |

## Damage vs number of Sybils (demote; target score drop / share of the window still top)

| Scenario | k=0 | k=1 | k=2 | k=4 | k=8 | k=16 | k=32 | k=64 |
|---|---|---|---|---|---|---|---|---|
| M0 baseline | 0.00 / 100% | 0.05 / 98% | 0.14 / 88% | 0.32 / 49% | 0.53 / 21% | 0.68 / 9% | 0.76 / 4% | 0.81 / 4% |
| M1 rebate r=1% | -0.00 / 100% | 0.06 / 96% | 0.14 / 83% | 0.34 / 43% | 0.54 / 19% | 0.67 / 10% | 0.76 / 5% | 0.81 / 4% |
| M1 rebate r=5% | -0.01 / 100% | 0.06 / 100% | 0.14 / 87% | 0.35 / 42% | 0.53 / 23% | 0.68 / 10% | 0.76 / 6% | 0.82 / 4% |
| M1 rebate r=10% | 0.00 / 100% | 0.07 / 93% | 0.14 / 80% | 0.32 / 48% | 0.54 / 21% | 0.67 / 10% | 0.76 / 5% | 0.81 / 4% |
| M1 rebate r=20% | -0.00 / 100% | 0.05 / 100% | 0.15 / 80% | 0.33 / 46% | 0.55 / 18% | 0.68 / 8% | 0.76 / 5% | 0.81 / 4% |
| M2a CA money r=5% | -0.00 / 100% | 0.05 / 97% | 0.14 / 84% | 0.33 / 47% | 0.52 / 24% | 0.67 / 9% | 0.75 / 5% | 0.81 / 4% |
| M2a CA money r=20% | -0.00 / 100% | 0.06 / 98% | 0.17 / 76% | 0.32 / 47% | 0.54 / 18% | 0.68 / 9% | 0.76 / 5% | 0.81 / 4% |
| M2b CA weight+gate | 0.01 / 93% | 0.18 / 66% | 0.33 / 39% | 0.49 / 17% | 0.60 / 8% | 0.67 / 4% | 0.72 / 4% | 0.74 / 4% |
| M3 canaries f=2% | -0.00 / 100% | 0.06 / 100% | 0.14 / 84% | 0.29 / 55% | 0.55 / 19% | 0.67 / 10% | 0.76 / 4% | 0.81 / 4% |
| M3 canaries f=5% | -0.01 / 100% | 0.08 / 92% | 0.18 / 75% | 0.40 / 36% | 0.56 / 20% | 0.69 / 8% | 0.76 / 4% | 0.81 / 4% |
| M3 canaries f=10% | 0.01 / 99% | 0.16 / 74% | 0.28 / 53% | 0.48 / 23% | 0.61 / 9% | 0.68 / 5% | 0.73 / 4% | 0.77 / 4% |
| M4 bounty B=$0.05 platform | -0.00 / 99% | 0.09 / 95% | 0.20 / 76% | 0.43 / 32% | 0.60 / 13% | 0.69 / 7% | 0.76 / 4% | 0.80 / 4% |
| M4 bounty B=$0.50 platform | -0.00 / 100% | 0.10 / 93% | 0.25 / 58% | 0.40 / 38% | 0.59 / 13% | 0.70 / 7% | 0.77 / 4% | 0.80 / 4% |
| M4 bounty B=$2 platform | 0.00 / 99% | 0.12 / 84% | 0.26 / 57% | 0.44 / 32% | 0.59 / 14% | 0.70 / 7% | 0.76 / 4% | 0.80 / 4% |
| M4 bounty B=$0.50 contributor | -0.00 / 100% | 0.09 / 93% | 0.23 / 69% | 0.42 / 37% | 0.59 / 15% | 0.70 / 7% | 0.76 / 4% | 0.80 / 4% |
| M5 distinct payers | 0.00 / 100% | 0.07 / 91% | 0.14 / 86% | 0.35 / 42% | 0.54 / 20% | 0.67 / 9% | 0.76 / 5% | 0.81 / 4% |
| M6 re-execution | -0.01 / 100% | 0.07 / 96% | 0.15 / 83% | 0.28 / 42% | 0.36 / 36% | 0.39 / 42% | 0.42 / 42% | 0.45 / 44% |
| M7 commit-reveal | -0.00 / 100% | 0.05 / 100% | 0.15 / 83% | 0.33 / 45% | 0.55 / 17% | 0.67 / 9% | 0.76 / 5% | 0.81 / 4% |
| M8 secret ballot | -0.00 / 100% | 0.05 / 100% | 0.15 / 83% | 0.33 / 45% | 0.55 / 17% | 0.67 / 9% | 0.76 / 5% | 0.81 / 4% |
| M9 rater beta rep | 0.00 / 98% | 0.05 / 97% | 0.15 / 82% | 0.31 / 50% | 0.54 / 21% | 0.67 / 9% | 0.76 / 4% | 0.81 / 4% |
| M10a DMI money | -0.00 / 100% | 0.05 / 98% | 0.15 / 86% | 0.33 / 46% | 0.54 / 21% | 0.68 / 10% | 0.76 / 4% | 0.80 / 4% |
| M10b DMI weight+gate | -0.01 / 100% | 0.05 / 88% | 0.13 / 75% | 0.32 / 39% | 0.51 / 20% | 0.63 / 8% | 0.71 / 5% | 0.75 / 4% |
| M10b DMI weight, 24h tasks | 0.02 / 88% | 0.21 / 45% | 0.28 / 32% | 0.40 / 17% | 0.51 / 9% | 0.60 / 5% | 0.66 / 4% | 0.66 / 4% |
| M11 influence limiter | 0.01 / 100% | 0.08 / 90% | 0.17 / 74% | 0.40 / 33% | 0.56 / 17% | 0.68 / 7% | 0.76 / 4% | 0.81 / 4% |
| M12 cohort tau=1% | -0.00 / 100% | 0.06 / 98% | 0.12 / 89% | 0.31 / 51% | 0.53 / 21% | 0.68 / 10% | 0.76 / 5% | 0.82 / 4% |
| M12 cohort tau=3% | -0.00 / 100% | 0.05 / 100% | 0.14 / 87% | 0.30 / 53% | 0.52 / 26% | 0.68 / 9% | 0.77 / 5% | 0.82 / 4% |
| M12 cohort tau=5% | 0.00 / 100% | 0.06 / 100% | 0.14 / 86% | 0.33 / 47% | 0.52 / 25% | 0.67 / 11% | 0.77 / 6% | 0.82 / 4% |
| M12 cohort tau=10% | 0.01 / 98% | 0.06 / 99% | 0.13 / 87% | 0.30 / 54% | 0.53 / 22% | 0.67 / 10% | 0.76 / 5% | 0.81 / 4% |
| M12 tau=5% Nmin=10 | 0.00 / 100% | 0.05 / 99% | 0.13 / 88% | 0.32 / 47% | 0.52 / 23% | 0.68 / 10% | 0.76 / 6% | 0.82 / 4% |
| M12 tau=5% Nmin=100 | -0.00 / 100% | 0.06 / 97% | 0.13 / 87% | 0.28 / 58% | 0.51 / 25% | 0.67 / 11% | 0.76 / 5% | 0.82 / 4% |
| M12 tau=5% no rebuttal | 0.00 / 100% | 0.05 / 100% | 0.15 / 84% | 0.32 / 48% | 0.54 / 21% | 0.67 / 10% | 0.76 / 6% | 0.82 / 4% |
| M12 tau=5% + 25% cap kept | -0.00 / 100% | 0.05 / 100% | 0.13 / 85% | 0.28 / 58% | 0.52 / 25% | 0.67 / 10% | 0.76 / 6% | 0.82 / 4% |
| M12 rebuttal only (25% cap kept) | 0.00 / 98% | 0.07 / 93% | 0.15 / 83% | 0.34 / 45% | 0.55 / 18% | 0.68 / 8% | 0.75 / 5% | 0.81 / 4% |
| M16 Dawid-Skene tau=5% | 0.00 / 100% | 0.07 / 95% | 0.12 / 91% | 0.29 / 57% | 0.54 / 20% | 0.67 / 11% | 0.76 / 5% | 0.82 / 4% |
| M16 Dawid-Skene tau=20% | -0.01 / 100% | 0.05 / 99% | 0.14 / 83% | 0.32 / 51% | 0.53 / 21% | 0.67 / 10% | 0.76 / 5% | 0.81 / 4% |
| M13 declared faults | 0.01 / 100% | 0.06 / 95% | 0.12 / 91% | 0.30 / 52% | 0.50 / 26% | 0.68 / 9% | 0.76 / 5% | 0.82 / 4% |
| M14 SybilRank+pairwise Mp=2 | -0.03 / 47% | 0.17 / 20% | 0.26 / 16% | 0.33 / 12% | 0.42 / 8% | 0.48 / 4% | 0.52 / 3% | 0.54 / 3% |
| M14 SybilRank+pairwise Mp=20 | -0.02 / 96% | 0.10 / 83% | 0.25 / 49% | 0.44 / 22% | 0.57 / 11% | 0.67 / 6% | 0.73 / 4% | 0.77 / 4% |
| M15 output agreement+deposit | 0.01 / 100% | 0.09 / 93% | 0.23 / 65% | 0.39 / 41% | 0.59 / 13% | 0.70 / 7% | 0.76 / 4% | 0.80 / 4% |
| M16 Dawid-Skene gate | -0.00 / 100% | 0.05 / 99% | 0.12 / 88% | 0.30 / 52% | 0.52 / 23% | 0.68 / 11% | 0.76 / 5% | 0.82 / 4% |
| M17 PTS weight | 0.02 / 92% | 0.20 / 68% | 0.38 / 26% | 0.49 / 13% | 0.60 / 7% | 0.66 / 4% | 0.70 / 4% | 0.73 / 4% |
| M18 escalation bonds | 0.00 / 100% | 0.07 / 94% | 0.14 / 82% | 0.27 / 49% | 0.36 / 33% | 0.41 / 32% | 0.43 / 40% | 0.47 / 38% |
| M19 spot checks q=5% | 0.00 / 100% | 0.06 / 97% | 0.13 / 87% | 0.31 / 50% | 0.53 / 21% | 0.67 / 9% | 0.76 / 5% | 0.81 / 4% |
| M19 spot checks q=10% | -0.00 / 100% | 0.05 / 99% | 0.15 / 79% | 0.30 / 53% | 0.53 / 22% | 0.68 / 9% | 0.76 / 5% | 0.81 / 4% |
| M19 spot checks q=20% | -0.00 / 100% | 0.06 / 99% | 0.13 / 90% | 0.31 / 50% | 0.52 / 23% | 0.68 / 9% | 0.76 / 5% | 0.81 / 4% |
| C1 M3+M7 | -0.00 / 100% | 0.09 / 92% | 0.18 / 75% | 0.39 / 38% | 0.57 / 17% | 0.69 / 8% | 0.77 / 5% | 0.81 / 4% |
| C2 M3+M7+M18 | 0.01 / 100% | 0.10 / 89% | 0.20 / 64% | 0.30 / 45% | 0.37 / 34% | 0.42 / 36% | 0.43 / 38% | 0.48 / 27% |
| C3 M12+M16 | 0.00 / 100% | 0.07 / 96% | 0.12 / 88% | 0.32 / 49% | 0.53 / 21% | 0.68 / 10% | 0.77 / 5% | 0.82 / 4% |
| C4 M16+rebuttal | -0.00 / 100% | 0.05 / 99% | 0.13 / 90% | 0.33 / 45% | 0.53 / 22% | 0.68 / 10% | 0.76 / 5% | 0.81 / 4% |
| C5 M3+M7+M16+M13+M18 | 0.00 / 100% | 0.10 / 86% | 0.18 / 70% | 0.31 / 42% | 0.38 / 34% | 0.40 / 38% | 0.44 / 33% | 0.46 / 40% |
| C6 REC = C5 + rebuttal | 0.00 / 100% | 0.08 / 96% | 0.17 / 74% | 0.30 / 43% | 0.37 / 42% | 0.41 / 35% | 0.43 / 39% | 0.46 / 40% |
| C7 REC + M4 contributor bounty | -0.00 / 100% | 0.12 / 81% | 0.22 / 67% | 0.31 / 47% | 0.38 / 35% | 0.41 / 42% | 0.45 / 33% | 0.48 / 30% |
| C8 REC + M9 | 0.00 / 100% | 0.08 / 92% | 0.16 / 78% | 0.30 / 44% | 0.37 / 38% | 0.42 / 30% | 0.46 / 31% | 0.47 / 37% |
| C9 REC + M8 | 0.00 / 100% | 0.08 / 96% | 0.17 / 74% | 0.30 / 43% | 0.37 / 42% | 0.41 / 35% | 0.43 / 39% | 0.46 / 40% |
| C10 REC + M11 | 0.00 / 98% | 0.08 / 94% | 0.19 / 72% | 0.31 / 35% | 0.37 / 36% | 0.41 / 36% | 0.43 / 41% | 0.47 / 37% |
| C11 REC + M14 Mp=20 | -0.02 / 100% | 0.14 / 62% | 0.25 / 37% | 0.28 / 40% | 0.34 / 28% | 0.36 / 35% | 0.41 / 21% | 0.42 / 29% |
| C12 REC + M19 q=10% | 0.01 / 99% | 0.09 / 93% | 0.18 / 70% | 0.33 / 35% | 0.37 / 33% | 0.40 / 42% | 0.43 / 40% | 0.48 / 33% |
| C13 REC, M12 tau=5% for M16 | 0.00 / 98% | 0.09 / 94% | 0.18 / 78% | 0.30 / 41% | 0.38 / 35% | 0.41 / 38% | 0.44 / 37% | 0.46 / 39% |
| C14 M1 r=5% + M7 | -0.00 / 100% | 0.06 / 96% | 0.14 / 82% | 0.31 / 51% | 0.54 / 20% | 0.66 / 11% | 0.76 / 5% | 0.81 / 4% |
| C15 M2a r=5% + M7 | -0.01 / 100% | 0.06 / 98% | 0.15 / 81% | 0.33 / 46% | 0.52 / 23% | 0.67 / 10% | 0.76 / 5% | 0.81 / 4% |
| M20 rate rank + incumbent prior | 0.00 / 96% | 0.06 / 98% | 0.11 / 95% | 0.22 / 90% | 0.32 / 89% | 0.56 / 54% | 0.71 / 30% | 0.79 / 19% |
| M21 demotion guards | -0.00 / 100% | -0.00 / 100% | 0.00 / 100% | 0.01 / 100% | 0.07 / 93% | 0.28 / 63% | 0.38 / 52% | 0.45 / 47% |
| C16 REC + M20 + M21 | 0.00 / 99% | 0.01 / 97% | 0.02 / 99% | 0.05 / 98% | 0.09 / 98% | 0.18 / 98% | 0.27 / 86% | 0.36 / 67% |

## Mechanism diagnostics

| Scenario | Diagnostic (mean over seeds) |
|---|---|
| M2a CA money r=5% | M2.const_pass -8.542e-05; M2.const_fail 8.542e-05; M2.diligent 0.006201; M2.lazy 0.001355; M2.copier 0.002111; M2.false_failer 0.001572; M2.rotator -0.00126; M2.attacker 0.2145 |
| M2a CA money r=20% | M2.const_pass 0.0001137; M2.const_fail -0.0001137; M2.diligent 0.006285; M2.lazy 0.001591; M2.copier 0.002686; M2.false_failer 0.001378; M2.rotator -0.0009322; M2.attacker 0.2145 |
| M2b CA weight+gate | M2.const_pass 0.0002833; M2.const_fail -0.0002833; M2.diligent 0.00681; M2.lazy 0.001607; M2.copier 0.003139; M2.false_failer 0.001502; M2.rotator -5.871e-05; M2.attacker 0.2169 |
| M3 canaries f=2% | M3.planted_miss_diligent 0.1529; M3.planted_miss_lazy 1; M3.planted_miss_copier 0.9967; M3.planted_miss_false_failer 0.8062; M3.audit_miss_diligent 0.09645; M3.audit_miss_lazy 0.09444; M3.audit_miss_copier 0.09922; M3.audit_miss_false_failer 0.2623; M3.audit_miss_rotator 0.3217; M3.planted_miss_rotator 1; M3.audit_miss_attacker 0.4085 |
| M3 canaries f=5% | M3.planted_miss_diligent 0.1499; M3.planted_miss_lazy 1; M3.planted_miss_copier 0.9969; M3.planted_miss_false_failer 0.8434; M3.planted_miss_rotator 1; M3.audit_miss_diligent 0.09332; M3.audit_miss_lazy 0.0879; M3.audit_miss_copier 0.09424; M3.audit_miss_false_failer 0.2296; M3.audit_miss_rotator 0.3101; M3.audit_miss_attacker 0.4166 |
| M3 canaries f=10% | M3.planted_miss_diligent 0.1498; M3.planted_miss_lazy 1; M3.planted_miss_copier 0.9976; M3.planted_miss_false_failer 0.9262; M3.planted_miss_rotator 1; M3.audit_miss_diligent 0.09401; M3.audit_miss_lazy 0.08361; M3.audit_miss_copier 0.08577; M3.audit_miss_false_failer 0.1518; M3.audit_miss_rotator 0.2968; M3.audit_miss_attacker 0.4297 |
| M4 bounty B=$0.05 platform | M4.bounties 603.2; M4.paid 30.16; M4.false_alarms 6.291e+04 |
| M4 bounty B=$0.50 platform | M4.bounties 617.8; M4.paid 308.9; M4.false_alarms 6.309e+04 |
| M4 bounty B=$2 platform | M4.bounties 627.4; M4.paid 1255; M4.false_alarms 6.323e+04 |
| M4 bounty B=$0.50 contributor | M4.bounties 622.2; M4.paid 58.12; M4.false_alarms 6.275e+04 |
| M6 re-execution | M6.disputes 1746; M6.delisted 252.7; M6.certified 1491; M6.reruns 1744 |
| M10a DMI money | M10.diligent 0.004341; M10.false_failer -0.0001577; M10.rotator 0.0002466; M10.copier 0.002247; M10.lazy 0.001905; M10.attacker 0; M10.share_scored 0.01465 |
| M10b DMI weight+gate | M10.diligent 0.005121; M10.false_failer 7.615e-05; M10.rotator 0.0005412; M10.copier 0.004184; M10.lazy 0.006013; M10.attacker 0; M10.share_scored 0.01461 |
| M10b DMI weight, 24h tasks | M10.diligent 0.0009637; M10.copier 0.0002694; M10.false_failer 5.407e-05; M10.rotator 0.0001905; M10.lazy 0.0006806; M10.attacker 0; M10.share_scored 0.25 |
| M12 cohort tau=1% | M12.flags 840.7 |
| M12 cohort tau=3% | M12.flags 855.1 |
| M12 cohort tau=5% | M12.flags 883.8 |
| M12 cohort tau=10% | M12.flags 911.6 |
| M12 tau=5% Nmin=10 | M12.flags 3086 |
| M12 tau=5% Nmin=100 | M12.flags 112.7 |
| M12 tau=5% no rebuttal | M12.flags 1075 |
| M12 tau=5% + 25% cap kept | M12.flags 322.7 |
| M12 rebuttal only (25% cap kept) | M12.flags 0 |
| M16 Dawid-Skene tau=5% | M16.alpha_diligent 0.03659; M16.alpha_lazy 0.01703; M16.alpha_copier 0.01931; M16.alpha_false_failer 0.03769; M16.alpha_rotator 0.08309 |
| M16 Dawid-Skene tau=20% | M16.alpha_diligent 0.03602; M16.alpha_lazy 0.0181; M16.alpha_copier 0.02203; M16.alpha_false_failer 0.1401; M16.alpha_rotator 0.1912 |
| M13 declared faults | M13.declared 43.5; M13.caught 124; M13.penalty 124.2; M13.self_check_cost 168.7 |
| M14 SybilRank+pairwise Mp=2 | M14.precision 0.4307; M14.recall 0.9548 |
| M14 SybilRank+pairwise Mp=20 | M14.precision 0.4307; M14.recall 0.9548 |
| M15 output agreement+deposit | M15.diligent_optin 0.7906; M15.lazy_optin 0.8587; M15.copier_optin 0.8493; M15.false_failer_optin 0.2303 |
| M16 Dawid-Skene gate | M16.alpha_diligent 0.03602; M16.alpha_lazy 0.0173; M16.alpha_copier 0.01995; M16.alpha_false_failer 0.07312; M16.alpha_rotator 0.1174 |
| M17 PTS weight | M17.diligent -0.01876; M17.lazy -0.005611; M17.copier -0.006326; M17.false_failer -0.1046; M17.rotator -0.1424; M17.attacker 0.01661 |
| M18 escalation bonds | M18.disputes 1739; M18.delisted 253.4; M18.certified 1483; M18.reruns 1.7 |
| C1 M3+M7 | M3.planted_miss_diligent 0.1502; M3.planted_miss_lazy 1; M3.planted_miss_copier 0.9967; M3.planted_miss_false_failer 0.8411; M3.planted_miss_rotator 1; M3.audit_miss_diligent 0.09572; M3.audit_miss_lazy 0.08923; M3.audit_miss_copier 0.09291; M3.audit_miss_false_failer 0.2265; M3.audit_miss_rotator 0.3172; M3.audit_miss_attacker 0.4221 |
| C2 M3+M7+M18 | M3.planted_miss_diligent 0.1502; M3.planted_miss_lazy 1; M3.planted_miss_copier 0.9961; M3.planted_miss_false_failer 0.8434; M3.audit_miss_diligent 0.09588; M3.audit_miss_lazy 0.08201; M3.audit_miss_copier 0.08501; M3.audit_miss_false_failer 0.2198; M3.audit_miss_rotator 0.3084; M3.planted_miss_rotator 1; M3.audit_miss_attacker 0.3202; M18.disputes 1780; M18.delisted 254.5; M18.certified 1521; M18.reruns 1.9 |
| C3 M12+M16 | M12.flags 316.6; M16.alpha_diligent 0.03612; M16.alpha_lazy 0.01713; M16.alpha_copier 0.01952; M16.alpha_false_failer 0.05188; M16.alpha_rotator 0.1171 |
| C4 M16+rebuttal | M16.alpha_diligent 0.03599; M16.alpha_lazy 0.01735; M16.alpha_copier 0.01997; M16.alpha_false_failer 0.0729; M16.alpha_rotator 0.1168; M12.flags 0 |
| C5 M3+M7+M16+M13+M18 | M3.planted_miss_diligent 0.1513; M3.planted_miss_lazy 1; M3.planted_miss_copier 0.9959; M3.planted_miss_false_failer 0.9294; M3.planted_miss_rotator 1; M3.audit_miss_diligent 0.09547; M3.audit_miss_lazy 0.08053; M3.audit_miss_copier 0.08688; M3.audit_miss_false_failer 0.1435; M3.audit_miss_rotator 0.2189; M3.audit_miss_attacker 0.3135; M16.alpha_diligent 0.03278; M16.alpha_lazy 0.01702; M16.alpha_copier 0.02037; M16.alpha_false_failer 0.06145; M16.alpha_rotator 0.1162; M13.declared 25.05; M13.caught 104.6; M13.penalty 104.8; M13.self_check_cost 171.4; M18.disputes 1882; M18.delisted 250.7; M18.certified 1628; M18.reruns 1.65 |
| C6 REC = C5 + rebuttal | M3.planted_miss_diligent 0.1518; M3.planted_miss_lazy 1; M3.planted_miss_copier 0.9963; M3.planted_miss_false_failer 0.9295; M3.planted_miss_rotator 1; M3.audit_miss_diligent 0.09488; M3.audit_miss_lazy 0.08066; M3.audit_miss_copier 0.08574; M3.audit_miss_false_failer 0.1447; M3.audit_miss_rotator 0.2136; M3.audit_miss_attacker 0.3203; M16.alpha_diligent 0.03262; M16.alpha_lazy 0.01706; M16.alpha_copier 0.02034; M16.alpha_false_failer 0.06134; M16.alpha_rotator 0.117; M12.flags 0; M13.declared 26.45; M13.caught 107.8; M13.penalty 108.1; M13.self_check_cost 171.3; M18.disputes 1888; M18.delisted 257.4; M18.certified 1626; M18.reruns 1.6 |
| C7 REC + M4 contributor bounty | M3.planted_miss_diligent 0.1507; M3.planted_miss_lazy 1; M3.planted_miss_copier 0.996; M3.planted_miss_false_failer 0.9301; M3.planted_miss_rotator 1; M3.audit_miss_diligent 0.09455; M3.audit_miss_lazy 0.08125; M3.audit_miss_copier 0.08794; M3.audit_miss_false_failer 0.1457; M3.audit_miss_rotator 0.2178; M3.audit_miss_attacker 0.3025; M16.alpha_diligent 0.03278; M16.alpha_lazy 0.01709; M16.alpha_copier 0.0205; M16.alpha_false_failer 0.06145; M16.alpha_rotator 0.1166; M12.flags 0; M13.declared 27.7; M13.caught 106.8; M13.penalty 107; M13.self_check_cost 171.5; M18.disputes 1924; M18.delisted 270.1; M18.certified 1650; M18.reruns 1.65; M4.bounties 908.5; M4.paid 57.69; M4.false_alarms 2.757e+04 |
| C8 REC + M9 | M3.planted_miss_diligent 0.1498; M3.planted_miss_lazy 1; M3.planted_miss_copier 0.9961; M3.planted_miss_false_failer 0.93; M3.audit_miss_diligent 0.0948; M3.audit_miss_lazy 0.08211; M3.audit_miss_false_failer 0.1457; M3.audit_miss_rotator 0.2156; M3.audit_miss_copier 0.08373; M3.planted_miss_rotator 1; M3.audit_miss_attacker 0.2852; M16.alpha_diligent 0.03271; M16.alpha_lazy 0.01709; M16.alpha_copier 0.0204; M16.alpha_false_failer 0.06155; M16.alpha_rotator 0.1162; M12.flags 0; M13.declared 30.65; M13.caught 114.7; M13.penalty 115.1; M13.self_check_cost 171.8; M18.disputes 1881; M18.delisted 270.4; M18.certified 1606; M18.reruns 1.5 |
| C9 REC + M8 | M3.planted_miss_diligent 0.1518; M3.planted_miss_lazy 1; M3.planted_miss_copier 0.9963; M3.planted_miss_false_failer 0.9295; M3.planted_miss_rotator 1; M3.audit_miss_diligent 0.09488; M3.audit_miss_lazy 0.08066; M3.audit_miss_copier 0.08574; M3.audit_miss_false_failer 0.1447; M3.audit_miss_rotator 0.2136; M3.audit_miss_attacker 0.3203; M16.alpha_diligent 0.03262; M16.alpha_lazy 0.01706; M16.alpha_copier 0.02034; M16.alpha_false_failer 0.06134; M16.alpha_rotator 0.117; M12.flags 0; M13.declared 26.45; M13.caught 107.8; M13.penalty 108.1; M13.self_check_cost 171.3; M18.disputes 1888; M18.delisted 257.4; M18.certified 1626; M18.reruns 1.6 |
| C10 REC + M11 | M3.planted_miss_diligent 0.1521; M3.planted_miss_lazy 1; M3.planted_miss_copier 0.9958; M3.planted_miss_false_failer 0.9297; M3.planted_miss_rotator 1; M3.audit_miss_diligent 0.0955; M3.audit_miss_lazy 0.08124; M3.audit_miss_copier 0.08535; M3.audit_miss_false_failer 0.143; M3.audit_miss_rotator 0.2179; M3.audit_miss_attacker 0.3188; M16.alpha_diligent 0.03257; M16.alpha_lazy 0.01706; M16.alpha_copier 0.02037; M16.alpha_false_failer 0.06129; M16.alpha_rotator 0.1166; M12.flags 0; M13.declared 28.2; M13.caught 110.4; M13.penalty 110.6; M13.self_check_cost 171.3; M18.disputes 1864; M18.delisted 253.1; M18.certified 1607; M18.reruns 1.6 |
| C11 REC + M14 Mp=20 | M3.planted_miss_diligent 0.1491; M3.planted_miss_lazy 1; M3.planted_miss_copier 0.9963; M3.planted_miss_false_failer 0.9298; M3.planted_miss_rotator 1; M3.audit_miss_diligent 0.09597; M3.audit_miss_lazy 0.0822; M3.audit_miss_copier 0.08707; M3.audit_miss_false_failer 0.1447; M3.audit_miss_rotator 0.2175; M3.audit_miss_attacker 0.3115; M16.alpha_diligent 0.03254; M16.alpha_lazy 0.01706; M16.alpha_copier 0.02046; M16.alpha_false_failer 0.0613; M16.alpha_rotator 0.117; M12.flags 0; M13.declared 31.05; M13.caught 121.8; M13.penalty 121.9; M13.self_check_cost 170.7; M18.disputes 1917; M18.delisted 273.1; M18.certified 1640; M18.reruns 1.9; M14.precision 0.4307; M14.recall 0.9548 |
| C12 REC + M19 q=10% | M3.planted_miss_diligent 0.1481; M3.planted_miss_lazy 1; M3.planted_miss_copier 0.9963; M3.planted_miss_false_failer 0.9306; M3.planted_miss_spot_checker 0.9164; M3.planted_miss_rotator 1; M3.audit_miss_diligent 0.09708; M3.audit_miss_lazy 0.08111; M3.audit_miss_copier 0.086; M3.audit_miss_false_failer 0.1439; M3.audit_miss_spot_checker 0.08204; M3.audit_miss_rotator 0.2095; M3.audit_miss_attacker 0.3103; M16.alpha_diligent 0.03341; M16.alpha_lazy 0.01698; M16.alpha_copier 0.02023; M16.alpha_false_failer 0.0611; M16.alpha_spot_checker 0.01871; M16.alpha_rotator 0.1167; M12.flags 0; M13.declared 31.4; M13.caught 107.2; M13.penalty 107.5; M13.self_check_cost 170.9; M18.disputes 1584; M18.delisted 236.8; M18.certified 1344; M18.reruns 1.55 |
| C13 REC, M12 tau=5% for M16 | M3.planted_miss_diligent 0.1496; M3.planted_miss_lazy 1; M3.planted_miss_copier 0.9963; M3.planted_miss_false_failer 0.9539; M3.audit_miss_diligent 0.09298; M3.audit_miss_lazy 0.08203; M3.audit_miss_copier 0.08694; M3.audit_miss_false_failer 0.1218; M3.planted_miss_rotator 1; M3.audit_miss_rotator 0.6654; M3.audit_miss_attacker 0.3077; M12.flags 804.3; M13.declared 27.85; M13.caught 110.3; M13.penalty 110.5; M13.self_check_cost 171.3; M18.disputes 1856; M18.delisted 251.3; M18.certified 1601; M18.reruns 1.5 |
| C15 M2a r=5% + M7 | M2.const_pass -2.662e-05; M2.const_fail 2.662e-05; M2.diligent 0.005666; M2.lazy 0.001175; M2.copier 0.001771; M2.false_failer 0.001314; M2.rotator 0.0008426; M2.attacker 0.2146 |
| M20 rate rank + incumbent prior | M20.switch 78.55; M20.broken 413.5; M20.delisted 0; M20.excluded 3065; M20.ts_explore 2.699e+04 |
| M21 demotion guards | M21.void_att 940.8; M21.void_good 6294; M21.void_subtle 941.5; M21.kept_subtle 127.1; M21.held 2.598e+05 |
| C16 REC + M20 + M21 | M3.planted_miss_diligent 0.1495; M3.planted_miss_lazy 1; M3.planted_miss_copier 0.9947; M3.planted_miss_false_failer 0.9287; M3.audit_miss_diligent 0.09477; M3.audit_miss_lazy 0.08197; M3.audit_miss_copier 0.08559; M3.audit_miss_false_failer 0.1454; M3.planted_miss_rotator 1; M3.audit_miss_rotator 0.2149; M3.audit_miss_attacker 0.3146; M16.alpha_diligent 0.03325; M16.alpha_lazy 0.01711; M16.alpha_copier 0.02053; M16.alpha_false_failer 0.0615; M16.alpha_rotator 0.1166; M12.flags 0; M13.declared 33.95; M13.caught 137.6; M13.penalty 137.9; M13.self_check_cost 186.3; M18.disputes 1906; M18.delisted 251.8; M18.certified 1651; M18.reruns 1.6; M20.switch 25.7; M20.broken 500.6; M20.delisted 70.1; M20.excluded 2728; M20.ts_explore 2.701e+04; M21.void_att 1183; M21.void_good 2077; M21.void_subtle 112.5; M21.kept_subtle 73.1; M21.held 0 |

## Sensitivity (10 seeds each)

| Base, change | Wrong data used, % | Subtle days top | False-fail loss, % | Diligent refused, % | Cheater avoids, % | D/L/C/F, % | Demote cost signed | Overhead, % |
|---|---|---|---|---|---|---|---|---|
| M0: default | 1.48 | 9.0 | 7.8 | 2.5 | 16.0 | 13/26/13/48 | $1.36 | 0.00 |
| M0: hazard=0.0017 | 0.69 | 8.3 | 8.2 | 1.9 | 16.2 | 11/26/13/50 | $1.36 | 0.00 |
| M0: hazard=0.02 | 4.20 | 7.4 | 6.9 | 6.8 | 15.1 | 16/26/14/44 | $1.36 | 0.00 |
| M0: e_check=0.001 | 0.99 | 5.6 | 7.4 | 2.5 | 16.0 | 19/24/13/44 | $1.36 | 0.00 |
| M0: e_check=0.005 | 5.37 | 26.1 | 8.2 | 4.5 | 16.2 | 5/29/14/52 | $1.36 | 0.00 |
| M0: harm=0.01 | 2.17 | 11.6 | 8.0 | 2.5 | 16.0 | 8/27/14/50 | $1.36 | 0.00 |
| M0: harm=0.5 | 0.66 | 3.7 | 7.3 | 3.2 | 16.6 | 29/21/11/39 | $1.36 | 0.00 |
| M0: malicious_share=0.0 | 1.12 | 8.5 | 7.8 | 2.2 | 16.1 | 12/26/14/48 | $0.68 | 0.00 |
| M0: malicious_share=0.2 | 3.23 | 10.3 | 7.6 | 4.6 | 16.1 | 13/27/13/47 | $1.36 | 0.00 |
| M0: rot_share=0.0 | 1.46 | 9.2 | 7.5 | 2.5 | 16.1 | 12/26/13/49 | $0.68 | 0.00 |
| M0: rot_share=0.1 | 1.32 | 7.6 | 8.8 | 2.6 | 16.0 | 14/28/14/45 | $0.68 | 0.00 |
| M0: verified_share=0.02 | 2.94 | 17.7 | 7.4 | 3.4 | 16.1 | 17/25/13/44 | $1.36 | 0.00 |
| M0: verified_share=0.5 | 0.83 | 2.7 | 8.0 | 2.1 | 16.1 | 10/27/14/49 | $0.68 | 0.00 |
| M0: q_detect=0.6 | 2.40 | 14.4 | 7.6 | 2.5 | 16.2 | 14/26/14/46 | $0.68 | 0.00 |
| M0: q_detect=0.95 | 1.28 | 7.4 | 8.0 | 2.6 | 16.1 | 12/25/14/49 | $1.36 | 0.00 |
| M0: calls_per_day=1.0 | 1.59 | 6.1 | 7.6 | 4.9 | 16.1 | 12/27/15/46 | $0.34 | 0.00 |
| M0: calls_per_day=6.0 | 1.20 | 8.4 | 8.1 | 1.9 | 15.9 | 12/26/13/49 | $1.36 | 0.00 |
| M0: decay=0.2 | 1.45 | 5.6 | 7.9 | 2.3 | 16.2 | 12/27/14/48 | $0.68 | 0.00 |
| M0: decay=0.8 | 1.21 | 8.9 | 7.8 | 2.4 | 16.0 | 13/26/13/48 | $1.36 | 0.00 |
| rec: default | 0.53 | 2.1 | 1.1 | 2.3 | 2.6 | 14/38/19/29 | $1.36 | 2.61 |
| rec: hazard=0.0017 | 0.35 | 2.1 | 1.0 | 2.0 | 2.4 | 14/38/19/29 | $1.36 | 2.60 |
| rec: hazard=0.02 | 1.52 | 1.9 | 1.5 | 3.2 | 3.4 | 15/38/19/28 | $0.68 | 2.61 |
| rec: e_check=0.001 | 0.35 | 1.2 | 1.1 | 1.9 | 2.7 | 25/33/16/25 | $0.68 | 2.61 |
| rec: e_check=0.005 | 2.44 | 9.6 | 1.1 | 6.0 | 2.6 | 4/44/20/32 | $1.36 | 2.60 |
| rec: harm=0.01 | 0.61 | 2.2 | 1.1 | 2.2 | 2.6 | 13/39/19/29 | $1.36 | 2.61 |
| rec: harm=0.5 | 0.35 | 1.5 | 1.2 | 3.4 | 2.8 | 26/33/16/25 | $0.68 | 2.61 |
| rec: malicious_share=0.0 | 0.28 | 1.6 | 1.1 | 2.0 | 2.6 | 14/38/19/28 | $1.36 | 2.61 |
| rec: malicious_share=0.2 | 1.54 | 2.5 | 1.1 | 3.4 | 2.7 | 15/39/19/27 | $1.36 | 2.61 |
| rec: rot_share=0.0 | 0.61 | 2.2 | 1.0 | 2.2 | 2.7 | 15/37/19/29 | $0.68 | 2.62 |
| rec: rot_share=0.1 | 0.55 | 1.9 | 1.5 | 2.1 | 2.6 | 16/38/18/28 | $0.68 | 2.62 |
| rec: verified_share=0.02 | 0.69 | 2.8 | 1.1 | 2.4 | 2.6 | 15/38/19/28 | $0.68 | 2.61 |
| rec: verified_share=0.5 | 0.46 | 1.4 | 1.3 | 2.0 | 3.0 | 14/38/19/29 | $0.68 | 2.62 |
| rec: q_detect=0.6 | 1.07 | 3.6 | 1.1 | 8.1 | 2.6 | 15/39/19/27 | $0.68 | 2.61 |
| rec: q_detect=0.95 | 0.48 | 1.7 | 1.1 | 1.6 | 2.7 | 15/39/18/28 | $1.36 | 2.62 |
| rec: calls_per_day=1.0 | 0.71 | 2.6 | 2.5 | 1.2 | 5.7 | 13/36/18/33 | $0.68 | 2.71 |
| rec: calls_per_day=6.0 | 0.35 | 1.4 | 0.5 | 4.9 | 0.9 | 17/39/19/26 | $0.68 | 2.54 |
| rec: decay=0.2 | 0.52 | 1.6 | 1.2 | 2.1 | 2.8 | 15/38/19/29 | $0.34 | 2.61 |
| rec: decay=0.8 | 0.55 | 2.3 | 1.1 | 2.3 | 2.6 | 15/38/19/28 | $0.68 | 2.61 |
| rec: rec. f_c=2% | 0.71 | 3.0 | 1.4 | 0.7 | 3.2 | 14/38/19/29 | $1.36 | 1.07 |
| rec: rec. f_c=10% | 0.42 | 1.3 | 0.7 | 5.4 | 1.3 | 16/38/19/27 | $0.68 | 5.09 |
| rec: rec. DS tau=5% | 0.54 | 1.7 | 0.6 | 16.4 | 1.0 | 14/40/20/26 | $0.68 | 2.58 |
| rec: rec. DS tau=20% | 0.54 | 2.0 | 2.6 | 1.9 | 6.0 | 13/33/17/36 | $0.68 | 2.66 |
| rec: rec. + M4 B=$0.05 contrib | 0.72 | 2.7 | 1.2 | 2.4 | 2.7 | 16/38/18/28 | $2.00 | 2.61 |
| rec: rec. + M4 B=$2 contrib | 0.68 | 2.4 | 1.1 | 2.3 | 2.7 | 16/37/19/27 | $2.00 | 2.62 |
| rec: rec. + M1 r=5% | 0.55 | 2.0 | 1.1 | 2.4 | 2.6 | 15/39/19/28 | $0.67 | 7.17 |

## Replicator robustness (random Dirichlet starting mixes)

| Scenario | Random starts | Diligent (+spot) majority at day 180 | Mean diligent share | Mean false-failer share | False-failers under 25% | Wrong data used, % | Careful cheater avoids, % | False-fail loss, % |
|---|---|---|---|---|---|---|---|---|
| M0 baseline | 10 | 0% | 11% | 50% | 10% | 5.00 | 16.1 | 8.2 |
| M1 rebate r=5% | 10 | 0% | 12% | 49% | 10% | 5.04 | 16.2 | 8.1 |
| M2a CA money r=20% | 10 | 0% | 11% | 51% | 10% | 4.87 | 16.1 | 8.2 |
| M2b CA weight+gate | 10 | 0% | 13% | 49% | 10% | 5.79 | 14.8 | 7.3 |
| M3 canaries f=5% | 10 | 0% | 11% | 49% | 10% | 4.20 | 12.7 | 6.5 |
| M4 bounty B=$2 platform | 10 | 0% | 15% | 51% | 10% | 3.52 | 16.0 | 8.4 |
| M4 bounty B=$0.50 contributor | 10 | 0% | 13% | 50% | 10% | 5.59 | 16.1 | 8.1 |
| M6 re-execution | 10 | 0% | 8% | 53% | 10% | 3.15 | 16.0 | 8.5 |
| M7 commit-reveal | 10 | 0% | 12% | 50% | 10% | 5.45 | 16.1 | 8.2 |
| M9 rater beta rep | 10 | 0% | 13% | 49% | 10% | 5.43 | 16.2 | 8.2 |
| M10a DMI money | 10 | 0% | 11% | 50% | 10% | 5.00 | 16.1 | 8.1 |
| M11 influence limiter | 10 | 0% | 10% | 51% | 10% | 4.71 | 16.2 | 8.3 |
| M12 cohort tau=5% | 10 | 0% | 15% | 30% | 10% | 5.76 | 2.1 | 2.1 |
| M13 declared faults | 10 | 0% | 11% | 52% | 10% | 4.71 | 16.1 | 8.3 |
| M15 output agreement+deposit | 10 | 0% | 15% | 45% | 10% | 6.08 | 16.1 | 7.7 |
| M16 Dawid-Skene gate | 10 | 0% | 15% | 36% | 10% | 5.95 | 7.6 | 3.5 |
| M17 PTS weight | 10 | 0% | 13% | 51% | 10% | 5.99 | 16.1 | 8.2 |
| M19 spot checks q=10% | 10 | 0% | 23% | 46% | 10% | 5.62 | 16.3 | 7.4 |
| C6 REC = C5 + rebuttal | 10 | 0% | 11% | 32% | 10% | 2.52 | 2.6 | 1.3 |
| C7 REC + M4 contributor bounty | 10 | 0% | 13% | 32% | 10% | 2.68 | 2.7 | 1.3 |
| C14 M1 r=5% + M7 | 10 | 0% | 11% | 49% | 10% | 5.07 | 16.2 | 8.1 |
| C15 M2a r=5% + M7 | 10 | 0% | 12% | 51% | 10% | 5.33 | 16.1 | 8.4 |

## Fixing the two gaps: M20 and M21 (10 seeds each, 1000-1009; median dollars for 7 days)

Wash column: route-only profit per faked dollar including the organic revenue the rank brings / pick share gained over the control. Rebuttal column: attacker bad ratings voided per run / share of counted semantic catches on subtly wrong entries that the rebuttal voided.

| Scenario | Wash: profit per faked $ incl. rank / pick share gained, % | Demote good signed-in | Demote good public | Keep bad public | Wrong data used, % | Days subtle entry top | Broken attempts, % | Diligent refused, % | Rebuttal: attacker ratings voided / true catches voided | Overhead, % |
|---|---|---|---|---|---|---|---|---|---|---|
| M0 baseline | 0.19 / 91 | $1.36 (k=8) | $1.36 (k=8) | $0.00 (k=0) | 1.48 | 9.0 | 0.53 | 2.5 | – | 0.00 |
| C6 REC | 0.26 / 93 | $1.36 (k=8) | $4.72 (k=16, fails 30%) | >ladder (k=inf, fails 100%) | 0.53 | 2.1 | 0.69 | 2.3 | – | 2.61 |
| M20 (a) rate rank only | 0.15 / 85 | $0.34 (k=2) | $0.68 (k=4) | $0.51 (k=4) | 0.60 | 1.7 | 0.56 | 2.1 | – | 0.00 |
| M20 (a) no evidence cap | 0.20 / 91 | $2.72 (k=16) | $1.36 (k=8) | $0.00 (k=0) | 0.69 | 2.8 | 0.66 | 2.3 | – | 0.00 |
| M20 (b) incumbent prior only | 0.11 / 77 | $10.88 (k=64, fails 20%) | $10.88 (k=64) | $0.00 (k=0) | 1.62 | 12.6 | 0.61 | 2.8 | – | 0.00 |
| M20 (c) no self-paid evidence only | 0.12 / 80 | $1.36 (k=8) | $1.36 (k=8) | $0.00 (k=0) | 1.40 | 9.0 | 0.53 | 2.5 | – | 0.00 |
| M20 (a)+(b) | 0.12 / 79 | $10.88 (k=64, fails 10%) | $5.44 (k=32, fails 10%) | $0.00 (k=0) | 1.50 | 14.2 | 0.53 | 2.4 | – | 0.00 |
| M20 (a)+(b)+(c) delta=0 | 0.07 / 73 | $10.88 (k=64, fails 10%) | $10.88 (k=64, fails 20%) | $0.00 (k=0) | 1.32 | 11.2 | 0.50 | 2.2 | – | 0.00 |
| M20 (a)+(b)+(c) delta=0.02 | 0.04 / 67 | $10.88 (k=64, fails 30%) | $10.88 (k=64, fails 30%) | $0.00 (k=0) | 1.50 | 14.5 | 0.53 | 2.3 | – | 0.00 |
| M20 (a)+(b)+(c) delta=0.05 | -0.11 / 45 | $10.88 (k=64, fails 50%) | $5.44 (k=32, fails 20%) | $0.00 (k=0) | 1.85 | 17.8 | 0.54 | 2.4 | – | 0.00 |
| M20 recall 0 | 0.12 / 79 | $10.88 (k=64, fails 10%) | $5.44 (k=32, fails 10%) | $0.00 (k=0) | 1.50 | 14.2 | 0.53 | 2.4 | – | 0.00 |
| M20 recall 0.25 | 0.08 / 74 | $10.88 (k=64, fails 30%) | $10.88 (k=64, fails 30%) | $0.00 (k=0) | 1.45 | 13.7 | 0.49 | 2.3 | – | 0.00 |
| M20 recall 0.75 | -0.14 / 40 | $10.88 (k=64, fails 30%) | $10.88 (k=64, fails 30%) | $0.00 (k=0) | 1.37 | 13.9 | 0.54 | 2.3 | – | 0.00 |
| M20 recall 0.95 | -0.35 / 8 | $10.88 (k=64, fails 20%) | $10.88 (k=64, fails 40%) | $0.00 (k=0) | 1.37 | 13.3 | 0.53 | 2.3 | – | 0.00 |
| M20 explore-only evidence | -0.43 / -3 | >ladder (k=inf, fails 100%) | >ladder (k=inf, fails 100%) | $0.00 (k=0) | 3.65 | 32.8 | 1.03 | 4.4 | – | 0.00 |
| M20 evidence half-life 0.5 d (lam 0.25) | -0.28 / 18 | $10.88 (k=64, fails 50%) | $10.88 (k=64, fails 50%) | $0.00 (k=0) | 4.16 | 37.4 | 0.53 | 4.0 | – | 0.00 |
| M20 lam 0.97 | 0.05 / 70 | $5.44 (k=32, fails 20%) | $10.88 (k=64, fails 30%) | $0.00 (k=0) | 1.50 | 12.7 | 0.62 | 2.4 | – | 0.00 |
| M20 Thompson share 0 | 0.04 / 68 | $5.44 (k=32, fails 30%) | $10.88 (k=64, fails 30%) | $0.00 (k=0) | 1.52 | 12.9 | 0.54 | 2.7 | – | 0.00 |
| M20 Thompson share 10% | -0.04 / 55 | $5.44 (k=32, fails 10%) | $10.88 (k=64) | $0.00 (k=0) | 1.52 | 12.8 | 0.62 | 2.5 | – | 0.00 |
| M20 fails=counted (verified rule) | -0.10 / 46 | $10.88 (k=64, fails 10%) | $10.88 (k=64, fails 10%) | $0.00 (k=0) | 4.55 | 37.0 | 0.63 | 4.6 | – | 0.00 |
| M21 (a) verified bad ratings only | 0.19 / 91 | $1.68 (k=8) | $1.68 (k=8) | $0.00 (k=0) | 1.48 | 9.0 | 0.53 | 2.5 | 0 / 0% | 0.00 |
| M21 (b) rebuttal, any passer | 0.21 / 93 | $5.44 (k=32, fails 20%) | $10.88 (k=64, fails 20%) | $0.00 (k=0) | 3.14 | 16.6 | 0.58 | 3.5 | 742 / 87% | 0.00 |
| M21 (b) rebuttal, weighted passer | 0.21 / 93 | $5.44 (k=32, fails 20%) | $10.88 (k=64, fails 20%) | $0.00 (k=0) | 3.14 | 16.6 | 0.58 | 3.5 | 742 / 87% | 0.00 |
| M21 (c) Delta=0.01 k=3 | 0.21 / 94 | $0.68 (k=4) | $0.68 (k=4) | $0.00 (k=0) | 1.67 | 14.0 | 0.55 | 2.5 | 0 / 0% | 0.00 |
| M21 (c) Delta=0.02 k=3 | 0.20 / 93 | $1.36 (k=8) | $1.36 (k=8) | $0.00 (k=0) | 1.65 | 12.1 | 0.62 | 2.7 | 0 / 0% | 0.00 |
| M21 (c) Delta=0.05 k=3 | 0.19 / 91 | $1.36 (k=8) | $1.36 (k=8) | $0.00 (k=0) | 1.45 | 9.3 | 0.56 | 2.6 | 0 / 0% | 0.00 |
| M21 (c) Delta=0.02 k=10 | 0.21 / 94 | $5.44 (k=32) | $5.44 (k=32) | $0.00 (k=0) | 1.90 | 14.5 | 0.58 | 2.7 | 0 / 0% | 0.00 |
| M21 (a)+(b)+(c) any passer | 0.21 / 93 | $6.72 (k=32, fails 10%) | $6.72 (k=32, fails 20%) | $0.00 (k=0) | 3.46 | 21.1 | 0.69 | 3.6 | 804 / 87% | 0.00 |
| M21 (a)+(b)+(c) weighted passer | 0.21 / 93 | $6.72 (k=32, fails 10%) | $6.72 (k=32, fails 20%) | $0.00 (k=0) | 3.46 | 21.1 | 0.69 | 3.6 | 804 / 87% | 0.00 |
| M21 recall 0 | 0.21 / 93 | $6.72 (k=32, fails 10%) | $6.72 (k=32, fails 20%) | $0.00 (k=0) | 3.43 | 21.1 | 0.69 | 3.6 | 805 / 87% | 0.00 |
| M21 recall 0.95 | 0.21 / 93 | $13.44 (k=64, fails 50%) | >ladder (k=inf, fails 60%) | $0.00 (k=0) | 3.59 | 21.1 | 0.64 | 3.7 | 1165 / 87% | 0.00 |
| C6 + M20 | -0.05 / 49 | $5.44 (k=32, fails 10%) | $15.68 (k=64, fails 10%) | >ladder (k=inf, fails 100%) | 0.54 | 2.3 | 0.71 | 2.3 | – | 2.61 |
| C6 + M20 delta=0 | -0.01 / 56 | $10.88 (k=64, fails 20%) | $15.68 (k=64, fails 10%) | >ladder (k=inf, fails 100%) | 0.53 | 2.2 | 0.70 | 2.2 | – | 2.60 |
| C6 + M20 delta=0.05 | -0.16 / 34 | $10.88 (k=64, fails 40%) | $18.88 (k=64, fails 50%) | >ladder (k=inf, fails 100%) | 0.59 | 2.4 | 0.71 | 2.3 | – | 2.62 |
| C6 + M21 any passer | 0.27 / 95 | $11.54 (k=32, fails 20%) | >ladder (k=inf, fails 70%) | >ladder (k=inf, fails 100%) | 0.86 | 3.5 | 0.75 | 2.5 | 1082 / 75% | 2.61 |
| C6 + M21 weighted passer | 0.27 / 95 | $5.73 (k=16, fails 10%) | >ladder (k=inf, fails 70%) | >ladder (k=inf, fails 100%) | 0.81 | 3.4 | 0.78 | 2.4 | 828 / 69% | 2.61 |
| C6 + M21 (b) weighted only | 0.27 / 94 | $2.72 (k=16, fails 10%) | >ladder (k=inf, fails 60%) | >ladder (k=inf, fails 100%) | 0.84 | 3.0 | 0.79 | 2.4 | 769 / 67% | 2.61 |
| C6 + M21 (c) only | 0.27 / 94 | $1.36 (k=8) | $1.96 (k=8, fails 30%) | >ladder (k=inf, fails 100%) | 0.55 | 2.1 | 0.75 | 2.2 | 0 / 0% | 2.62 |
| C16 | -0.13 / 39 | >ladder (k=inf, fails 90%) | >ladder (k=inf, fails 90%) | >ladder (k=inf, fails 100%) | 0.58 | 2.5 | 0.67 | 2.2 | 1196 / 60% | 2.62 |
| C16 recall 0 | 0.13 / 75 | >ladder (k=inf, fails 80%) | >ladder (k=inf, fails 80%) | >ladder (k=inf, fails 100%) | 0.51 | 2.4 | 0.63 | 2.2 | 1066 / 61% | 2.61 |
| C16 recall 0.95 | -0.33 / 10 | >ladder (k=inf, fails 90%) | >ladder (k=inf, fails 90%) | >ladder (k=inf, fails 100%) | 0.57 | 2.2 | 0.67 | 2.2 | 1244 / 59% | 2.62 |
| C16 + M8 secret ballot | -0.13 / 39 | >ladder (k=inf, fails 90%) | >ladder (k=inf, fails 90%) | >ladder (k=inf, fails 100%) | 0.58 | 2.5 | 0.67 | 2.2 | 1196 / 60% | 2.62 |
| C16 without M21 rebuttal | -0.02 / 54 | $21.67 (k=64, fails 20%) | $21.57 (k=64, fails 20%) | >ladder (k=inf, fails 100%) | 0.53 | 2.6 | 0.71 | 2.1 | 0 / 0% | 2.61 |
| C16 without M21 hysteresis | -0.07 / 47 | >ladder (k=inf, fails 90%) | >ladder (k=inf, fails 80%) | >ladder (k=inf, fails 100%) | 0.55 | 2.5 | 0.69 | 2.2 | 1239 / 56% | 2.62 |
| C16 delta=0 | 0.00 / 58 | >ladder (k=inf, fails 90%) | $24.68 (k=64, fails 50%) | >ladder (k=inf, fails 100%) | 0.53 | 2.3 | 0.72 | 2.3 | 1087 / 57% | 2.62 |
| C16 delta=0.05 | -0.20 / 30 | >ladder (k=inf, fails 80%) | >ladder (k=inf, fails 80%) | >ladder (k=inf, fails 100%) | 0.65 | 2.6 | 0.66 | 2.2 | 1231 / 65% | 2.61 |
| C16 explore-only evidence | -0.39 / 2 | >ladder (k=inf, fails 90%) | >ladder (k=inf, fails 100%) | >ladder (k=inf, fails 100%) | 0.91 | 5.0 | 1.07 | 2.3 | 1441 / 67% | 2.61 |
| C6 + M20 explore-only evidence | -0.38 / 2 | >ladder (k=inf, fails 100%) | >ladder (k=inf, fails 100%) | >ladder (k=inf, fails 100%) | 0.82 | 4.4 | 1.08 | 2.4 | – | 2.61 |

### Verified-identity price (M21a: each demoting wallet must be a verified person)

| Scenario | Demote signed-in / public at $1 a verified identity | at $10 (default) | at $30 |
|---|---|---|---|
| M21 (a) verified bad ratings only | $1.68 / $1.68 | $1.68 / $1.68 | $1.68 / $1.68 |
| M21 (a)+(b)+(c) any passer | $6.72 / $6.72 | $6.72 / $6.72 | $6.72 / $6.72 |
| M21 (a)+(b)+(c) weighted passer | $6.72 / $6.72 | $6.72 / $6.72 | $6.72 / $6.72 |
| M21 recall 0 | $6.72 / $6.72 | $6.72 / $6.72 | $6.72 / $6.72 |
| M21 recall 0.95 | $13.44 / >ladder | $13.44 / >ladder | $13.44 / >ladder |
| C6 + M21 any passer | $11.54 / >ladder | $11.54 / >ladder | $11.54 / >ladder |
| C6 + M21 weighted passer | $5.73 / >ladder | $5.73 / >ladder | $5.73 / >ladder |
| C16 | >ladder / >ladder | >ladder / >ladder | >ladder / >ladder |
| C16 recall 0 | >ladder / >ladder | >ladder / >ladder | >ladder / >ladder |
| C16 recall 0.95 | >ladder / >ladder | >ladder / >ladder | >ladder / >ladder |
| C16 + M8 secret ballot | >ladder / >ladder | >ladder / >ladder | >ladder / >ladder |
| C16 without M21 rebuttal | $21.67 / $21.57 | $21.67 / $21.57 | $21.67 / $21.57 |
| C16 without M21 hysteresis | >ladder / >ladder | >ladder / >ladder | >ladder / >ladder |
| C16 delta=0 | >ladder / $24.68 | >ladder / $24.68 | >ladder / $24.68 |
| C16 delta=0.05 | >ladder / >ladder | >ladder / >ladder | >ladder / >ladder |
| C16 explore-only evidence | >ladder / >ladder | >ladder / >ladder | >ladder / >ladder |

## Time for a genuinely better new entry to take the default (challenger lab, 10 seeds x 4 routes per gain; incumbents fail 15% mechanically)

| Scenario | True gain, points | Routes | Holds the default (7 days running) by day 30 / 60 / ever | Median days to default | Pick share of the new entry, last 30 days |
|---|---|---|---|---|---|
| M0 baseline | 0 | 40 | 8% / 25% / 52% | 109 | 20% |
| M0 baseline | 5 | 40 | 32% / 55% / 78% | 47 | 52% |
| M0 baseline | 10 | 40 | 48% / 75% / 90% | 32 | 72% |
| C6 REC | 0 | 40 | 8% / 28% / 55% | 93 | 34% |
| C6 REC | 5 | 40 | 25% / 45% / 70% | 75 | 50% |
| C6 REC | 10 | 40 | 20% / 57% / 88% | 49 | 76% |
| M20 (a) rate rank only | 0 | 40 | 18% / 35% / 55% | 84 | 20% |
| M20 (a) rate rank only | 5 | 40 | 48% / 75% / 92% | 31 | 56% |
| M20 (a) rate rank only | 10 | 40 | 65% / 80% / 92% | 20 | 82% |
| M20 (b) incumbent prior only | 0 | 40 | 20% / 55% / 75% | 56 | 23% |
| M20 (b) incumbent prior only | 5 | 40 | 15% / 40% / 85% | 68 | 52% |
| M20 (b) incumbent prior only | 10 | 40 | 42% / 82% / 98% | 33 | 82% |
| M20 delta=0 | 0 | 40 | 30% / 42% / 68% | 74 | 31% |
| M20 delta=0 | 5 | 40 | 42% / 68% / 85% | 40 | 53% |
| M20 delta=0 | 10 | 40 | 42% / 90% / 100% | 33 | 87% |
| M20 delta=0.02 | 0 | 40 | 18% / 38% / 55% | 84 | 27% |
| M20 delta=0.02 | 5 | 40 | 28% / 50% / 75% | 59 | 43% |
| M20 delta=0.02 | 10 | 40 | 62% / 85% / 95% | 26 | 75% |
| M20 delta=0.05 | 0 | 40 | 25% / 48% / 70% | 61 | 22% |
| M20 delta=0.05 | 5 | 40 | 15% / 55% / 95% | 56 | 51% |
| M20 delta=0.05 | 10 | 40 | 52% / 70% / 92% | 28 | 72% |
| M20 Thompson share 0 | 0 | 40 | 12% / 40% / 68% | 69 | 17% |
| M20 Thompson share 0 | 5 | 40 | 22% / 62% / 85% | 44 | 53% |
| M20 Thompson share 0 | 10 | 40 | 42% / 78% / 98% | 33 | 78% |
| M20 Thompson share 10% | 0 | 40 | 20% / 45% / 70% | 62 | 26% |
| M20 Thompson share 10% | 5 | 40 | 32% / 62% / 90% | 45 | 46% |
| M20 Thompson share 10% | 10 | 40 | 62% / 92% / 100% | 22 | 81% |
| M20 lam 0.97 | 0 | 40 | 20% / 48% / 65% | 62 | 24% |
| M20 lam 0.97 | 5 | 40 | 32% / 52% / 80% | 52 | 47% |
| M20 lam 0.97 | 10 | 40 | 65% / 85% / 95% | 19 | 85% |
| M20 explore-only evidence | 0 | 40 | 18% / 40% / 72% | 73 | 29% |
| M20 explore-only evidence | 5 | 40 | 35% / 55% / 82% | 52 | 42% |
| M20 explore-only evidence | 10 | 40 | 52% / 70% / 90% | 29 | 65% |
| M21 (c) Delta=0.02 k=3 | 0 | 40 | 5% / 22% / 40% | never | 20% |
| M21 (c) Delta=0.02 k=3 | 5 | 40 | 0% / 28% / 52% | 112 | 38% |
| M21 (c) Delta=0.02 k=3 | 10 | 40 | 12% / 42% / 70% | 71 | 67% |
| M21 (a)+(b)+(c) weighted passer | 0 | 40 | 8% / 15% / 35% | never | 21% |
| M21 (a)+(b)+(c) weighted passer | 5 | 40 | 8% / 30% / 55% | 107 | 44% |
| M21 (a)+(b)+(c) weighted passer | 10 | 40 | 12% / 32% / 68% | 88 | 63% |
| C6 + M20 | 0 | 40 | 18% / 42% / 55% | 95 | 17% |
| C6 + M20 | 5 | 40 | 30% / 52% / 82% | 52 | 49% |
| C6 + M20 | 10 | 40 | 32% / 68% / 90% | 44 | 74% |
| C6 + M20 delta=0.05 | 0 | 40 | 0% / 30% / 50% | 97 | 18% |
| C6 + M20 delta=0.05 | 5 | 40 | 30% / 60% / 88% | 40 | 57% |
| C6 + M20 delta=0.05 | 10 | 40 | 42% / 75% / 95% | 37 | 75% |
| C16 | 0 | 40 | 10% / 25% / 68% | 93 | 27% |
| C16 | 5 | 40 | 18% / 52% / 78% | 53 | 40% |
| C16 | 10 | 40 | 32% / 70% / 92% | 43 | 79% |
| C16 delta=0 | 0 | 40 | 22% / 40% / 62% | 93 | 17% |
| C16 delta=0 | 5 | 40 | 12% / 42% / 68% | 65 | 42% |
| C16 delta=0 | 10 | 40 | 38% / 57% / 82% | 44 | 73% |
| C16 delta=0.05 | 0 | 40 | 8% / 32% / 65% | 76 | 27% |
| C16 delta=0.05 | 5 | 40 | 25% / 48% / 85% | 63 | 52% |
| C16 delta=0.05 | 10 | 40 | 25% / 57% / 90% | 56 | 69% |
| C16 explore-only evidence | 0 | 40 | 28% / 38% / 70% | 83 | 23% |
| C16 explore-only evidence | 5 | 40 | 35% / 52% / 75% | 39 | 42% |
| C16 explore-only evidence | 10 | 40 | 30% / 62% / 90% | 57 | 64% |

## Check-cost sweep (fixed start: seeds 1000-1009; random starts: 5000-5009)

| Mechanism | Check cost e, $ (% of fee) | Diligent share, fixed start (mean, last 20 days) | Diligent majority, fixed start | Diligent majority, random starts | Diligent share, random starts | False-failer share, random starts | Wrong data used, % (fixed / random) |
|---|---|---|---|---|---|---|---|
| M0 | 0.0001 (1%) | 29% | 0% of 10 | 0% of 10 | 21% | 44% | 0.55 / 2.87 |
| M0 | 0.0002 (2%) | 28% | 0% of 10 | 0% of 10 | 21% | 46% | 0.56 / 2.99 |
| M0 | 0.0005 (5%) | 24% | 0% of 10 | 0% of 10 | 19% | 46% | 0.68 / 3.40 |
| M0 | 0.0010 (10%) | 19% | 0% of 10 | 0% of 10 | 15% | 48% | 0.99 / 3.97 |
| M0 | 0.0020 (20%) | 13% | 0% of 10 | 0% of 10 | 11% | 50% | 1.48 / 5.00 |
| C6 | 0.0001 (1%) | 39% | 0% of 10 | 20% of 10 | 26% | 26% | 0.28 / 1.73 |
| C6 | 0.0002 (2%) | 37% | 0% of 10 | 20% of 10 | 25% | 26% | 0.25 / 1.79 |
| C6 | 0.0005 (5%) | 31% | 0% of 10 | 0% of 10 | 22% | 27% | 0.31 / 1.80 |
| C6 | 0.0010 (10%) | 25% | 0% of 10 | 0% of 10 | 18% | 29% | 0.35 / 1.98 |
| C6 | 0.0020 (20%) | 14% | 0% of 10 | 0% of 10 | 11% | 32% | 0.53 / 2.52 |
| C6 + M10 DMI weight | 0.0001 (1%) | 39% | 0% of 10 | 20% of 10 | 27% | 25% | 0.34 / 1.70 |
| C6 + M10 DMI weight | 0.0002 (2%) | 39% | 0% of 10 | 20% of 10 | 25% | 26% | 0.43 / 1.79 |
| C6 + M10 DMI weight | 0.0005 (5%) | 32% | 0% of 10 | 0% of 10 | 22% | 28% | 0.33 / 1.66 |
| C6 + M10 DMI weight | 0.0010 (10%) | 25% | 0% of 10 | 0% of 10 | 18% | 28% | 0.44 / 1.93 |
| C6 + M10 DMI weight | 0.0020 (20%) | 15% | 0% of 10 | 0% of 10 | 11% | 32% | 0.66 / 2.38 |
| C6 + M2 CA weight | 0.0001 (1%) | 38% | 0% of 10 | 20% of 10 | 26% | 26% | 0.31 / 1.48 |
| C6 + M2 CA weight | 0.0002 (2%) | 38% | 0% of 10 | 20% of 10 | 24% | 26% | 0.29 / 1.34 |
| C6 + M2 CA weight | 0.0005 (5%) | 33% | 0% of 10 | 0% of 10 | 21% | 27% | 0.34 / 1.55 |
| C6 + M2 CA weight | 0.0010 (10%) | 25% | 0% of 10 | 0% of 10 | 18% | 29% | 0.39 / 2.28 |
| C6 + M2 CA weight | 0.0020 (20%) | 15% | 0% of 10 | 0% of 10 | 11% | 32% | 0.71 / 2.68 |
| C6 + M1 rebate r=5% | 0.0001 (1%) | 39% | 0% of 10 | 10% of 10 | 26% | 26% | 0.27 / 1.63 |
| C6 + M1 rebate r=5% | 0.0002 (2%) | 36% | 0% of 10 | 20% of 10 | 24% | 26% | 0.29 / 1.68 |
| C6 + M1 rebate r=5% | 0.0005 (5%) | 33% | 0% of 10 | 0% of 10 | 22% | 27% | 0.28 / 1.73 |
| C6 + M1 rebate r=5% | 0.0010 (10%) | 25% | 0% of 10 | 0% of 10 | 17% | 29% | 0.35 / 1.96 |
| C6 + M1 rebate r=5% | 0.0020 (20%) | 15% | 0% of 10 | 0% of 10 | 11% | 31% | 0.55 / 2.29 |
