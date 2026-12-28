# Does a personality score from a phone hold up outside its own sample?

Mohamed G. Elbayoumi, 27 December 2026. [github.com/Mhmd-Gamal/personality-model-checks](https://github.com/Mhmd-Gamal/personality-model-checks)

## Question

[Stachl et al. (2020, PNAS)](https://doi.org/10.1073/pnas.1920484117) predicted Big Five scores from 30 days of smartphone behaviour. They pooled three data
collections from 2014 to 2018, tested the models inside this pool and published the data. Before someone uses such a score on new
people, I'd want to know three things. Does it work on a data collection the model has never seen? Does it make different errors for women
and men? And if it does, is that the model, or do some questionnaire items work differently for the two groups?

## Method

**Data.** 624 people (377 women, 243 men, 4 not stated) with 1,821 behaviour features, from [osf.io/kqjhr](https://osf.io/kqjhr/) (CC BY 4.0). The targets are
the five factor scores from a 300-item questionnaire. Gender was not a predictor in the paper and isn't one here.

**Models.** Random forest and elastic net, as in the paper, but with fixed forest settings instead of 80 random draws in nested cross-validation.

**Unseen study.** Train on two collections and predict the third. For comparison, the same people are predicted by models trained on equally many people
from all three collections (*mixed*). Both correlations are computed inside one collection, so the only difference is whether the model has seen people from it.

**Bias.** From ten-fold predictions in the pool: the correlation and the mean error for women and for men, and Cleary's regression test.

**Items.** A partial credit model per factor, then a test of each item for differential functioning (DIF): do women and men with the same latent score answer it
differently? The gap in the errors is computed again with separate parameters for the flagged items.

The design and five predictions were written before any model was fitted. Intervals are 95% bootstrap intervals over people.

## Results

**The forest comes close to the published numbers.** The median correlation over the folds is 0.25 for openness (paper: 0.29), 0.33 for conscientiousness (0.31), 0.33 for
extraversion (0.37) and 0.05 for agreeableness (0.05). The elastic net is weaker here (0.13, 0.17, 0.26 and 0).

**It holds up on a collection it has never seen.** I expected a loss of at least 0.05. The forest lost 0.01 on average (−0.02 to 0.03, without agreeableness, which neither
version predicts). For extraversion the correlations on the unseen collections were 0.30, 0.34 and 0.37, against 0.31, 0.33 and 0.34 for the mixed models.

**It ranks women and men about equally well and still misplaces them.** Extraversion is the clearest case. The correlation is 0.38 for women and 0.32 for men. But women report
more extraversion than men, and the prediction doesn't show it.

| Forest, in SD of the self-report | Women minus men, self-report | Women minus men, prediction | Gap in the error | r women / men |
| --- | --- | --- | --- | --- |
| Openness | +0.21 | +0.05 | −0.16 [−0.32, 0.00] | 0.22 / 0.31 |
| Conscientiousness | +0.11 | +0.05 | −0.06 [−0.22, 0.10] | 0.28 / 0.32 |
| Extraversion | +0.17 | −0.02 | −0.18 [−0.34, −0.04] | 0.38 / 0.32 |
| Agreeableness | +0.12 | +0.02 | −0.10 [−0.26, 0.06] | 0.05 / 0.04 |
| Emotional stability | −0.56 | −0.11 | +0.45 [0.29, 0.61] | 0.05 / 0.00 |

Emotional stability has the largest gap. The model can't predict it, so it gives almost everybody the average. Compared with men, women then look 0.45 SD more stable than they say they are. The
elastic net has the same gaps for extraversion (−0.19) and emotional stability (+0.54).

**The questionnaire doesn't explain the gap.** 9 of the 300 items are flagged for DIF. With separate parameters for them, the extraversion gap goes from −0.16 to −0.15 and the one for emotional stability from
0.48 to 0.49 (both on the latent score).

## Predictions

| Prediction | Outcome |
| --- | --- |
| O, C and E reach r = 0.2 to 0.4 in the pool, A stays below 0.1 | Right for the forest. The elastic net only gets there for E |
| r falls by 0.05 or more on an unseen study | Wrong. No measurable loss |
| r is about the same within women and within men | Right. All ten intervals of the difference include zero |
| The mean error differs by gender for E and ES | Right for both models |
| Fewer than 10% of the items are flagged, and they hardly change the gap | Right. 3% of the items. The gap for E changes by 11%, the one for ES by 1% |

## Limits

- **The three collections are close relatives.** One research group, one app, one questionnaire, one country. A new country or a new phone generation is a harder test.
- **The self-report is the yardstick, not the truth.** The gap says that the model and the questionnaire disagree more for one group. It can't say which of them is closer to how people live.
- **DIF finds items that stand out from the others.** If all 60 items of a factor were shifted for women, this test wouldn't see it.
- **The gap for openness depends on the scoring.** It is −0.16 with the published score and −0.31 when all 60 items count equally.
- **The interval for extraversion is wide,** and ten gaps were tested. Only the gap for emotional stability would survive a strict correction.
- The intervals cover the people, not the choice of the training people. The models are tuned less than in the paper.

## What follows

A correlation, even one per group, hides this kind of error. An external check should report the mean error of each group next to it. The next step is a yardstick outside the questionnaire,
such as a later life outcome or a daily diary. It would show whether the model or the self-report is wrong about women and men.
