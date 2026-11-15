"""Consistency checks that need no random-number generator.

Recomputes the paper's tables and text from the supplementary sheet
(Supplementary_file_1_data.csv, the 'data' sheet of Supplementary_file_1.xls) and checks the
sheet's own internal structure. Prints numbered observations.
"""
import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / 'Supplementary_file_1_data.csv', encoding='utf-8')))
col = lambda c: np.array([float(r[c]) for r in rows])
S, B, P, D = (col(c) for c in ('SocialMediaUse', 'BodyImageDissatisfaction', 'PhysicalActivity', 'DietaryBehavior'))
VD, VM, MD, MM, WD, WM = (col(c) for c in ('VigorousDays', 'VigorousMinutes', 'ModerateDays', 'ModerateMinutes', 'WalkingDays', 'WalkingMinutes'))
LEVEL, G, AGE = col('PA_Level'), col('Gender'), col('Age')
N = len(rows)
z = lambda x: (x - x.mean()) / x.std(ddof=1)


def ols(y, X):
    A = np.column_stack([np.ones(len(y))] + list(X))
    return np.linalg.lstsq(A, y, rcond=None)[0]


print('1. Sample size')
print(f'   rows in the sheet: {N}; the paper reports n = 422 (Tables 1-3, 9, Methods)')
print(f'   Results text: "F(2, 297)" for all three ANOVAs -> N = 297 + 3 = {297 + 3}')
for lab, lv in (('High', 1), ('Low', 2), ('Moderate', 3)):
    print(f'   PA level {lab}: sheet n = {int((LEVEL == lv).sum())}')
print('   Table 9 group sizes: High 81, Low 95, Moderate 246 (sum 422); Table 1 uses the same counts')
print(f'   Table 1 gender: Female 230, Male 192; sheet: Female {int((G == 0).sum())}, Male {int((G == 1).sum())}')

print('\n2. Table 2 (descriptives), recomputed from the sheet (n = 300)')
# paper: mean, SD, skewness, kurtosis, Kolmogorov-Smirnov D, Shapiro-Wilk W, Shapiro-Wilk P
# (the paper's K-S P values are SPSS's Lilliefors-corrected ones and are not recomputed here)
t2 = {'Social media use': (S, 3.50, 0.689, 0.175, 0.597, 0.031, 0.994, 0.306),
      'Body image dissatisfaction': (B, 2.13, 0.563, 0.076, -0.063, 0.025, 0.997, 0.847),
      'Physical activity': (P, 1446.08, 880.940, 0.621, -0.094, 0.069, 0.964, 0.000),
      'Dietary behavior': (D, 1.35, 0.705, -0.007, 0.211, 0.027, 0.997, 0.919)}
for name, (x, *paper) in t2.items():
    ks = stats.kstest(z(x), 'norm')
    sw = stats.shapiro(x)
    mine = (x.mean(), x.std(ddof=1), stats.skew(x, bias=False), stats.kurtosis(x, bias=False), ks.statistic, sw.statistic, sw.pvalue)
    print(f'   {name}: mean/SD/S/K/KS-D/SW-W/SW-P')
    print('      paper: ' + ' / '.join(f'{v:g}' for v in paper))
    print('      sheet: ' + ' / '.join(f'{v:.2f}' if i == 0 and abs(v) >= 100 else f'{v:.3f}' for i, v in enumerate(mine)))

print('\n3. Table 4 (correlations), recomputed')
R = np.corrcoef([S, B, P, D])
for (a, b, pap) in ((1, 0, 0.707), (2, 0, -0.273), (2, 1, -0.210), (3, 0, 0.584), (3, 1, 0.594), (3, 2, -0.443)):
    names = ['SMU', 'BID', 'PA', 'DB']
    print(f'   r({names[a]}, {names[b]}): paper {pap:+.3f}, sheet {R[a, b]:+.3f}')

print('\n4. Table 1 / text: age')
print(f'   paper: mean 22.82, SD 2.42, range 18-30; sheet: mean {AGE.mean():.2f}, SD {AGE.std(ddof=1):.2f}, range {int(AGE.min())}-{int(AGE.max())}')

print('\n5. Table 9 (one-way ANOVA by PA level), recomputed')
paper9 = {'Social media use': (S, 11.326), 'Body image dissatisfaction': (B, 9.329), 'Dietary behavior': (D, 31.460)}
for name, (x, fp) in paper9.items():
    grp = [x[LEVEL == lv] for lv in (1, 2, 3)]
    f = stats.f_oneway(*grp)
    ms = ' '.join(f'{g.mean():.2f}±{g.std(ddof=1):.2f}' for g in grp)
    print(f'   {name}: sheet High/Low/Moderate {ms}; F(2, {N - 3}) = {f.statistic:.3f} (paper {fp})')

