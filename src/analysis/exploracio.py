"""Reprodueix la mostra d’R i calcula els agregats públics de l’Exploració."""

import csv
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from fractions import Fraction
from statistics import mean, median


HOTELS = ("City Hotel", "Resort Hotel")
MONTHS = (
    "January", "February", "March", "April", "May", "June", "July",
    "August", "September", "October", "November", "December",
)
LEAD_BANDS = ("0–7", "8–30", "31–90", "91–180", "181+")
LONG_BANDS = ("181–270", "271–365", "366+")
ADR_SEGMENTS = ("Direct", "Online TA", "Offline TA/TO")
LONG_SEGMENTS = ("Groups", "Online TA")
SUMMER = (7, 8)
MIN_GROUP = 50
WEEK = timedelta(days=7)
ADR_BIN = 10
INTEGER_FIELDS = (
    "arrival_date_year", "arrival_date_day_of_month", "lead_time", "adults",
    "children", "babies", "stays_in_week_nights", "stays_in_weekend_nights",
    "is_canceled",
)
REQUIRED_FIELDS = {
    *INTEGER_FIELDS, "hotel", "arrival_date_month", "adr", "reservation_status", "market_segment",
}


@dataclass(frozen=True)
class Booking:
    hotel: str
    arrival: date
    lead_days: int
    adults: int
    children: int
    babies: int
    nights: int
    adr: Decimal
    canceled: int
    completed: bool
    segment: str


@dataclass(frozen=True)
class Rate:
    canceled: int
    total: int

    @property
    def percent(self):
        return Decimal(100) * self.canceled / self.total


@dataclass(frozen=True)
class Median:
    value: Decimal
    total: int


@dataclass(frozen=True)
class AdrSummary:
    value: Decimal
    p25: Decimal
    p75: Decimal
    total: int


@dataclass(frozen=True)
class LeadSummary:
    value: Decimal
    total: int
    over_90: int

    @property
    def percent(self):
        return Decimal(100) * self.over_90 / self.total


def read_bookings(path):
    bookings = []
    missing_children = 0
    original_columns = 0
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        original_columns = len(reader.fieldnames or ())
        missing_fields = REQUIRED_FIELDS.difference(reader.fieldnames or ())
        if missing_fields:
            raise ValueError(f"Falten columnes al CSV: {', '.join(sorted(missing_fields))}.")
        for row in reader:
            try:
                children_missing = row["children"] in {"", "NA"}
                if children_missing:
                    missing_children += 1
                    row["children"] = "0"
                values = {field: int(row[field]) for field in INTEGER_FIELDS}
                arrival = date(
                    values["arrival_date_year"], MONTHS.index(row["arrival_date_month"]) + 1,
                    values["arrival_date_day_of_month"],
                )
                adr = Decimal(row["adr"])
                status = row["reservation_status"]
                if (
                    row["hotel"] not in HOTELS
                    or not adr.is_finite()
                    or min(values.values()) < 0
                    or values["is_canceled"] not in (0, 1)
                    or status not in {"Check-Out", "Canceled", "No-Show"}
                    or values["is_canceled"] != int(status != "Check-Out")
                ):
                    raise ValueError("Hotel, imports, recomptes o estat fora del domini esperat.")
            except (TypeError, ValueError, ArithmeticError) as error:
                raise ValueError(f"CSV, fila {reader.line_num}: {error}") from error
            bookings.append(Booking(
                row["hotel"], arrival, values["lead_time"], values["adults"],
                values["children"], values["babies"],
                values["stays_in_week_nights"] + values["stays_in_weekend_nights"],
                adr, values["is_canceled"], status == "Check-Out",
                row["market_segment"].strip() or "Undefined",
            ))
    return bookings, missing_children, original_columns


def filtered_sample(bookings):
    adults = [row for row in bookings if row.adults < 5]
    occupancy = [
        row for row in adults if row.children < 5 and row.babies < 5
    ]
    valid_adr = [row for row in occupancy if 0 < row.adr < 1000]
    clean = [row for row in valid_adr if row.nights > 0 and row.adults + row.children + row.babies > 0]
    return clean, (len(adults), len(occupancy), len(valid_adr), len(clean))


def monday(day):
    return day - timedelta(days=day.weekday())


def medians(grouped_values):
    return {
        key: Median(Decimal(median(values)), len(values))
        for key, values in grouped_values.items()
    }


