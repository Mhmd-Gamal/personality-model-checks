# Design

Written before any model was fitted. Changes made afterwards are listed at the end.

## Question

Stachl et al. (2020, PNAS) predicted Big Five scores from smartphone behaviour. They pooled three data collections (2014 to
2018) and tested the models with cross-validation inside the pool. Their data are open. Three questions are left for
someone who wants to use such a score:

1. **Transfer.** Does a model still work on a data collection it has never seen?
2. **Bias.** Does it make different errors for women and men? Gender was not a predictor in the paper, and it isn't here.
3. **Source of the bias.** If there is a gap, does it come from the model, or do some questionnaire items work differently
   for women and men, so that the target itself is not comparable?

## Data

From [osf.io/kqjhr](https://osf.io/kqjhr/) (CC BY 4.0): the modelling table `clusterdata.RDS`, the self-reports `OCEAN.csv`, the
answers to the 300 items `Items.csv`, and `features.RDS` to recover which study a person was in. The targets are the five factors.

## Models

The two model families of the paper: random forest and elastic net, with the paper's imputation (twice the maximum for the
forest, the median for the elastic net), fitted inside the training folds only. The paper tuned with 80 random draws in nested
cross-validation. That is too much for a laptop, so the forest has fixed settings (300 trees, a tenth of the features per
split, at least 5 people per leaf), and only the penalty of the elastic net is tuned. If step 0 doesn't come close to the
published numbers, the rest means little.

## Steps

0. **Reproduction.** Ten-fold cross-validation in the pool, repeated twice. Compared with the published correlations.
1. **Transfer.** For each study: train on the other two, predict this one (*unseen study*). For comparison, the same people are
   predicted by models trained on equally many people drawn from all three studies, never the person predicted (*mixed*). Both
   correlations are computed inside the study, so differences between the studies can't help. The training size is the same, so what
   differs is whether the model has seen people from this collection.
2. **Bias.** On the predictions from step 0: the correlation within women and within men, the mean error for each, and the
   regression test of predictive bias (Cleary, 1968): self-report on prediction, gender and their product.
3. **Items.** A partial credit model for the 60 items of each factor gives a latent score. Each item is tested for differential item
   functioning with ordinal logistic regression: answer on latent score, then with gender and their product added. An item is
   flagged if the test is significant after Bonferroni correction and McFadden's R² rises by at least 0.02. The latent score is then
   estimated again with separate item parameters for women and men on the flagged items, and the gap in the errors is computed
   again with this score as the target.

Intervals are 95% bootstrap intervals over people. Four people did not state their gender and are left out of steps 2 and 3.

## Predictions

1. Openness, conscientiousness and extraversion reach r between 0.2 and 0.4 in the pool. Agreeableness stays below 0.1.
2. The correlation is lower for an unseen study than for the mixed model, by 0.05 or more on average.
3. The correlation is about the same within women and within men. No interval of the difference excludes zero.
4. The mean error differs by gender for extraversion and emotional stability, the two factors for which the paper reports gender
   differences. The model pulls both groups to the common mean.
5. Fewer than 10% of the items are flagged, and separate parameters for them change the gap in the errors by less than a fifth.

What would change my mind: if the gap in prediction 4 shrinks by half or more in step 3, the questionnaire is the main
source and not the model.

## Changes after the fits

- The study of each person is in `OCEAN.csv`, so `features.RDS` wasn't needed.
- The elastic net sometimes predicts the same value for everybody. Such a prediction ranks no one, so it counts as r = 0.
- Predictions from different folds were first pooled as they were. The training mean of a fold is slightly too high when its test people score low, which
  pushes weak correlations below zero (agreeableness came out at −0.16 within women). Now the training mean is subtracted from each prediction. This changed
  the average loss of the forest on an unseen study from −0.02 to −0.01 (without agreeableness from 0.00 to 0.01).
- The gap for openness was larger with the latent score than with the published one. I compared both with a plain sum score: the sum agrees with the latent
  score, so the published factor score must weight the facets differently. The two facets with the largest gender difference (feelings, aesthetics) count less in it.
