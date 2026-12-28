# personality-model-checks

A model reads 30 days of someone's phone use and says how extraverted they are. In the sample it was built on, its scores
correlate with a questionnaire at about 0.35. Would I trust it with the next person?

[Stachl et al. (2020)](https://doi.org/10.1073/pnas.1920484117) built such models from three data collections and published the
data, so this can be checked. I wanted to know if the models work on a collection they've never seen, if they make different errors
for women and men, and if the questionnaire itself causes the difference.

## Results

- **New collection:** trained on two collections, the random forest predicts the third as well as a model that has seen it.
  I expected a loss of 0.05 in the correlation. It was 0.01 (95% interval −0.02 to 0.03).
- **Women and men:** for extraversion the correlation is about the same (0.38 and 0.32), but women are placed 0.18 SD too low compared with
  men. For emotional stability, which the model can't predict, they are placed 0.45 SD too high.
- **Questionnaire:** 9 of the 300 items work differently for women and men with the same latent score. Treating them separately hardly changes
  these gaps.

So a correlation for each group isn't enough. The mean error of each group has to be reported with it. The method and the limits are in
[REPORT.md](REPORT.md).

## Running it

```
pip install -r requirements.txt pytest
python -m pytest -q tests
python fetch_data.py         # 3 MB from osf.io/kqjhr
python prepare.py
python items.py              # partial credit model and DIF, about a minute
python predict.py pool       # the three fits take 2 to 20 minutes each on a laptop
python predict.py unseen
python predict.py mixed
python analyze.py            # writes results/tables.md
```

The data are about real people. The original files, and everything here that has one row per person, stay out of this repository. The
commands above bring them back.

## Files

- [REPORT.md](REPORT.md) ([PDF](REPORT.pdf)): one page with the method, the results and the limits
- [docs/design.md](docs/design.md): the plan and five predictions from before the first fit, and what I changed afterwards
- [models.py](models.py), [predict.py](predict.py): the two models and the three ways of splitting the people
- [items.py](items.py): partial credit model and test for differential item functioning
- [results/tables.md](results/tables.md), [results/items.csv](results/items.csv): all numbers in the report

[MIT licence](LICENSE) for the code. The data belong to Stachl et al. (2020), [osf.io/kqjhr](https://osf.io/kqjhr/), CC BY 4.0.
