"""Contingut català de l’Exploració, a partir d’una única anàlisi del CSV."""

from datetime import timedelta
from decimal import Decimal
from html import escape

from src.analysis.exploracio import (
    ADR_BIN, ADR_SEGMENTS, HOTELS, LEAD_BANDS, LONG_BANDS, LONG_SEGMENTS, MIN_GROUP, SUMMER, Rate,
)
from src.presentation.grafics import CITY_COLOR, PALE_GREEN, RESORT_COLOR, details, figure, series, table


CITY, RESORT = HOTELS
HOTEL_NAMES = {CITY: "Hotel urbà", RESORT: "Complex turístic"}
HOTEL_COLORS = {CITY: CITY_COLOR, RESORT: RESORT_COLOR}
BIG_IDEA_FINAL = "La diferència de cancel·lació entre els dos hotels varia segons l'antelació i el segment comercial, fins al punt que, en el tram de 181 dies o més, la taxa és més alta a l'hotel urbà en grups i al complex turístic en agències en línia."
MONTHS = (
    "gener", "febrer", "març", "abril", "maig", "juny",
    "juliol", "agost", "setembre", "octubre", "novembre", "desembre",
)
MONTHS_SHORT = ("Gen.", "Febr.", "Març", "Abr.", "Maig", "Juny", "Jul.", "Ag.", "Set.", "Oct.", "Nov.", "Des.")
FAMILY_GROUPS = {True: "Amb menors", False: "Sense menors"}
SEGMENTS = {
    "Direct": "Directe", "Online TA": "Agència en línia", "Offline TA/TO": "Agència presencial o operador",
    "Groups": "Grups", "Corporate": "Empreses", "Complementary": "Cortesia",
    "Aviation": "Aviació", "Undefined": "Sense classificar",
}
WEEK_END = timedelta(days=6)

QUESTIONS = (
    ("En quins mesos el complex turístic supera l’hotel urbà en tarifa diària? El patró es repeteix entre anys?",
     "Esperava que, entre estades completades, el complex tingués una tarifa diària mediana més alta a l’estiu i més baixa bona part de la resta de l’any."),
    ("La bretxa de cancel·lació entre els hotels es manté si comparem reserves amb una antelació similar?",
     "Esperava que la bretxa es reduís quan comparés els hotels dins del mateix tram d’antelació."),
    ("Les reserves de dos adults amb menors es fan amb més antelació que les de dos adults sense menors?",
     "Esperava més antelació en les reserves amb menors, sobretot al complex turístic i a l’estiu."),
)


def number(value, digits=0):
    return f"{value:,.{digits}f}".translate(str.maketrans(",.", ".,"))


def euros(value, digits=2):
    return f"{number(value, digits)}\u00a0€"


def percent(value, digits=1):
    return f"{number(value, digits)} %"


def days(value):
    return f"{number(value, int(value % 1 != 0))} dies"


def date_text(day):
    month = MONTHS[day.month - 1]
    preposition = "d’" if month.startswith(("a", "o")) else "de "
    return f"{day.day} {preposition}{month} de {day.year}"


def month_text(year, month):
    return f"{MONTHS[month - 1].capitalize()} de {year}"


def gap(rates, band):
    return rates[CITY, band].percent - rates[RESORT, band].percent


def rate_cell(rate):
    if rate.total == 0:
        return "— (0 reserves)"
    return f"{percent(rate.percent)} ({number(rate.canceled)} de {number(rate.total)})"


def median_cell(stat, unit):
    return f'{unit(stat.value)} <span class="recompte">({number(stat.total)})</span>'


def preparation(data):
    figures = (
        (data["original_total"], "Reserves originals"),
        (data["total"], "Reserves filtrades"),
        (len(data["original_hotels"]), "Hotels"),
    )
    sample = "".join(f"<div><dt>{label}</dt><dd>{number(value)}</dd></div>" for value, label in figures)
    rules = (
        "Conservar les reserves amb menys de cinc adults.",
        f"Assignar zero als {number(data['missing_children'])} valors absents del nombre d’infants. "
        "Conservar les reserves amb menys de cinc infants i menys de cinc nadons, comptats per separat.",
        "Conservar tarifes estrictament superiors a 0 € i inferiors a 1.000 €.",
        "Conservar les reserves amb almenys una persona i almenys una nit.",
    )
    filters = "".join(
        f"<li>{rule} <strong>{number(count)} reserves.</strong></li>"
        for rule, count in zip(rules, data["filter_counts"])
    )
    method = (
        '<p>La neteja reprodueix els filtres del guió d’R. '
        f'La data correspon a l’arribada prevista, del {date_text(data["first"])} '
        f'al {date_text(data["last"])}. Una fila representa una reserva.</p>'
        f'<ol class="filtres">{filters}</ol>'
        '<p>Consulta també <a href="../metode/index.html#fonts-i-preparacio">el mètode i la procedència de les dades</a>.</p>'
    )
    return f'<dl class="fitxa-mostres">{sample}</dl>{details("Preparació de les dades", method)}'


