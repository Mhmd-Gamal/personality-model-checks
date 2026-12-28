## Reproduction (median r over folds)

| Factor | Paper, forest | Here, forest | Here, elastic net |
| --- | --- | --- | --- |
| Openness | 0.29 | 0.25 | 0.13 |
| Conscientiousness | 0.31 | 0.33 | 0.17 |
| Extraversion | 0.37 | 0.33 | 0.26 |
| Agreeableness | 0.05 | 0.05 | 0.00 |
| Emotional stability | not predicted | 0.09 | 0.00 |

## Transfer (r inside the study: mixed / unseen)

| Model | Factor | Study 1 | Study 2 | Study 3 |
| --- | --- | --- | --- | --- |
| forest | Openness | 0.18 / 0.19 | 0.25 / 0.19 | 0.24 / 0.27 |
| forest | Conscientiousness | 0.15 / 0.09 | 0.35 / 0.27 | 0.24 / 0.18 |
| forest | Extraversion | 0.31 / 0.30 | 0.33 / 0.34 | 0.34 / 0.37 |
| forest | Agreeableness | -0.06 / 0.09 | -0.00 / 0.07 | 0.09 / 0.05 |
| forest | Emotional stability | 0.03 / 0.04 | 0.19 / 0.18 | 0.05 / 0.15 |
| elastic net | Openness | 0.14 / 0.18 | 0.12 / 0.04 | 0.16 / 0.16 |
| elastic net | Conscientiousness | 0.03 / 0.14 | 0.11 / 0.14 | 0.11 / 0.08 |
| elastic net | Extraversion | 0.25 / 0.25 | 0.17 / 0.26 | 0.19 / 0.26 |
| elastic net | Agreeableness | -0.01 / 0.00 | 0.02 / -0.06 | 0.02 / 0.00 |
| elastic net | Emotional stability | -0.09 / 0.00 | 0.08 / 0.00 | 0.00 / 0.00 |

| Model | Average over | Loss in r on an unseen study | Cells with a loss |
| --- | --- | --- | --- |
| forest | all five factors | -0.01 [-0.03, 0.02] | 7 of 15 |
| forest | without agreeableness | 0.01 [-0.02, 0.03] | 6 of 12 |
| elastic net | all five factors | -0.01 [-0.04, 0.02] | 6 of 15 |
| elastic net | without agreeableness | -0.02 [-0.05, 0.01] | 4 of 12 |

## Bias by gender (SD units of the self-report)

| Model | Factor | r women / men | Difference | Women minus men, self-report | Same, prediction | Gap in the error | Cleary test, p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| forest | Openness | 0.22 / 0.31 | [-0.22, 0.06] | +0.21 | +0.05 | -0.16 [-0.32, -0.00] | 0.1036 |
| forest | Conscientiousness | 0.28 / 0.32 | [-0.18, 0.12] | +0.11 | +0.05 | -0.06 [-0.22, 0.10] | 0.6697 |
| forest | Extraversion | 0.38 / 0.32 | [-0.08, 0.19] | +0.17 | -0.02 | -0.18 [-0.34, -0.04] | 0.0466 |
| forest | Agreeableness | 0.05 / 0.04 | [-0.14, 0.18] | +0.12 | +0.02 | -0.10 [-0.26, 0.06] | 0.3955 |
| forest | Emotional stability | 0.05 / -0.00 | [-0.11, 0.21] | -0.56 | -0.11 | +0.45 [0.29, 0.61] | 0.0000 |
| elastic net | Openness | 0.09 / 0.13 | [-0.24, 0.13] | +0.21 | +0.05 | -0.17 [-0.33, -0.01] | 0.0767 |
| elastic net | Conscientiousness | 0.17 / 0.10 | [-0.07, 0.22] | +0.11 | +0.04 | -0.07 [-0.24, 0.09] | 0.4718 |
| elastic net | Extraversion | 0.27 / 0.23 | [-0.13, 0.20] | +0.17 | -0.03 | -0.19 [-0.35, -0.03] | 0.0412 |
| elastic net | Agreeableness | -0.08 / 0.03 | [-0.25, 0.01] | +0.12 | +0.00 | -0.12 [-0.27, 0.05] | 0.2337 |
| elastic net | Emotional stability | 0.01 / -0.05 | [-0.06, 0.18] | -0.56 | -0.01 | +0.54 [0.38, 0.71] | 0.0000 |

## Source of the bias

| Model | Factor | Flagged items of 60 | Gap in the error, all items alike | Gap, flagged items separate |
| --- | --- | --- | --- | --- |
| forest | Openness | 3 | -0.31 [-0.46, -0.16] | -0.32 [-0.47, -0.17] |
| forest | Conscientiousness | 1 | -0.04 [-0.20, 0.13] | -0.05 [-0.22, 0.12] |
| forest | Extraversion | 1 | -0.16 [-0.32, -0.01] | -0.15 [-0.30, 0.01] |
| forest | Agreeableness | 1 | -0.10 [-0.26, 0.06] | -0.09 [-0.25, 0.07] |
| forest | Emotional stability | 3 | +0.48 [0.31, 0.64] | +0.49 [0.32, 0.65] |
| elastic net | Openness | 3 | -0.31 [-0.46, -0.15] | -0.32 [-0.48, -0.16] |
| elastic net | Conscientiousness | 1 | -0.05 [-0.23, 0.12] | -0.07 [-0.24, 0.10] |
| elastic net | Extraversion | 1 | -0.17 [-0.32, -0.01] | -0.15 [-0.31, 0.01] |
| elastic net | Agreeableness | 1 | -0.12 [-0.29, 0.04] | -0.11 [-0.28, 0.05] |
| elastic net | Emotional stability | 3 | +0.58 [0.42, 0.74] | +0.58 [0.42, 0.75] |