print('\n6. Table 7 (mediation paths), recomputed with ordinary least squares on the sheet')
a1 = ols(B, [S])[1]
a2 = ols(P, [S])[1]
bm = ols(D, [S, B, P])
tot = ols(D, [S])[1]
print(f'   a (SMU -> BID) = {a1:.3f}   (paper 0.578)')
print(f'   b (BID -> DB | SMU, PA) = {bm[2]:.3f}   (paper 0.442)')
print(f'   c\' (SMU -> DB | BID, PA) = {bm[1]:.3f}   (paper 0.258)')
print(f'   c (total) = {tot:.3f}   (paper 0.597)')
print(f'   a (SMU -> PA) = {a2:.3f}   (paper -348.717)')
print(f'   b (PA -> DB | SMU, BID) = {bm[3]:.5f}   (paper -0.041; the paper\'s a*b = 0.084 equals {a2 * bm[3]:.3f} with this slope)')
print(f'   indirect via BID a*b = {a1 * bm[2]:.3f}   (paper 0.256)')

print('\n7. Values the described instruments cannot produce')
print(f'   SMU is described as an average of 8 five-point items (1-5): {int((S > 5).sum())} rows exceed 5 (max {S.max():.3f}); '
      f'multiples of 1/8 in the column: {int((np.abs(S * 8 - np.round(S * 8)) < 1e-9).sum())} of {N}')
print(f'   BID (BSQ-16 item average) multiples of 1/16: {int((np.abs(B * 16 - np.round(B * 16)) < 1e-9).sum())} of {N}')
print(f'   DEBQ-based dietary behavior is negative in {int((D < 0).sum())} rows (min {D.min():.3f})')
print('   (the four scale columns are stored with 16 significant digits, not at a scale step)')

print('\n8. Physical activity vs the IPAQ scoring the paper describes')
met = 8 * VD * VM + 4 * MD * MM + 3.3 * WD * WM
print(f'   paper: MET-min = 8.0*vigorous + 4.0*moderate + 3.3*walking (days x minutes); rows where the sheet PA equals it: {int((np.abs(P - met) < 1e-6).sum())} of {N}')
m = P > 0
c = np.polyfit(S[m], (P - met)[m], 1)
print(f'   PA - IPAQ MET-min vs SMU over the {int(m.sum())} rows with PA > 0: slope {c[0]:.2f}, intercept {c[1]:.1f}; residual SD {np.std((P - met)[m] - np.polyval(c, S[m])):.1f}')
print(f'   rows with PA = 0 exactly: {int((P == 0).sum())}; rows where IPAQ MET-min would be 0: {int((met == 0).sum())}')
lv_sheet = np.where(P >= 3000, 1, np.where(P < 600, 2, 3))
lv_met = np.where(met >= 3000, 1, np.where(met < 600, 2, 3))
print(f'   PA_Level equals the paper\'s cut-offs (<600, 600-2,999, >=3,000) applied to the sheet PA in {int((lv_sheet == LEVEL).sum())} of {N} rows; applied to the IPAQ MET-min above: {int((lv_met == LEVEL).sum())} of {N}')

print('\n9. Days and minutes columns')
for nm, d_, lo, hi in (('VigorousDays', VD, 0, 6), ('ModerateDays', MD, 0, 6), ('WalkingDays', WD, 0, 6), ('VigorousMinutes', VM, 0, 60), ('ModerateMinutes', MM, 0, 60), ('WalkingMinutes', WM, 0, 60)):
    counts = np.bincount(d_.astype(int), minlength=hi + 1)
    p = stats.chisquare(counts).pvalue
    print(f'   {nm}: counts per value {counts.min()}-{counts.max()}, range {int(d_.min())}-{int(d_.max())}; chi-square test against a flat distribution p = {p:.2f}')
for lab, d_, m_ in (('vigorous', VD, VM), ('moderate', MD, MM), ('walking', WD, WM)):
    print(f'   {lab}: 0 days but minutes > 0 in {int(((d_ == 0) & (m_ > 0)).sum())} rows; days > 0 but 0 minutes in {int(((d_ > 0) & (m_ == 0)).sum())} rows')
r_ = np.corrcoef([VD, VM, MD, MM, WD, WM, AGE, G])
print(f'   largest |correlation| among days, minutes, age and gender: {np.abs(r_ - np.eye(8)).max():.3f}')
print(f'   age vs the other columns: largest |r| = {max(abs(np.corrcoef(AGE, x)[0, 1]) for x in (S, B, P, D)):.3f}')

print('\n10. Age and gender')
print(f'   age 18: {int((AGE == 18).sum())} rows; age 30: {int((AGE == 30).sum())} rows')
print(f'   Gender coded 0/1 = Female/Male (tags sheet): {int((G == 0).sum())} / {int((G == 1).sum())}')