def adr_histogram(data):
    points = []
    rows = []
    for start, count in data["adr_histogram"]:
        end = start + ADR_BIN
        interval = f"De {euros(start, 0)} a menys de {euros(end, 0)}"
        points.append((start + ADR_BIN / 2, count, f"{interval}<br>{number(count)} reserves"))
        rows.append((interval, number(count)))
    references = ((data["adr_median"], "Mediana", CITY_COLOR, "dash", 0),
                  (data["adr_mean"], "Mitjana", RESORT_COLOR, "solid", 2))
    shapes = []
    notes = []
    for value, label, color, dash, digits in references:
        shapes.append({
            "type": "line", "xref": "x", "yref": "paper", "x0": float(value), "x1": float(value),
            "y0": 0, "y1": 1, "line": {"color": color, "dash": dash, "width": 2},
        })
        align_left = label == "Mediana"
        notes.append({
            "x": float(value), "y": 1, "yref": "paper", "showarrow": False,
            "text": f"{label}<br>{euros(value, digits)}",
            "xanchor": "right" if align_left else "left", "yanchor": "bottom",
            "xshift": -6 if align_left else 6, "font": {"color": color},
        })
    return figure(
        "distribucio-adr", "Distribució de la tarifa diària",
        f"Recreació de l’histograma d’R amb les {number(data['total'])} reserves filtrades, "
        "incloses les cancel·lades, en intervals de 10 €. La cua de tarifes altes eleva "
        f"la mitjana fins a {euros(data['adr_mean'])}, per sobre de la mediana de "
        f"{euros(data['adr_median'], 0)}. Per això fem servir la mediana per descriure una reserva típica.",
        [series("Reserves", points, PALE_GREEN, width=ADR_BIN, marker={"color": PALE_GREEN, "line": {"width": 0.6, "color": CITY_COLOR}})],
        table("Freqüències de l’ADR", ("Interval", "Reserves"), rows),
        xaxis={"title": {"text": "Tarifa diària (€)"}, "range": [0, data["adr_histogram"][-1][0] + ADR_BIN]},
        yaxis={"title": {"text": "Nombre de reserves"}, "tickformat": ",d"},
        annotations=notes, shapes=shapes, showlegend=False,
    )


def weekly_arrivals(data):
    def week_label(week):
        return f"Del {date_text(week)} al {date_text(week + WEEK_END)}"

    weeks = [week for week, _ in data["weekly"][CITY]]
    traces = []
    for hotel in HOTELS:
        traces.append(series(
            HOTEL_NAMES[hotel], [
                (week.isoformat(), count, f"{HOTEL_NAMES[hotel]}<br>{week_label(week)}<br>{number(count)} reserves")
                for week, count in data["weekly"][hotel]
            ], HOTEL_COLORS[hotel], "scatter", mode="lines",
            line={"dash": "solid" if hotel == CITY else "dash"},
        ))
    year_ticks = [f"{year}-01-01" for year in range(data["first"].year + 1, data["last"].year + 1)]
    rows = [
        (week_label(week), number(city), number(resort))
        for (week, city), (_, resort) in zip(data["weekly"][CITY], data["weekly"][RESORT])
    ]
    return figure(
        "volum-setmanal", "Volum setmanal de reserves",
        "Les línies compten reserves per setmana d’arribada prevista, de dilluns a diumenge, "
        f"amb les cancel·lades incloses. La cobertura va del {date_text(data['first'])} "
        f"al {date_text(data['last'])}. El {data['complete_years'][0]} és l’únic any complet. "
        "Les setmanes inicial i final són parcials. En el recompte diari d’R, reproduït en Python, "
        f"el màxim és de {number(data['peak'])} reserves el {date_text(data['peak_date'])}.",
        traces, table("Reserves per setmana d’arribada prevista", ("Setmana", *HOTEL_NAMES.values()), rows),
        xaxis={
            "type": "date", "title": {"text": "Setmana d’arribada prevista"}, "tickmode": "array",
            "ticklabeloverflow": "allow",
            "range": [str(weeks[0] - WEEK_END), str(weeks[-1] + 2 * WEEK_END)],
            "tickvals": [str(data["first"]), *year_ticks, str(data["last"].replace(day=1))],
            "ticktext": [f"Jul. {weeks[0].year}", *(tick[:4] for tick in year_ticks), f"Ag. {weeks[-1].year}"],
        },
        yaxis={"title": {"text": "Nombre de reserves"}, "tickformat": ",d"},
    )


