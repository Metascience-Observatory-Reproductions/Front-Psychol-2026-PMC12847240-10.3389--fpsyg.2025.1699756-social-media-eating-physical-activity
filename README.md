# Reproducing data in "Social media use and disordered eating in young adults: the protective and risk pathways of physical activity and body image" with a random number generator

**Summary**

- All **3,900 cells** (300 rows × 13 columns) of the `data` sheet of the paper's `Supplementary_file_1.xls` are reproduced by NumPy's legacy generator with seed 42: `python replay.py` ends in `3900 of 3900 cells reproduced.`
- Four columns are normal draws or arithmetic on them (`SocialMediaUse`, `BodyImageDissatisfaction`, `PhysicalActivity`, `DietaryBehavior`), `Age` is a rounded normal draw, and the six activity days/minutes columns and `Gender` are integer and uniform draws; `PA_Level` follows from `PhysicalActivity`.
- The paper presents these values as the survey responses of 422 university students and does not say anything about generated values.
- The paper's own Tables 1, 2, 4, 7 and 9 and its text (the "F(2, 297)" degrees of freedom) are computed from these 300 rows, not from 422 participants.

## Paper

Wei Yu, Liwen Cui, Changli Liu, Jian Wang, Jianye Li, Mariusz Lipowski. "Social media use and
disordered eating in young adults: the protective and risk pathways of physical activity and body
image." *Frontiers in Psychology* 2026; 16: 1699756 (published 14 January 2026).
[doi:10.3389/fpsyg.2025.1699756](https://doi.org/10.3389/fpsyg.2025.1699756) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC12847240).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

`Supplementary_file_1.xls` has two sheets. `data` holds 13 columns for 300 participants (variable
names in English); `tags` only maps the codes of `PA_Level` (1 High, 2 Low, 3 Moderate) and `Gender`
(0 Female, 1 Male). The paper does not describe the file. The Data availability statement says:
"The original contributions presented in this study are included in this article/Supplementary
material, further inquiries can be directed to the corresponding authors."

What the paper says the study is (Methods, Participants and Procedure): "Total of 422 young adults
(aged 18-30 years) residing in mainland China were included in this study"; "This study adopted a
cross-sectional online survey design. Data were collected over 4 months from November 2024 to
February 2025"; "The final sample size was 445. After eliminating invalid samples, the effective
sample size was 422". Social media use used 8 items on "a five-point Likert scale ranging from 1
(Never) to 5 (Very Often)" and "Total scores were obtained by averaging the item scores" (Instruments).
Physical activity was scored "by multiplying the assigned MET values for each intensity level
(vigorous = 8.0 METs, moderate = 4.0 METs, walking = 3.3 METs) by the reported duration and frequency
of each activity" (Instruments). The Methods and Results contain no sentence about simulated,
synthetic or randomly generated values; the only random procedure mentioned is bootstrapping
("Bootstrapping procedures with 5,000 resamples", Data analysis).
`supplementary_file_1_data.csv` is the `data` sheet, transcribed at full stored precision.

## Finding

Two runs of `np.random.seed(42)` regenerate the sheet (`replay.py` is the complete, NumPy-only version):

```python
# run A: integer columns
np.random.seed(42)
VigorousDays    = np.random.randint(0, 7, 300);  VigorousMinutes = np.random.randint(0, 61, 300)
ModerateDays    = np.random.randint(0, 7, 300);  ModerateMinutes = np.random.randint(0, 61, 300)
WalkingDays     = np.random.randint(0, 7, 300);  WalkingMinutes  = np.random.randint(0, 61, 300)
np.random.random_sample(564)                     # consumed by something that is not in the sheet
Gender = (np.random.random_sample(300) >= 0.55).astype(int)   # = np.random.choice([0, 1], 300, p=[.55, .45])

# run B: normal draws
np.random.seed(42)
z = np.random.standard_normal(1730)
SocialMediaUse           = 3.5 + 0.7 * z[0:300]                      # normal(3.5, 0.7)
BodyImageDissatisfaction = 0.6 * SocialMediaUse + 0.4 * z[600:900]
met = 8*(VD*VM) + 4*(MD*MM) + 3.3*(WD*WM)                            # IPAQ MET-min/week, from run A
PhysicalActivity = np.maximum(0, met + (3.5 - SocialMediaUse) * 300 + 100 * z[300:600])
DietaryBehavior  = 0.45*BodyImageDissatisfaction - 0.25*(PhysicalActivity/1000) + 0.2*SocialMediaUse + 0.5*z[900:1200]
PA_Level = 1 if PhysicalActivity >= 3000, 2 if < 600, else 3
Age = np.clip(np.round(22.5 + 2.5 * z[1430:1730]), 18, 30)
```

- **Ranges and distributions.** Days are uniform integers 0-6, minutes uniform integers 0-60,
  `Gender` is 1 with probability 0.45, `Age` is a rounded normal with mean 22.5 and SD 2.5
  clipped to 18-30 (6 draws fall below 18 and are set to 18).
- **Derived columns use unrounded values.** `PhysicalActivity` is the IPAQ MET-min computed from the
  sheet's own days and minutes, plus `300 * (3.5 - SocialMediaUse)` and a normal term with SD 100,
  floored at 0 (6 rows). `DietaryBehavior` uses the unrounded `PhysicalActivity`; with the stored
  16-digit value instead, 36 cells would differ in the last digit.
- **Stream positions.** Run B uses normal draws 0-299, 300-599, 600-899, 900-1199 and 1430-1729. Run A
  uses 32-bit words 0-1967 for the six `randint` blocks and 3096-3695 for `Gender`. The gaps are listed
  under "Not explained".
- The floats in the sheet carry 16 significant digits: a cell counts as reproduced when it equals the
  generated double rounded to 16 digits. 586 of the 1,200 float cells are also bit-identical to the
  unrounded double; `compare.csv` holds the exact generated values and the differences (at most 4.6e-13
  in absolute value, at most 4.5e-16 relative).
- The paper does not say these values were simulated.

Run `python replay.py` (NumPy only). It writes `compare.csv` and prints, last line:

    3900 of 3900 cells reproduced.

### Published vs generated, first and last rows

<table>
<tr><th rowspan="2">Sheet row</th><th colspan="2">SocialMediaUse</th><th colspan="2">BodyImageDissatisfaction</th><th colspan="2">PhysicalActivity</th><th colspan="2">DietaryBehavior</th><th colspan="2">VigorousDays</th><th colspan="2">VigorousMinutes</th><th colspan="2">Gender</th><th colspan="2">Age</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>2</td><td>3.848</td><td>3.848</td><td>2.611</td><td>2.611</td><td>1356.89</td><td>1356.89</td><td>1.790</td><td>1.790</td><td>6</td><td>6</td><td>18</td><td>18</td><td>0</td><td>0</td><td>23</td><td>23</td></tr>
<tr><td>3</td><td>3.403</td><td>3.403</td><td>1.673</td><td>1.673</td><td>1048.62</td><td>1048.62</td><td>0.975</td><td>0.975</td><td>3</td><td>3</td><td>25</td><td>25</td><td>1</td><td>1</td><td>25</td><td>25</td></tr>
<tr><td>4</td><td>3.953</td><td>3.953</td><td>2.720</td><td>2.720</td><td>508.51</td><td>508.51</td><td>1.902</td><td>1.902</td><td>4</td><td>4</td><td>2</td><td>2</td><td>1</td><td>1</td><td>25</td><td>25</td></tr>
<tr><td>5</td><td>4.566</td><td>4.566</td><td>3.282</td><td>3.282</td><td>948.40</td><td>948.40</td><td>2.792</td><td>2.792</td><td>6</td><td>6</td><td>18</td><td>18</td><td>1</td><td>1</td><td>21</td><td>21</td></tr>
<tr><td>300</td><td>4.069</td><td>4.069</td><td>2.924</td><td>2.924</td><td>259.27</td><td>259.27</td><td>2.177</td><td>2.177</td><td>2</td><td>2</td><td>28</td><td>28</td><td>0</td><td>0</td><td>23</td><td>23</td></tr>
<tr><td>301</td><td>3.941</td><td>3.941</td><td>2.038</td><td>2.038</td><td>989.71</td><td>989.71</td><td>2.140</td><td>2.140</td><td>3</td><td>3</td><td>13</td><td>13</td><td>0</td><td>0</td><td>27</td><td>27</td></tr>
</table>

`compare.csv` has all 300 rows, 13 columns, as `<column>_published`, `_generated`, `_diff`.

## Supporting observations (`python checks.py`)

1. **The sheet has 300 rows; the paper has 422 participants.** The Results give "F(2, 297)" for all
   three ANOVAs, i.e. N = 300. Table 9's groups (High 81, Low 95, Moderate 246) and Table 1's gender
   split (230 / 192) differ from the sheet's (19 / 55 / 226 and 169 / 131).
2. **Table 2 is computed from the 300 rows.** Means, SDs, skewness, kurtosis, Kolmogorov-Smirnov D and
   Shapiro-Wilk W and P of all four variables match the sheet at the printed precision.
3. **Table 4's six correlations** (0.707, -0.273, -0.210, 0.584, 0.594, -0.443) match the sheet.
4. **Age:** mean 22.82, SD 2.42, range 18-30 match Table 1, as does the sheet.
5. **Table 9:** every group mean and SD and all three F values (11.326, 9.329, 31.460) match, with
   df = (2, 297), although the group sizes printed in the table differ.
6. **Table 7:** a = 0.578, b = 0.442, c' = 0.258, c = 0.597 and a = -348.717 are reproduced by least
   squares on the sheet. Table 7 prints -0.041 for the physical-activity to dietary-behavior path;
   the sheet's slope is -0.00024, and the printed indirect effect 0.084 matches only that slope.
7. **Values the instruments cannot give.** `SocialMediaUse` is described as a 1-5 average but 6 rows
   exceed 5 (max 6.197) and none is a multiple of 1/8; `BodyImageDissatisfaction` has no multiple of
   1/16; `DietaryBehavior` is negative in 12 rows.
8. **Physical activity is not the IPAQ score the paper describes.** It equals the MET-min from the
   sheet's days and minutes in 0 of 300 rows; it differs from it by about `1050 - 300 * SocialMediaUse`
   plus a noise term (residual SD about 95). `PA_Level` matches the paper's cut-offs applied to this column in
   300 of 300 rows (273 of 300 when applied to the plain IPAQ score).
9. **Days and minutes.** All six columns are flat over their ranges (chi-square p 0.10-0.87), with
   40-46 rows per intensity that have 0 days but positive minutes, and are uncorrelated with each
   other, `Age` and `Gender` (largest |r| = 0.089).

## Not explained

- **Unused draws.** Run B skips normal draws 1200-1429 (230 values) between `DietaryBehavior`'s noise
  and `Age`. Run A skips 1,128 words (564 doubles) between `WalkingMinutes` and `Gender`. No column of
  the sheet uses them; they may belong to variables that were drawn and not saved.
- **Two runs of seed 42.** Both runs start at the beginning of the same seeded stream, so the
  program must have reseeded between them. The order of the real program is not known.
- **16-digit storage.** The sheet's floats equal the generated doubles rounded to 16 significant
  digits; why they are stored that way is not known.
- **Table 7's -0.041** (see observation 6) and the 422 vs 300 participant counts are inconsistencies
  inside the paper's own numbers; this repository cannot say where they come from.
- **Not in the sheet:** the item-level data behind the CFA (Tables 5, 6, 8), the bootstrap
  confidence intervals, and Table 3 cannot be checked, and Table 1's and Table 9's counts are not
  recomputable from it.

## Open checks

- Whether the authors hold a 422-row dataset from which the 300-row sheet was taken.
- Whether the figures (Figures 1-5) are plotted from this sheet.
- No earlier version (thesis or preprint) by the same authors was searched for.
- The article's journal has not been asked what the supplementary file represents.

## Technical notes

- `numpy_legacy` is `np.random.RandomState` / `np.random.seed`. `randint(0, 7)` and `randint(0, 61)`
  each consume one 32-bit word per accepted draw with masked rejection (masks 7 and 63): the six blocks use
  342, 325, 338, 312, 337 and 314 words (1,968 in total).
  `random_sample` uses 2 words per double.
- `standard_normal` uses the polar method; the positions above count normals from the start of run B.
- A search over the legacy streams placed `Gender` at double 1548 of the uniform stream (word 3096) and
  the six blocks at word 0; the normal blocks of `SocialMediaUse` and `Age` were identified by
  `rngdetect`, and the other columns by regression on the stream.

- The generator-details table below lists `Age` as 294 of 294 because the kit claims only unclipped draws; `replay.py` also reproduces the 6 draws below 18 that the sheet holds at 18 (300 of 300). The kit's `SocialMediaUse` block is the same recipe as above.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Supplementary_file_1.xls [data], column 'SocialMediaUse' | `np.random.seed(42)`, then `np.random.normal(3.5, 0.7, 300)` | — | 0–299 | 300 of 300 |
| F1B2 | Supplementary_file_1.xls [data], column 'Age' | `np.random.seed(42)`, then `np.random.normal(22.5, 2.5, 1730)` | — | 1430–1729 | 294 of 294 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `supplementary_file_1_data.csv` | the `data` sheet of `Supplementary_file_1.xls`, transcribed at full stored precision |
| `replay.py` | regenerates all 3,900 cells with NumPy only; writes `compare.csv`; exits non-zero on any mismatch |
| `compare.csv` | published, generated (exact output) and diff for every cell |
| `checks.py` | recomputes the paper's tables and the sheet's internal structure; needs no generator |
| `requirements.txt` | `numpy`, `scipy` |
| `sources/` | the downloaded workbook, local reference only; not committed (see `.gitignore`) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "The author(s) declared that financial support was not received for this work and/or its publication."
