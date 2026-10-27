# Generated tables (run.py)

## Harm and equilibrium, mean [5th–95th percentile over seeds]

| Scenario | Wrong data used, % calls | Served bad first, % calls | Broken attempts, % calls | Days a subtle entry stays top, mean (median) | Strategy shares D/L/C/F(/S), % | Overhead, % paid |
|---|---|---|---|---|---|---|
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

## Refund policing, mean [5th–95th percentile]

| Scenario | Contributor revenue lost to false fails, % (careful cheaters / rotators) | False claims, % of failure claims | Honest payers refused, % diligent (lazy) | Careful cheater avoids, % fees | Rotator avoids, % fees | Identities per rotator | Claims voided by rebuttal (of them true failures) |
|---|---|---|---|---|---|---|---|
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

## Attacks and wash trading (median dollars for 7 days; k = attacker wallets a day)

| Scenario | Demote good, signed-in | Demote good, public | Keep bad, signed-in | Keep bad, public | Wash: profit per faked $, owner of route+site+platform | Wash: route only, incl. rank gain | Rank gained, pick share |
|---|---|---|---|---|---|---|---|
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

## Damage vs number of Sybils (demote; target score drop / share of the window still top)

| Scenario | k=0 | k=1 | k=2 | k=4 | k=8 | k=16 | k=32 | k=64 |
|---|---|---|---|---|---|---|---|---|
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

## Mechanism diagnostics

| Scenario | Diagnostic (mean over seeds) |
|---|---|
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