def global_cancellation(data):
    rates = data["cancellations"]
    traces = []
    for label, color in (("Cancel·lades", CITY_COLOR), ("Resta de reserves", PALE_GREEN)):
        points = []
        for hotel in HOTELS:
            rate = rates[hotel, "total"]
            count = rate.canceled if label == "Cancel·lades" else rate.total - rate.canceled
            value = rate.percent if label == "Cancel·lades" else 100 - rate.percent
            name = HOTEL_NAMES[hotel]
            hover = (
                f"{name}<br>{label}: {number(count)} de {number(rate.total)} ({percent(value)})"
                f"<br>Cancel·lades: {number(rate.canceled)} de {number(rate.total)} ({percent(rate.percent)})"
                if label != "Cancel·lades" else f"{name}<br>Cancel·lades: {rate_cell(rate)}"
            )
            points.append((name, float(value), hover))
        traces.append(series(label, points, color))
    rows = [
        (HOTEL_NAMES[hotel], rate_cell(rate), number(rate.total - rate.canceled), number(rate.total))
        for hotel in HOTELS for rate in (rates[hotel, "total"],)
    ]
    return figure(
        "cancel-lacio-global", "Cancel·lació global per hotel",
        f"A la mostra filtrada, es cancel·len el {percent(rates[CITY, 'total'].percent)} "
        f"de les reserves de l’hotel urbà i el {percent(rates[RESORT, 'total'].percent)} "
        f"de les del complex turístic. La bretxa de {number(gap(rates, 'total'), 1)} punts percentuals "
        "obre la comparació dins de cada tram d'antelació. El color de cada hotel identifica la part cancel·lada i el to clar, la resta.",
        traces, table("Cancel·lació global a la mostra filtrada", ("Hotel", "Cancel·lades", "Resta", "Total"), rows),
        yaxis={"title": {"text": "Proporció de reserves"}, "range": [0, 100], "dtick": 20, "ticksuffix": " %"},
        barmode="stack",
    )


def seasonal_adr(data):
    monthly = data["monthly_adr"]
    year = data["complete_years"][0]
    traces = []
    for hotel in HOTELS:
        traces.append(series(
            HOTEL_NAMES[hotel], [
                (month, float(stat.value),
                 f"{HOTEL_NAMES[hotel]}<br>{month_text(year, month)}<br>{euros(stat.value)} de mediana<br>{number(stat.total)} estades")
                for month in range(1, 13) for stat in (monthly[hotel, year, month],)
            ], HOTEL_COLORS[hotel], "scatter", mode="lines+markers",
            line={"dash": "solid" if hotel == CITY else "dash"},
        ))
    headings = ("Mes", *HOTEL_NAMES.values(), "Diferència¹")

    def row(period, month):
        city, resort = (monthly[hotel, period, month] for hotel in HOTELS)
        return (f"{MONTHS[month - 1].capitalize()} {period}", median_cell(city, euros), median_cell(resort, euros),
                euros(resort.value - city.value))

    summer_rows = [
        row(period, month)
        for period in range(data["first"].year, data["last"].year + 1) for month in SUMMER
    ]
    annotations = [
        {"x": month, "y": float(monthly[RESORT, year, month].value), "text": label,
         "showarrow": True, "arrowcolor": RESORT_COLOR, "arrowhead": 0,
         "ax": offset, "ay": -22, "font": {"color": RESORT_COLOR}}
        for month, label, offset in ((7, "Juliol", -18), (8, "Agost", 17))
    ]
    july_city, july_resort = (monthly[hotel, year, 7] for hotel in HOTELS)
    aug_city, aug_resort = (monthly[hotel, year, 8] for hotel in HOTELS)
    return (
        figure(
            "contrast-adr", f"Mediana mensual de l’ADR el {year}",
            f"Estades completades el {year}. Al juliol, la mediana és de {euros(july_resort.value)} "
            f"al complex turístic i {euros(july_city.value)} a l’urbà. A l’agost és de "
            f"{euros(aug_resort.value)} i {euros(aug_city.value)}, respectivament.",
            traces, table(f"ADR mediana i nombre d’estades el {year}", headings,
                          [row(year, month) for month in range(1, 13)]),
            annotations=annotations,
            xaxis={"tickmode": "array", "tickvals": list(range(1, 13)), "ticktext": MONTHS_SHORT,
                   "tickangle": -45, "range": [0.65, 12.35], "title": {"text": f"Mes d’arribada el {year}"}},
            yaxis={"title": {"text": "ADR mediana (€)"}},
        )
        + '<div id="repeticio-adr">'
        + table("Juliol i agost dels tres anys · Mediana i nombre d’estades entre parèntesis", headings, summer_rows)
        + '</div>'
        + '<p class="nota-taula">¹ Diferència: complex turístic menys hotel urbà. '
          "La tarifa es resumeix amb la mediana de l’ADR de les estades del grup.</p>"
    )


def segment_name(segment):
    return SEGMENTS.get(segment, escape(segment))


def signed(value, digits=1):
    return ("+" if value > 0 else "−" if value < 0 else "") + number(abs(value), digits)


def coverage(count, total):
    return f"{number(count)} de {number(total)} ({percent(Decimal(100) * count / total)})"


