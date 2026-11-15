"""Regenerate the 'data' sheet of Supplementary_file_1.xls with NumPy's legacy generator (seed 42).

The sheet has 300 rows x 13 columns. Two runs of `np.random.seed(42)` reproduce all of it:

  run A  integer columns: six randint blocks (days and minutes of activity), then Gender
  run B  normal draws: SocialMediaUse, three noise blocks, Age; the other columns are
         arithmetic on those blocks and on the run-A integers

Reads Supplementary_file_1_data.csv (the published values), writes compare.csv
(published, generated, diff = published - generated; generated is the exact output before
rounding) and exits non-zero unless every cell is reproduced.

A float cell counts as reproduced when it equals the generated double rounded to 16
significant digits (the sheet stores 16 significant digits); the summary also says how many
are bit-identical to the unrounded double. Integer cells must be equal.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N = 300

# ---- run A: np.random.seed(42), integer columns -------------------------------------------
rs = np.random.RandomState(42)
VigorousDays = rs.randint(0, 7, N)        # 0..6
VigorousMinutes = rs.randint(0, 61, N)    # 0..60
ModerateDays = rs.randint(0, 7, N)
ModerateMinutes = rs.randint(0, 61, N)
WalkingDays = rs.randint(0, 7, N)
WalkingMinutes = rs.randint(0, 61, N)
rs.random_sample(564)                     # 1,128 words (564 doubles) used by something not in the sheet
Gender = (rs.random_sample(N) >= 0.55).astype(int)   # = np.random.choice([0, 1], N, p=[0.55, 0.45])

# ---- run B: np.random.seed(42), normal draws ----------------------------------------------
rs = np.random.RandomState(42)
z = rs.standard_normal(1730)
smu = 3.5 + 0.7 * z[0:300]                # normal(3.5, 0.7)
noise_pa = z[300:600]
noise_bid = z[600:900]
noise_db = z[900:1200]
# z[1200:1430] (230 draws): not used by any column of the sheet
z_age = z[1430:1730]

SocialMediaUse = smu
BodyImageDissatisfaction = 0.6 * smu + 0.4 * noise_bid
met = (8 * (VigorousDays * VigorousMinutes) + 4 * (ModerateDays * ModerateMinutes)
       + 3.3 * (WalkingDays * WalkingMinutes))                         # IPAQ MET-min/week
PhysicalActivity = np.maximum(0, met + (3.5 - smu) * 300 + 100 * noise_pa)
DietaryBehavior = (0.45 * BodyImageDissatisfaction - 0.25 * (PhysicalActivity / 1000)
                   + 0.2 * smu + 0.5 * noise_db)
PA_Level = np.where(PhysicalActivity >= 3000, 1, np.where(PhysicalActivity < 600, 2, 3))  # 1 High, 2 Low, 3 Moderate
Age_unclipped = np.round(22.5 + 2.5 * z_age)
Age = np.clip(Age_unclipped, 18, 30).astype(int)

GEN = {
    'SocialMediaUse': SocialMediaUse, 'BodyImageDissatisfaction': BodyImageDissatisfaction,
    'PhysicalActivity': PhysicalActivity, 'DietaryBehavior': DietaryBehavior,
    'VigorousDays': VigorousDays, 'VigorousMinutes': VigorousMinutes,
    'ModerateDays': ModerateDays, 'ModerateMinutes': ModerateMinutes,
    'WalkingDays': WalkingDays, 'WalkingMinutes': WalkingMinutes,
    'PA_Level': PA_Level, 'Gender': Gender, 'Age': Age,
}
FLOAT = {'SocialMediaUse', 'BodyImageDissatisfaction', 'PhysicalActivity', 'DietaryBehavior'}

# ---- compare ------------------------------------------------------------------------------
pub = list(csv.DictReader(open(HERE / 'Supplementary_file_1_data.csv', encoding='utf-8')))
assert len(pub) == N
out = [{'row': r['row']} for r in pub]
tally = {}
for col, g in GEN.items():
    ok = exact = 0
    for i, r in enumerate(pub):
        p = float(r[col]) if col in FLOAT else int(r[col])
        gv = float(g[i]) if col in FLOAT else int(g[i])
        if col in FLOAT:
            hit = p == float(f'{gv:.16g}')
            exact += p == gv
            d = p - gv
            dtxt = '0' if d == 0 else f'{d:.2e}'
        else:
            hit = p == gv
            exact += hit
            dtxt = '0' if p == gv else f'{p - gv:.2e}'
        ok += hit
        out[i][f'{col}_published'] = r[col]
        out[i][f'{col}_generated'] = repr(gv)
        out[i][f'{col}_diff'] = dtxt
    tally[col] = (ok, exact)

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

tot_ok = tot_exact = 0
for col, (ok, exact) in tally.items():
    extra = f' ({exact} bit-identical)' if col in FLOAT else ''
    print(f'{col}: {ok} of {N} cells reproduced{extra}')
    tot_ok += ok
    tot_exact += exact
print(f'Age: {int((Age_unclipped < 18).sum())} draws clipped up to 18, {int((Age_unclipped > 30).sum())} clipped down to 30')
print(f'\n{tot_ok} of {N * len(GEN)} cells reproduced.')
sys.exit(0 if tot_ok == N * len(GEN) else 1)
