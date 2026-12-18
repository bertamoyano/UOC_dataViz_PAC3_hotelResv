import csv
import unittest
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

from content.exploracio import euros
from src.analysis.exploracio import HOTELS, LEAD_BANDS, aggregate, lead_band, weighted_median


ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "inputs" / "hotel_bookings.csv"
CITY, RESORT = HOTELS


class ExplorationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = aggregate(CSV_PATH)

    def test_guided_figures(self):
        data = self.data
        with CSV_PATH.open(encoding="utf-8-sig", newline="") as file:
            self.assertEqual(len(next(csv.reader(file))), 32)
        self.assertEqual(data["original_total"], 119390)
        self.assertEqual(data["missing_children"], 4)
        self.assertEqual(data["filter_counts"], (119374, 119371, 117426, 117395))
        self.assertEqual([data["cancellations"][hotel, "total"].total for hotel in HOTELS], [78089, 39306])
        self.assertEqual([round(data["cancellations"][hotel, "total"].percent, 1) for hotel in HOTELS],
                         [Decimal("42.2"), Decimal("28.1")])
        self.assertEqual(sum(sum(n for _, n in series) for series in data["weekly"].values()), 117395)
        self.assertEqual(sum(n for _, n in data["adr_histogram"]), 117395)
        self.assertEqual((data["adr_median"], round(data["adr_mean"], 2)), (95, Decimal("103.50")))
        self.assertEqual((data["peak_date"].isoformat(), data["peak"]), ("2015-12-05", 439))
        self.assertEqual((data["first"].isoformat(), data["last"].isoformat()), ("2015-07-01", "2017-08-31"))
        self.assertEqual(data["complete_years"], [2016])

    def test_seasonal_adr_uses_individual_rates_and_exact_rounding(self):
        data = self.data
        monthly = data["monthly_adr"]
        self.assertEqual([monthly[hotel, 2016, month].value for month in (7, 8) for hotel in HOTELS],
                         [Decimal("111"), Decimal("155.65"), Decimal("115.68"), Decimal("194")])
        for year in (2015, 2016, 2017):
            for month in (7, 8):
                self.assertGreater(monthly[RESORT, year, month].value, monthly[CITY, year, month].value)
        adr = data["adr_comparable"]
        for month, observed, adjusted in ((7, "42.97", "45.70"), (8, "77.925", "80.94")):
            city, resort = (adr[2016, month]["hotels"][hotel] for hotel in HOTELS)
            self.assertEqual(resort["observed"] - city["observed"], Decimal(observed))
            self.assertEqual(resort["weighted"] - city["weighted"], Decimal(adjusted))
        self.assertEqual(euros(Decimal("77.925")), "77,92\u00a0€")
        july_2015 = adr[2015, 7]
        self.assertEqual(july_2015["segments"], ["Offline TA/TO"])
        self.assertEqual(sum(hotel["count"] for hotel in july_2015["hotels"].values()), 465)
        self.assertEqual(weighted_median([(Decimal(10), Fraction(2, 3)), (Decimal(20), Fraction(2, 3))]), 15)

    def test_cancellation_tranches_and_common_weights(self):
        self.assertEqual([lead_band(x) for x in (0, 7, 8, 30, 31, 90, 91, 180, 181)],
                         [LEAD_BANDS[i] for i in (0, 0, 1, 1, 2, 2, 3, 3, 4)])
        expected = {"Mostra filtrada": (24, 23, 23), "CSV original": (26, 25, 24)}
        for sample, results in self.data["cancel_comparable"].items():
            for (limit, result), cell_count in zip(results.items(), expected[sample]):
                hotels = result["hotels"]
                self.assertEqual(len(result["reference"]), cell_count)
                self.assertEqual(sum(result["reference"].values()), result["total_reference"])
                self.assertEqual(sum(hotels[hotel]["observed"].total for hotel in HOTELS),
                                 result["total_reference"])
                if limit == 50:
                    self.assertEqual(round(hotels[CITY]["weighted"] - hotels[RESORT]["weighted"], 1), Decimal("10.3"))
        rates = self.data["segment_rates"]
        self.assertGreater(rates["Groups", "181+", CITY].percent, rates["Groups", "181+", RESORT].percent)
        self.assertLess(rates["Online TA", "181+", CITY].percent, rates["Online TA", "181+", RESORT].percent)
        long = self.data["long_rates"]
        self.assertEqual([long["Online TA", "366+", hotel].total for hotel in HOTELS], [7, 9])

    def test_lead_time_compares_stays_booked_more_than_90_days_ahead(self):
        years = self.data["yearly_lead"]
        for hotel, differences in ((CITY, (-132, -38, 0)), (RESORT, (-2, Decimal("6.5"), 27))):
            self.assertEqual(tuple(years[hotel, year, True].value - years[hotel, year, False].value
                                   for year in (2015, 2016, 2017)), differences)
        monthly = self.data["monthly_lead"][RESORT, 2017, 8, True]
        self.assertEqual((monthly.total, monthly.over_90), (370, 232))
        segments = self.data["segment_lead"]
        self.assertEqual(len(segments), 42)
        self.assertTrue(all(stat.total >= 50 for stat in segments.values()))