def adr_by_segment(data):
    year = data["complete_years"][0]
    summaries = data["adr_segments"]
    comparable = data["adr_comparable"]
    panel_rows = []
    panels = []
    maximum = max(summaries[year, month, hotel, segment].p75
                  for month in SUMMER for hotel in HOTELS for segment in ADR_SEGMENTS)
    for month in SUMMER:
        traces = []
        for hotel_index, hotel in enumerate(HOTELS):
            points, lower, upper = [], [], []
            for index, segment in enumerate(ADR_SEGMENTS):
                stat = summaries[year, month, hotel, segment]
                label = segment_name(segment)
                points.append((
                    float(stat.value), index + (-0.12 if hotel_index == 0 else 0.12),
                    f"{month_text(year, month)}<br>{label}<br>{HOTEL_NAMES[hotel]}"
                    f"<br>Mediana: {euros(stat.value)}<br>P25: {euros(stat.p25)} · P75: {euros(stat.p75)}"
                    f"<br>{number(stat.total)} estades",
                ))
                lower.append(float(stat.value - stat.p25))
                upper.append(float(stat.p75 - stat.value))
                panel_rows.append((
                    MONTHS[month - 1].capitalize(), label, HOTEL_NAMES[hotel], euros(stat.value),
                    euros(stat.p25), euros(stat.p75), number(stat.total),
                ))
            traces.append(series(
                HOTEL_NAMES[hotel], points, HOTEL_COLORS[hotel], "scatter", mode="markers",
                marker={"color": HOTEL_COLORS[hotel], "size": 8, "symbol": "circle" if hotel_index == 0 else "diamond"},
                error_x={"type": "data", "symmetric": False, "array": upper,
                         "arrayminus": lower, "color": HOTEL_COLORS[hotel], "width": 4},
            ))
        panels.append((month_text(year, month), traces, {}))

    comparison_rows = []
    for month in SUMMER:
        result = comparable[year, month]
        city, resort = (result["hotels"][hotel] for hotel in HOTELS)
        comparison_rows.append((
            MONTHS[month - 1].capitalize(), ", ".join(segment_name(segment) for segment in result["segments"]),
            coverage(city["count"], city["total"]), coverage(resort["count"], resort["total"]),
            euros(city["observed"]), euros(resort["observed"]), euros(resort["observed"] - city["observed"]),
            euros(city["weighted"]), euros(resort["weighted"]), euros(resort["weighted"] - city["weighted"]),
        ))
    july_2015 = comparable[data["first"].year, 7]
    n = sum(stat["count"] for stat in july_2015["hotels"].values())
    total = sum(stat["total"] for stat in july_2015["hotels"].values())
    return (
        figure(
            "adr-segments", "Tarifa diària per segment comercial",
            f"Estades completades amb arribada prevista al juliol i a l’agost del {year}. "
            "Els punts mostren la mediana i els intervals, del primer al tercer quartil. "
            "Les dues escales mostren euros per nit.",
            [], table("Medianes, quartils i estades per segment",
                      ("Mes", "Segment", "Hotel", "Mediana", "P25", "P75", "Estades"), panel_rows),
            panels=panels,
            xaxis={"range": [0, float(maximum) + 10], "title": {"text": "Tarifa diària (€)"}},
            yaxis={"range": [2.55, -0.55], "tickmode": "array", "tickvals": [0, 1, 2],
                   "ticktext": ["Directe", "Agència en línia", "Agència presencial<br>o operador"]},
        )
        + '<div id="robustesa-adr">'
        + table("Mateixos segments i mateixos pesos · Diferència entre complex i urbà",
                ("Mes", "Segments comparables", "Cobertura urbà", "Cobertura complex",
                 "Urbà", "Complex", "Bretxa observada", "Urbà reponderat", "Complex reponderat",
                 "Bretxa reponderada"), comparison_rows)
        + '</div>'
        + '<p class="nota-taula">La comparació del 2016 inclou els segments amb almenys 50 estades a cada hotel '
          'i mes. A la reponderació, cada hotel adopta la composició conjunta dels segments comparables '
          'd’aquell mes. La mediana ponderada es calcula sobre les tarifes individuals.</p>'
        + f'<p class="nota-taula">Al <a href="#repeticio-adr">juliol del {data["first"].year}</a>, el llindar '
          f'deixa un únic segment comparable, {segment_name(july_2015["segments"][0]).lower()}, '
          f'amb {coverage(n, total)} estades completades entre els dos hotels.</p>'
    )


def baseline_cancellation(data):
    filtered, original = data["cancellations"], data["original_cancellations"]
    return table(
        "Cancel·lació per antelació abans de comparar segments",
        ("Tram", *HOTEL_NAMES.values(), "Bretxa filtrada (pp)", "Bretxa original (pp)"),
        [("Global" if band == "total" else f"{band} dies",
          *(rate_cell(filtered[hotel, band]) for hotel in HOTELS),
          signed(gap(filtered, band)), signed(gap(original, band)))
         for band in ("total", *LEAD_BANDS)],
    )


def gap_direction(value):
    if value > 0:
        return "Urbà per sobre"
    if value < 0:
        return "Complex per sobre"
    return "Taxes iguals"