def lead_band(days):
    return LEAD_BANDS[bisect_left((7, 30, 90, 180), days)]


def cancellation_rates(bookings):
    totals = Counter()
    canceled = Counter()
    for row in bookings:
        band = lead_band(row.lead_days)
        for key in ((row.hotel, "total"), (row.hotel, band)):
            totals[key] += 1
            canceled[key] += row.canceled
    return {key: Rate(canceled[key], size) for key, size in totals.items()}


def quantile(ordered, proportion):
    position = (len(ordered) - 1) * proportion
    lower = int(position)
    return ordered[lower] + (position - lower) * (ordered[min(lower + 1, len(ordered) - 1)] - ordered[lower])


def weighted_median(values):
    ordered = sorted(values)
    middle = sum(weight for _, weight in ordered) / 2
    cumulative = Fraction(0)
    for index, (value, weight) in enumerate(ordered):
        cumulative += weight
        if cumulative > middle:
            return value
        if cumulative == middle:
            return (value + ordered[index + 1][0]) / 2
    raise ValueError("La mediana ponderada requereix estades amb pes positiu.")


def summer_adr(bookings, monthly):
    by_segment = defaultdict(list)
    for row in bookings:
        if row.completed and row.arrival.month in SUMMER:
            by_segment[row.arrival.year, row.arrival.month, row.hotel, row.segment].append(row.adr)

    summaries = {}
    for key, values in by_segment.items():
        ordered = sorted(values)
        summaries[key] = AdrSummary(
            median(ordered), quantile(ordered, Decimal(".25")),
            quantile(ordered, Decimal(".75")), len(ordered),
        )

    comparable = {}
    periods = sorted({(year, month) for year, month, _, _ in summaries})
    for year, month in periods:
        segments = sorted(
            segment for y, m, hotel, segment in by_segment
            if (y, m, hotel) == (year, month, HOTELS[0])
            and all(len(by_segment.get((year, month, h, segment), ())) >= MIN_GROUP for h in HOTELS)
        )
        combined = {
            segment: sum(len(by_segment[year, month, h, segment]) for h in HOTELS)
            for segment in segments
        }
        coverage = {}
        for hotel in HOTELS:
            weighted = []
            for segment in segments:
                values = by_segment[year, month, hotel, segment]
                weight = Fraction(combined[segment], len(values))
                weighted.extend((value, weight) for value in values)
            coverage[hotel] = {
                "count": len(weighted),
                "total": monthly[hotel, year, month].total,
                "observed": median(value for value, _ in weighted) if weighted else None,
                "weighted": weighted_median(weighted) if weighted else None,
            }
        comparable[year, month] = {
            "segments": segments, "reference_counts": combined, "hotels": coverage,
        }
    return summaries, comparable


def segment_rates(bookings):
    broad = defaultdict(Counter)
    long = defaultdict(Counter)
    for row in bookings:
        broad[row.segment, lead_band(row.lead_days), row.hotel][row.canceled] += 1
        if row.segment in LONG_SEGMENTS and row.lead_days >= 181:
            band = LONG_BANDS[bisect_left((270, 365), row.lead_days)]
            long[row.segment, band, row.hotel][row.canceled] += 1
    return tuple(
        {key: Rate(counts[1], sum(counts.values())) for key, counts in grouped.items()}
        for grouped in (broad, long)
    )


def standardized_cancellation(cells, threshold):
    absent = Rate(0, 0)
    groups = sorted(
        (segment, band) for segment, band, hotel in cells if hotel == HOTELS[0]
        and all(cells.get((segment, band, h), absent).total >= threshold for h in HOTELS)
    )
    combined = {key: sum(cells[(*key, hotel)].total for hotel in HOTELS) for key in groups}
    reference_total = sum(combined.values())
    weights = {key: Fraction(count, reference_total) for key, count in combined.items()}
    hotels = {}
    for hotel in HOTELS:
        included = [cells[(*key, hotel)] for key in groups]
        observed = Rate(sum(rate.canceled for rate in included), sum(rate.total for rate in included))
        total = sum(rate.total for (_, _, h), rate in cells.items() if h == hotel)
        adjusted = sum(weights[key] * Fraction(rate.canceled, rate.total)
                       for key, rate in zip(groups, included))
        hotels[hotel] = {
            "observed": observed, "total": total,
            "weighted": Decimal(100 * adjusted.numerator) / adjusted.denominator if groups else None,
        }
    return {"reference": combined, "total_reference": reference_total, "hotels": hotels}


