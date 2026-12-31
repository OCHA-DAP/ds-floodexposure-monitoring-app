import unittest
from unittest.mock import patch

import pandas as pd

from utils import chart_utils, data_utils


@patch.multiple(data_utils, CUR_YEAR=2024, ROLLING_WINDOW=1)
@patch.multiple(chart_utils, CUR_YEAR=2024, ROLLING_WINDOW=1)
class TestTimeseries(unittest.TestCase):
    def test_latest_date_matches_marker(self):
        for day in ("02-28", "02-29", "03-01", "12-13", "12-31"):
            with self.subTest(day=day):
                latest = f"2024-{day}"
                frame = pd.DataFrame(
                    {"valid_date": ["2023-01-01", latest], "sum": [4000, 8000]}
                )
                processed, seasonal, _ = data_utils.process_flood_data(frame)
                fig = chart_utils.create_timeseries_plot(
                    seasonal, processed, []
                )
                trace = next(t for t in fig.data if t.name == "2024")
                point = pd.Timestamp(trace.x[0])
                marker = pd.to_datetime(fig.layout.shapes[0].x0, unit="ms")
                self.assertEqual(point.strftime("%m-%d"), day)
                self.assertEqual(point, marker)
                self.assertIn(latest, fig.layout.annotations[0].text)

    def test_medians_and_peaks_use_calendar_days(self):
        frame = pd.DataFrame(
            {
                "valid_date": [
                    "2020-02-29",
                    "2020-03-01",
                    "2023-03-01",
                    "2023-03-02",
                    "2024-03-01",
                ],
                "sum": [1, 2, 4, 8, 16],
            }
        )
        _, seasonal, peaks = data_utils.process_flood_data(frame)
        medians = seasonal.set_index(seasonal.eff_date.dt.strftime("%m-%d"))
        self.assertEqual(
            medians.roll1.to_dict(), {"02-29": 1, "03-01": 3, "03-02": 8}
        )
        self.assertEqual(peaks.set_index("date").loc[2023, "roll1"], 4)