def segment_heatmap(data):
    rates = data["segment_rates"]
    segments = sorted({segment for segment, _, _ in rates}, key=segment_name)
    labels = [segment_name(segment) for segment in segments]
    z, text, hover, rows = [], [], [], []
    for segment in segments:
        z_row, labels_row, hover_row = [], [], []
        for band in LEAD_BANDS:
            city, resort = (rates.get((segment, band, h), Rate(0, 0)) for h in HOTELS)
            small = min(city.total, resort.total) < MIN_GROUP
            difference = city.percent - resort.percent if city.total and resort.total else None
            value = "—" if difference is None else signed(difference)
            symbol = f"{value}{'*' if small else ''}"
            z_row.append(None if difference is None or small else float(difference))
            labels_row.append(symbol)
            hover_row.append(
                f"{segment_name(segment)} · {band} dies<br>Hotel urbà: {rate_cell(city)}"
                f"<br>Complex turístic: {rate_cell(resort)}<br>Bretxa: {symbol} pp"
                + ("<br>Grup petit: menys de 50 reserves en algun hotel" if small else "")
            )
            rows.append((segment_name(segment), band, rate_cell(city), rate_cell(resort), symbol))
        z.append(z_row)
        text.append(labels_row)
        hover.append(hover_row)
    bound = max(abs(value) for row in z for value in row if value is not None)
    trace = {
        "type": "heatmap", "x": LEAD_BANDS, "y": labels, "z": z, "zmin": -bound, "zmax": bound,
        "colorscale": [[0, "#db986f"], [0.5, "#fffefa"], [1, "#7cae9c"]],
        "xgap": 2, "ygap": 2, "showscale": False, "hoverongaps": False,
        "text": text, "texttemplate": "%{text}", "textfont": {"size": 10}, "customdata": hover,
        "hovertemplate": "%{customdata}<extra></extra>",
    }
    missing = [
        {"x": band, "y": label, "text": text[i][j], "showarrow": False,
         "bgcolor": "#ededeb", "font": {"color": "#465e55", "size": 11}, "captureevents": True,
         "hovertext": hover[i][j].replace("<br>", " · ")}
        for i, label in enumerate(labels) for j, band in enumerate(LEAD_BANDS) if z[i][j] is None
    ]
    return figure(
        "contrast-cancel-lacio", "Bretxa de cancel·lació per segment i antelació",
        "Mostra filtrada de tot el període. Valors en punts percentuals (pp). En verd i amb signe positiu, "
        "la taxa de l’hotel urbà és superior. En terracota i amb signe negatiu, és superior la del complex turístic. "
        "L’asterisc indica menys de 50 reserves en algun hotel. El guió indica que manca un denominador.",
        [trace], table("Cancel·lades, totals, taxes i bretxes per cel·la",
                       ("Segment", "Antelació (dies)", *HOTEL_NAMES.values(), "Bretxa (pp)"), rows),
        annotations=missing, margin={"t": 15, "r": 5, "b": 65, "l": 85},
        xaxis={"type": "category", "title": {"text": "Antelació (dies)"}},
        yaxis={"type": "category", "autorange": "reversed", "tickfont": {"size": 10},
               "tickmode": "array", "tickvals": labels,
               "ticktext": [label.replace(" o operador", "<br>o operador") for label in labels]},
    )


def long_cancellation(data):
    rates = data["long_rates"]
    rows, panels = [], []
    for segment in LONG_SEGMENTS:
        traces = []
        for hotel in HOTELS:
            points = []
            for band in LONG_BANDS:
                rate = rates.get((segment, band, hotel), Rate(0, 0))
                small = rate.total < MIN_GROUP
                points.append((band, float(rate.percent) if rate.total else None,
                               f"{segment_name(segment)} · {band} dies<br>{HOTEL_NAMES[hotel]}"
                               f"<br>{rate_cell(rate)}" + ("<br>Mostra petita" if small else "")))
            traces.append(series(
                HOTEL_NAMES[hotel], points, HOTEL_COLORS[hotel],
                text=["*" if rates.get((segment, band, hotel), Rate(0, 0)).total < MIN_GROUP else ""
                      for band in LONG_BANDS], textposition="outside", cliponaxis=False,
            ))
        for band in LONG_BANDS:
            city, resort = (rates.get((segment, band, h), Rate(0, 0)) for h in HOTELS)
            difference = city.percent - resort.percent if city.total and resort.total else None
            rows.append((
                segment_name(segment), band,
                *(rate_cell(rate) + (" *" if rate.total < MIN_GROUP else "") for rate in (city, resort)),
                "—" if difference is None else gap_direction(difference),
                "—" if difference is None else f"{number(abs(difference), 2)} pp",
            ))
        panels.append((segment_name(segment), traces, {}))

    online = [[rates[LONG_SEGMENTS[1], band, hotel] for hotel in HOTELS] for band in LONG_BANDS]
    first, middle, last = online
    return figure(
        "cancel-lacio-llarga", "Cancel·lació amb antelació llarga",
        "Mostra filtrada de tot el període. L’hotel urbà té taxes més altes als tres subtrams de grups. "
        f"A agències en línia, entre 181 i 270 dies, el complex queda per sobre "
        f"({percent(first[1].percent, 2)} davant del {percent(first[0].percent, 2)}). "
        f"Entre 271 i 365 dies les taxes són molt semblants "
        f"({percent(middle[0].percent, 2)} a l’urbà i {percent(middle[1].percent, 2)} al complex). "
        f"A partir de 366 dies només hi ha {number(last[0].total)} i {number(last[1].total)} reserves, "
        "respectivament. L’asterisc identifica els grups de menys de 50 reserves.",
        [], table("Taxa, sentit i magnitud de la bretxa",
                  ("Segment", "Antelació (dies)", *HOTEL_NAMES.values(), "Sentit", "Magnitud"), rows),
        panels=panels, barmode="group",
        xaxis={"type": "category", "title": {"text": "Antelació (dies)"}},
        yaxis={"range": [0, 100], "dtick": 20, "ticksuffix": " %", "title": {"text": "Taxa de cancel·lació"}},
    )


