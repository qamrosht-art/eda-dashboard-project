"""Run python -m unittest -v to check the original dataset and dashboard."""
import unittest
import matplotlib.pyplot as plt
from filters import clean, read_raw, select
from charts import plot, TITLES


class TestDashboard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = clean(read_raw())

    def subset(self, **kwargs):
        d = self.data
        options = dict(dates=(d.Date.min(), d.Date.max()), season="All seasons",
                       temps=(d.Temp.min(), d.Temp.max()), days=[], query="", status="All hours")
        options.update(kwargs)
        return select(d, **options)

    def test_default(self):
        d = self.subset()
        self.assertEqual((len(d), d.Rentals.sum()), (8760, 6172314))
        self.assertTrue(d.Time.is_unique)
        self.assertEqual(len(self.subset(status="Open")), 8465)

    def test_filters(self):
        first = self.data.Date.min()
        self.assertEqual(len(self.subset(dates=(first, first))), 24)
        self.assertEqual(len(self.subset(temps=(10, 20))), 2286)
        self.assertEqual(len(self.subset(days=["Mon", "Tue"])), 2496)
        self.assertEqual(len(self.subset(season="Summer", query="evening")), 552)
        self.assertEqual(len(self.subset(query="RAIN", status="Open")), 516)
        self.assertTrue(self.subset(query="unknown").empty)

    def test_plots(self):
        for frame in (self.data, self.data.head(1), self.subset(status="Closed")):
            for index, title in enumerate(TITLES):
                with self.subTest(title=title, rows=len(frame)):
                    fig = plot(index, frame)
                    fig.canvas.draw()
                    self.assertEqual(fig.axes[0].get_title(loc="left"), title)
                    plt.close(fig)
