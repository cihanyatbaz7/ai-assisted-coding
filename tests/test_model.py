import pandas as pd

from disruptions.model import chronological_split, make_target


def test_make_target_marks_long_disruptions():
    df = pd.DataFrame({"duration_minutes": [10, 45, 90, 300]})
    assert make_target(df).tolist() == [0, 0, 1, 1]


def test_chronological_split_trains_on_the_earliest_rows():
    df = pd.DataFrame(
        {
            "start_time": pd.to_datetime(
                [
                    "2025-03-01 08:00:00",
                    "2025-01-01 08:00:00",
                    "2025-05-01 08:00:00",
                    "2025-02-01 08:00:00",
                    "2025-04-01 08:00:00",
                ]
            )
        }
    )

    train, test = chronological_split(df, test_size=0.2)

    assert len(train) == 4
    assert len(test) == 1
    assert train["start_time"].max() < test["start_time"].min()