def key_segment_result(data):
    rates = data["segment_rates"]
    groups = [rates["Groups", LEAD_BANDS[-1], hotel] for hotel in HOTELS]
    online = [rates["Online TA", LEAD_BANDS[-1], hotel] for hotel in HOTELS]
    rows = []
    for label, pair in (("Grups", groups), ("Agència en línia", online)):
        city, resort = pair
        rows.append((label, percent(city.percent), percent(resort.percent),
                     signed(city.percent - resort.percent) + " punts"))
    return table(
        "Canvi de sentit a partir de 181 dies d’antelació",
        ("Reserves", "Hotel urbà", "Complex turístic", "Bretxa urbà − complex"),
        rows,
    )


def cancel_robustness(data):
    rows, references = [], []
    for sample, results in data["cancel_comparable"].items():
        for threshold, result in results.items():
            city, resort = (result["hotels"][hotel] for hotel in HOTELS)
            reference = result["reference"]
            rows.append((
                sample, threshold, number(len(reference)),
                coverage(city["observed"].total, city["total"]),
                coverage(resort["observed"].total, resort["total"]),
                signed(city["observed"].percent - resort["observed"].percent),
                signed(city["weighted"] - resort["weighted"]),
            ))
            reference_rows = [
                (segment_name(segment), band, number(count),
                 percent(Decimal(100) * count / result["total_reference"], 2))
                for (segment, band), count in reference.items()
            ]
            references.append(details(
                f"{sample} · Llindar de {threshold} reserves per hotel",
                table(f"Pesos de referència sobre {number(result['total_reference'])} reserves conjuntes",
                      ("Segment", "Antelació (dies)", "Reserves conjuntes", "Pes de referència"), reference_rows),
            ))
    return (
        '<div id="robustesa-cancel-lacio">'
        + table("Sensibilitat de la bretxa de cancel·lació a la composició comuna",
                ("Mostra", "Llindar", "Cel·les", "Cobertura urbà", "Cobertura complex",
                 "Bretxa observada (pp)", "Bretxa reponderada (pp)"), rows)
        + '</div><p class="nota-taula">Cada fila compara les mateixes cel·les elegibles abans i després '
          'de reponderar. El pes de cada cel·la és la seva proporció del total conjunt de reserves '
          'elegibles d’aquella mostra i llindar.</p>'
        + details("Consulta els pesos de referència per mostra i llindar", "".join(references))
    )


def lead_metric(stat):
    return (
        f"{median_cell(stat, days)}<br>"
        f"<span class=\"recompte\">{percent(stat.percent)} &gt; 90 dies "
        f"({number(stat.over_90)} de {number(stat.total)})</span>"
    )


def baseline_lead(data):
    groups = data["lead_by_children"]
    return table(
        "Antelació de reserves de dos adults en tot el període",
        ("Hotel", *FAMILY_GROUPS.values()),
        [(HOTEL_NAMES[hotel], *(median_cell(groups[hotel, children, "total"], days)
                               for children in FAMILY_GROUPS)) for hotel in HOTELS],
    )


