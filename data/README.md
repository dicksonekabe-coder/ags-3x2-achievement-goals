# Data

The participant data are **not shared** in this repository. They were collected
under an IRB-approved protocol (Ball State University, IRBNet #2261912-1) that
does not permit public release. Files in this folder are ignored by git.

To run the pipeline, place the analysis file here as `data/ags.dat`, or create a
synthetic stand-in with:

```bash
python scripts/00_make_synthetic_data.py   # writes data/synthetic_ags.dat
```

## Measures

- **3 × 2 Achievement Goal Questionnaire** (Elliot, Murayama, & Pekrun, 2011): 18 items, 1–7 scale, six subscales of three items each.
- **Cognitive Test Anxiety Scale** (Cassady, 2023): 25 items as administered, 1–4 scale. The final CTAS-2 has 24 items; the 25-item set is the version from which it was finalized (Cassady & Finch, 2015).
- **Cumulative GPA**: self-reported, 0–4.

## File layout: `ags.dat`

Free format (tab or space delimited), no header, missing values coded **-999**, 58 columns in this order:

| # | Name | Description |
|---|---|---|
| 1 | `cgpa` | Self-reported cumulative GPA |
| 2 | `ctam` | Cognitive test anxiety: mean of answered CTA items (1–4) |
| 3 | `plat` | Recruitment platform (1 = Prolific, 2 = SONA). See the note below. |
| 4 | `id` | Participant ID |
| 5–7 | `ta1`–`ta3` | Task-approach items |
| 8–10 | `tv1`–`tv3` | Task-avoidance items |
| 11–13 | `sa1`–`sa3` | Self-approach items |
| 14–16 | `sv1`–`sv3` | Self-avoidance items |
| 17–19 | `oa1`–`oa3` | Other-approach items |
| 20–22 | `ov1`–`ov3` | Other-avoidance items |
| 23–47 | `ca1`–`ca25` | Cognitive test anxiety items (already scored; no reverse coding needed) |
| 48–53 | `tap tav sap sav oap oav` | Subscale means (1–7) |
| 54–57 | `map mav pap pav` | 2 × 2 composites: mastery-approach = (tap + sap)/2, mastery-avoidance = (tav + sav)/2, performance-approach = oap, performance-avoidance = oav |
| 58 | `elev` | Overall goal endorsement: mean of the six subscales |

**Platform note:** checks of the raw Qualtrics exports showed that the SONA file
duplicated rows from the Prolific file, so `plat` may not identify the true
recruitment source. Analyses that rely on `plat` (measurement invariance by
platform) should be treated as provisional until platform records are confirmed.
