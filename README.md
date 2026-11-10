# Train disruptions

Predict whether a Dutch train disruption lasts longer than 60 minutes.

The model is a logistic regression trained on the 2025 disruptions in
`data/raw/disruptions-2025.csv`. It uses the hour and day of the week a
disruption starts, whether it starts in rush hour, how many stations it
affects, and its cause group. It trains on the earliest 80% of disruptions,
tests on the latest 20%, and reports its accuracy next to a majority-class
baseline.

This is the practice project of the Xebia Academy training
**AI-Assisted Coding**.

## Set up

You need git, [uv](https://docs.astral.sh/uv/getting-started/installation/)
and [Claude Code](https://code.claude.com/docs/en/setup).

```sh
git clone https://github.com/cihanyatbaz7/ai-assisted-coding
cd ai-assisted-coding
uv sync
uv run python scripts/check_setup.py
```

The last command checks your laptop and says whether everything works.

## Run

```sh
uv run python -m disruptions.model
```

This prints the number of train and test rows, the baseline accuracy and the
test accuracy.

## Test

```sh
uv run pytest
```

## Credits

Data: [Rijden de Treinen](https://www.rijdendetreinen.nl/en/open-data/disruptions),
licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