def summer_with_children(data):
    yearly, monthly = data["yearly_lead"], data["monthly_lead"]
    segments = data["segment_lead"]
    years = sorted({year for _, year, _ in yearly})
    summary = data["lead_by_children"]
    traces = []
    yearly_rows = []
    for hotel in HOTELS:
        points = []
        for year in years:
            with_children, without = (yearly[hotel, year, children] for children in FAMILY_GROUPS)
            diff = with_children.value - without.value
            points.append((year, float(diff), f"{year} · {HOTEL_NAMES[hotel]}"
                           f"<br>Amb menors: {days(with_children.value)} ({number(with_children.total)} reserves)"
                           f"<br>Sense menors: {days(without.value)} ({number(without.total)} reserves)"
                           f"<br>Diferència: {signed(diff)} dies"))
            yearly_rows.append((str(year), HOTEL_NAMES[hotel], median_cell(with_children, days),
                                median_cell(without, days), signed(diff)))
        traces.append(series(
            HOTEL_NAMES[hotel], points, HOTEL_COLORS[hotel], "scatter", mode="markers",
            marker={"color": HOTEL_COLORS[hotel], "size": 11, "symbol": "circle" if hotel == CITY else "diamond"},
        ))

    monthly_rows = [
        (month_text(year, month), HOTEL_NAMES[hotel],
         *(lead_metric(monthly[hotel, year, month, children]) for children in FAMILY_GROUPS))
        for year in years for month in SUMMER for hotel in HOTELS
    ]
    segment_rows = [
        (month_text(year, month), HOTEL_NAMES[hotel], segment_name(segment),
         *(lead_metric(segments[hotel, year, month, segment, children]) for children in FAMILY_GROUPS))
        for hotel, year, month, segment, children in sorted(segments, key=lambda key: (key[1], key[2], key[0], key[3], key[4]))
        if children
    ]
    headings = ("Període", "Hotel", *FAMILY_GROUPS.values())
    pooled = [(HOTEL_NAMES[hotel], *(median_cell(summary[hotel, children, "estiu"], days)
                                    for children in FAMILY_GROUPS)) for hotel in HOTELS]
    return (
        figure(
            "contrast-menors", "Diferència d’antelació en els tres estius",
            "Reserves filtrades de dos adults amb arribada prevista al juliol o a l’agost de cada any, "
            "incloses les cancel·lades. La diferència en dies és la mediana amb menors menys la mediana sense menors. "
            "Un valor positiu indica que les reserves amb menors es fan amb més antelació.",
            traces, table("Medianes, recomptes i diferència per any", (*headings, "Diferència (dies)"), yearly_rows),
            xaxis={"tickmode": "array", "tickvals": years, "ticktext": [str(year) for year in years],
                   "title": {"text": "Any d’arribada prevista"}},
            yaxis={"title": {"text": "Diferència (dies)"}, "zeroline": True,
                   "zerolinecolor": "#647d72", "zerolinewidth": 2},
        )
        + table("Tres estius combinats · Mediana i nombre de reserves", ("Hotel", *FAMILY_GROUPS.values()), pooled)
        + '<div id="antelacio-mes">'
        + table("Juliol i agost per separat · Mediana, recompte i proporció de més de 90 dies", headings, monthly_rows)
        + '</div>'
        + '<p class="nota-taula">Cada percentatge divideix les reserves fetes amb més de 90 dies '
          'd’antelació pel total del seu grup d’hotel, mes, any i presència de menors.</p>'
        + details(f"Consulta les {number(len(segment_rows))} comparacions per segment",
                  table("Segments amb almenys 50 reserves a cadascun dels dos grups",
                        ("Període", "Hotel", "Segment", *FAMILY_GROUPS.values()), segment_rows))
    )


def step(title, content):
    return f"<div><h4>{title}</h4>{content}</div>"


def contrast(title, observation, question, evidence, revision):
    return (
        f'<article class="hipotesi"><h3>{title}</h3><div class="passos-contrast">'
        + step("Observació inicial", observation)
        + step("Pregunta nova", f"<p>{question}</p>")
        + step("Prova", evidence)
        + step("Què he revisat", f"<p>{revision}</p>")
        + '</div></article>'
    )


def findings(data):
    rows = [
        ("Tarifa diària segons el mes",
         'La <a href="#contrast-adr">comparació mensual</a> i la <a href="#robustesa-adr">prova amb composició comuna</a> '
         "mostren que la inversió del juliol i l’agost es repeteix als tres anys i es manté el 2016 en igualar el pes dels segments comparables.",
         "La durada i el tipus d’habitació poden variar per mes i hotel.",
         "Contrastada. Mostra una diferència estacional clara."),
        ("Cancel·lació per antelació i segment",
         'El <a href="#contrast-cancel-lacio">mapa per segment</a> i el <a href="#cancel-lacio-llarga">detall de les reserves fetes amb 181 dies o més</a> mostren el canvi de sentit. '
         'La <a href="#robustesa-cancel-lacio">comprovació amb reponderació</a> matisa la bretxa global.',
         "Alguns subtrams tenen poques reserves. La comparació és descriptiva.",
         '<span class="marca-escollida">Escollida</span> El segment revela patrons oposats dins del mateix tram d’antelació.'),
        ("Antelació de les reserves amb menors",
         'La <a href="#contrast-menors">comparació dels tres estius</a> i el <a href="#antelacio-mes">detall mensual</a> mostren que, al complex turístic, la comparació global canvia de sentit en dos dels tres estius observats.',
         "El patró varia segons el mes, l’any i el segment.",
         "Contrastada. Permet explicar com l’exploració va matisar l’expectativa inicial."),
    ]
    return (
        '<div id="troballes" class="taula-troballes">'
        + table("Comparació de les tres troballes", ("Possible troballa", "Evidència que la sustenta", "Limitacions o interpretacions alternatives",
                      "Decisió i justificació"), rows)
        + '</div>'
    )