def summer_lead(bookings):
    monthly = defaultdict(list)
    yearly = defaultdict(list)
    segmented = defaultdict(list)
    for row in bookings:
        year, month = row.arrival.year, row.arrival.month
        if row.adults != 2 or month not in SUMMER:
            continue
        children = row.children + row.babies > 0
        monthly[row.hotel, year, month, children].append(row.lead_days)
        yearly[row.hotel, year, children].append(row.lead_days)
        segmented[row.hotel, year, month, row.segment, children].append(row.lead_days)

    eligible = {
        key: values for key, values in segmented.items()
        if len(values) >= MIN_GROUP and len(segmented.get((*key[:-1], not key[-1]), ())) >= MIN_GROUP
    }
    return tuple(
        {key: LeadSummary(Decimal(median(values)), len(values), sum(day > 90 for day in values))
         for key, values in grouped.items()}
        for grouped in (monthly, yearly, eligible)
    )


def aggregate(path):
    original, missing_children, original_columns = read_bookings(path)
    sample, filter_counts = filtered_sample(original)
    first, last = min(row.arrival for row in original), max(row.arrival for row in original)
    first_week = monday(first)
    weeks = [first_week + i * WEEK for i in range((monday(last) - first_week).days // 7 + 1)]
    adr = [row.adr for row in sample]
    bins = Counter(int(value // ADR_BIN) * ADR_BIN for value in adr)
    weekly = Counter((row.hotel, monday(row.arrival)) for row in sample)
    daily = Counter(row.arrival for row in sample)
    peak_date, peak = daily.most_common(1)[0]
    monthly_adr = defaultdict(list)
    overall_adr = defaultdict(list)
    lead_by_children = defaultdict(list)
    for row in sample:
        year, month = row.arrival.year, row.arrival.month
        if row.completed:
            monthly_adr[row.hotel, year, month].append(row.adr)
            overall_adr[row.hotel].append(row.adr)
        if row.adults == 2:
            children = row.children + row.babies > 0
            lead_by_children[row.hotel, children, "total"].append(row.lead_days)
            if month in (7, 8):
                lead_by_children[row.hotel, children, "estiu"].append(row.lead_days)
                lead_by_children[row.hotel, children, month].append(row.lead_days)

    monthly_medians = medians(monthly_adr)
    adr_segments, adr_comparable = summer_adr(sample, monthly_medians)
    clean_rates, long_rates = segment_rates(sample)
    raw_rates, _ = segment_rates(original)
    monthly_lead, yearly_lead, segment_lead = summer_lead(sample)
    return {
        "original_total": len(original),
        "original_columns": original_columns,
        "original_hotels": Counter(row.hotel for row in original),
        "total": len(sample),
        "hotel_totals": Counter(row.hotel for row in sample),
        "missing_children": missing_children,
        "filter_counts": filter_counts,
        "first": first,
        "last": last,
        "complete_years": [
            year for year in range(first.year, last.year + 1)
            if first <= date(year, 1, 1) and date(year, 12, 31) <= last
        ],
        "adr_median": median(adr),
        "adr_mean": mean(adr),
        "adr_histogram": [(start, bins[start]) for start in range(0, max(bins) + ADR_BIN, ADR_BIN)],
        "weekly": {hotel: [(week, weekly[hotel, week]) for week in weeks] for hotel in HOTELS},
        "peak_date": peak_date,
        "peak": peak,
        "cancellations": cancellation_rates(sample),
        "original_cancellations": cancellation_rates(original),
        "monthly_adr": monthly_medians,
        "overall_adr": medians(overall_adr),
        "lead_by_children": medians(lead_by_children),
        "adr_segments": adr_segments,
        "adr_comparable": adr_comparable,
        "segment_rates": clean_rates,
        "long_rates": long_rates,
        "cancel_comparable": {
            name: {n: standardized_cancellation(rates, n) for n in (30, MIN_GROUP, 100)}
            for name, rates in (("Mostra filtrada", clean_rates), ("CSV original", raw_rates))
        },
        "monthly_lead": monthly_lead,
        "yearly_lead": yearly_lead,
        "segment_lead": segment_lead,
    }