def sections(data):
    questions = "".join(
        f"<li><h3>{escape(question)}</h3><p>{escape(expectation)}</p></li>"
        for question, expectation in QUESTIONS
    )
    introduction = (
        "<p>Cada fila del CSV representa una reserva. Les arribades previstes corresponen a l’hotel urbà "
        f"de Lisboa o al complex turístic de l’Algarve, del {date_text(data['first'])} "
        f"al {date_text(data['last'])}. El {data['complete_years'][0]} és l’únic any complet.</p>"
    )
    guided = (
        "<p>Les tres figures recreen el recorregut guiat en R amb els agregats calculats en Python. "
        "La neteja de la tarifa i les primeres comparacions entre hotels orienten els contrastos posteriors.</p>"
        + preparation(data) + adr_histogram(data) + weekly_arrivals(data) + global_cancellation(data)
    )
    overall = data["overall_adr"]
    h1 = contrast(
        "H1 · Tarifa diària i composició comercial",
        f"<p>La mediana global de les estades completades és de {euros(overall[CITY].value)} a l’urbà "
        f"i de {euros(overall[RESORT].value)} al complex. Al juliol i a l’agost dels tres anys, el complex el supera.</p>",
        "La inversió es manté si comparo segments comercials semblants i igualo el seu pes als dos hotels?",
        seasonal_adr(data) + adr_by_segment(data),
        "Ara concreto l’expectativa d’estiu en el juliol i l’agost. El 2016, la inversió es manté amb la mateixa "
        "composició comercial. La durada i el tipus d’habitació encara poden diferir entre les estades.",
    )
    rates = data["cancellations"]
    samples = data["cancel_comparable"]
    clean = samples["Mostra filtrada"][MIN_GROUP]["hotels"]
    original = samples["CSV original"][MIN_GROUP]["hotels"]
    observed = clean[CITY]["observed"].percent - clean[RESORT]["observed"].percent
    adjusted = clean[CITY]["weighted"] - clean[RESORT]["weighted"]
    adjusted_original = original[CITY]["weighted"] - original[RESORT]["weighted"]
    segmented = data["segment_rates"]
    long_comparison = [
        [segmented[segment, LEAD_BANDS[-1], hotel] for hotel in HOTELS] for segment in LONG_SEGMENTS
    ]
    groups, online = long_comparison
    h2 = contrast(
        "H2 · Cancel·lació, antelació i segment comercial",
        f"<p>La taxa de cancel·lació és més alta a l’urbà en tots cinc trams. En quatre, la bretxa és inferior "
        f"als {number(gap(rates, 'total'), 1)} punts globals. Passa de {number(gap(rates, LEAD_BANDS[0]), 1)} punts "
        f"al primer tram a {number(gap(rates, LEAD_BANDS[-1]), 1)} punts al darrer.</p>" + baseline_cancellation(data),
        "Dins del mateix tram d'antelació i del mateix segment comercial, quin hotel té la taxa de cancel·lació més alta?",
        segment_heatmap(data) + key_segment_result(data) + long_cancellation(data) + cancel_robustness(data),
        f"A partir de 181 dies, l’urbà té la taxa més alta en grups ({percent(groups[0].percent)} i "
        f"{percent(groups[1].percent)}), mentre que en agències en línia la té el complex "
        f"({percent(online[0].percent)} i {percent(online[1].percent)}, en el mateix ordre). "
        f"Amb el llindar de {MIN_GROUP}, igualar els pesos redueix la bretxa de {number(observed, 1)} "
        f"a {number(adjusted, 1)} punts a la mostra filtrada. Al CSV original, la bretxa reponderada "
        f"també és de {number(adjusted_original, 1)} punts. És una comparació descriptiva amb la mateixa composició observable.",
    )
    yearly = data["yearly_lead"]
    years = sorted({year for _, year, _ in yearly})
    positive = sum(yearly[RESORT, year, True].value > yearly[RESORT, year, False].value for year in years)
    h3 = contrast(
        "H3 · Antelació de les reserves amb menors",
        "<p>En el conjunt del període, les reserves de dos adults amb menors es fan amb menys antelació als dos hotels. "
        "El grup amb menors inclou les reserves amb almenys un infant o un nadó.</p>" + baseline_lead(data),
        "Si em fixo en el juliol i l’agost, la diferència manté el mateix sentit als dos hotels i en tots els anys?",
        summer_with_children(data),
        f"L’agregat global amagava un canvi al complex: amb menors es reserva amb més antelació en "
        f"{number(positive)} dels {number(len(years))} estius. Quan agrupem juliol i agost per any, "
        "a l’urbà la diferència és negativa o nul·la. "
        "La lectura per mes, any i segment ajuda a veure quan varia el patró, i els recomptes indiquen quines comparacions tenen menys suport.",
    )
    final = (
        findings(data)
        + '<aside class="requadre-big-idea" aria-labelledby="etiqueta-big-idea">'
        + '<p class="etiqueta-big-idea" id="etiqueta-big-idea">Big Idea</p>'
        + f'<p class="frase-big-idea">{BIG_IDEA_FINAL}</p>'
        + '<div class="context-big-idea">'
        + '<p><strong>Públic</strong><br>Responsables de reserves i operacions hoteleres.</p>'
        + '<p><strong>Objectiu</strong><br>Mostrar com el detall per antelació i segment ajuda a identificar quins grups convé revisar quan es comparen les taxes de cancel·lació.</p>'
        + '</div></aside>'
        + '<p class="cta-historia"><a class="enllac-historia" href="../index.html">Veure la història →</a></p>'
    )
    return (
        ("preguntes-inicials", "Dades i preguntes inicials", introduction + f'<ol class="preguntes">{questions}</ol>'),
        ("exploracio-guiada", "Exploració guiada en R", guided),
        ("contrast-i-seleccio", "Aprofundiments", h1 + h2 + h3),
        ("seleccio-idea-principal", "Resum de troballes i selecció de la Big Idea", final),
    )
