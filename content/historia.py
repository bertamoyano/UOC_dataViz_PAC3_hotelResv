"""Cinc blocs del relat de cancel·lació."""

from content.exploracio import HOTEL_COLORS, HOTEL_NAMES, date_text, gap, number, percent, rate_cell, signed
from src.analysis.exploracio import HOTELS, LEAD_BANDS, LONG_SEGMENTS, MIN_GROUP
from src.presentation.grafics import details, plot, series, table
from datetime import date


TITLE = "Com canvia la bretxa de cancel·lació entre dos hotels?"
DESCRIPTION = "Cancel·lació per antelació i segment comercial en un hotel urbà i un complex turístic."
SEGMENTS = {
    "Direct": "Directe", "Groups": "Grups", "Online TA": "Agències en línia",
    "Offline TA/TO": "Agències fora de línia o operadors turístics",
    "Corporate": "Empreses", "Aviation": "Aviació", "Complementary": "Cortesia",
    "Undefined": "Sense classificar",
}
LONG_BAND = LEAD_BANDS[-1]
RATE_HEADINGS = tuple(HOTEL_NAMES[hotel] for hotel in HOTELS)
ZERO_LINE = {"zeroline": True, "zerolinecolor": "#647e74", "zerolinewidth": 1.5}


def introduction(data):
    return "Seguim les reserves de dos hotels portuguesos per veure com varia la cancel·lació segons l’antelació i el segment comercial."


def hover_rates(label, rates):
    return "<br>".join([label, *(
        hover_rate(hotel, rate)
        for hotel, rate in zip(HOTELS, rates)
    )])


def hover_rate(hotel, rate):
    return (
        f"{HOTEL_NAMES[hotel]} · {percent(rate.percent)}<br>"
        f"{number(rate.canceled)} cancel·lades de {number(rate.total)} reserves"
    )


def ordered_axis(categories, **options):
    return {
        "type": "category", "categoryorder": "array", "categoryarray": categories,
        "autorange": "reversed", **options,
    }


def chart(key, title, graphics, caption, rows, headings, *, subtitle="", summary="Consulta les dades del gràfic", aria_label=""):
    title_markup = f'<h3 id="{key}-titol">{title}</h3>' if title else ""
    label = f'aria-labelledby="{key}-titol"' if title else f'aria-label="{aria_label}"'
    return (
        f'<figure class="grafic-relat" id="{key}" {label}>'
        f'{title_markup}{subtitle}{graphics}'
        f'<figcaption>{caption}</figcaption>'
        + details(summary, table(title or aria_label, headings, rows))
        + '</figure>'
    )


def lead_chart(rates):
    rows_data = [(f"{band} dies" if band != LONG_BAND else "181 dies o més", gap(rates, band),
                  tuple(rates[hotel, band] for hotel in HOTELS)) for band in LEAD_BANDS]
    rows_data.sort(key=lambda item: item[1])
    categories = [label for label, _, _ in rows_data]
    values = [value for _, value, _ in rows_data]
    pairs = [pair for _, _, pair in rows_data]
    trace = series(
        "Bretxa", [(float(value), label, hover_rates(label, pair))
                   for label, value, pair in rows_data],
        "#87968f", orientation="h",
        marker={"color": ["#173d33" if label == "181 dies o més" else "#87968f" for label in categories]},
        text=[signed(value) for value in values], textposition="outside", cliponaxis=False,
    )
    maximum = max(float(value) for value in values)
    graphics = plot([trace], {
        "showlegend": False, "margin": {"t": 4, "r": 34, "b": 48, "l": 10},
        "xaxis": {"title": {"text": "Bretxa (punts percentuals)"}, "range": [0, maximum * 1.22],
                  "rangemode": "tozero", "showgrid": True, **ZERO_LINE},
        "yaxis": ordered_axis(categories, tickfont={"size": 11}),
        "bargap": .34,
    })
    rows = [(label, signed(value), *(rate_cell(rate) for rate in pair))
            for label, value, pair in rows_data]
    return chart(
        "bretxa-antelacio", "Bretxa de cancel·lació segons l’antelació", graphics,
        "Bretxa en punts percentuals: taxa de l’hotel urbà menys taxa del complex turístic.",
        rows, ("Antelació", "Bretxa (pp)", *RATE_HEADINGS),
    )


def segment_chart(pairs):
    eligible = [(segment, pair, pair[0].percent - pair[1].percent)
                for segment, pair in pairs.items()
                if all(rate and rate.total >= MIN_GROUP for rate in pair)]
    eligible.sort(key=lambda item: item[2], reverse=True)
    categories = [segment for segment, _, _ in eligible]
    labels = []
    for segment, pair, _ in eligible:
        name = SEGMENTS[segment]
        if segment == "Offline TA/TO":
            name = "Agències fora de línia<br>o operadors turístics"
        elif segment in LONG_SEGMENTS:
            name = f"<b>{name}</b>"
        labels.append(f"{name}<br>{number(sum(rate.total for rate in pair))} reserves")

    trace = series(
        "Bretxa", [(float(value), segment, hover_rates(SEGMENTS[segment], pair))
                   for segment, pair, value in eligible],
        "#61736d", orientation="h",
        marker={"color": ["#41615a" if value >= 0 else "#806746" for _, _, value in eligible]},
        text=[signed(value) for _, _, value in eligible], textposition="outside", cliponaxis=False,
    )
    bound = max(50, float(max(abs(value) for _, _, value in eligible)) * 1.35)
    graphics = plot([trace], {
        "showlegend": False, "margin": {"t": 12, "r": 28, "b": 56, "l": 8},
        "xaxis": {"title": {"text": "Bretxa (punts percentuals)"}, "range": [-bound, bound],
                  "showgrid": True, **ZERO_LINE},
        "yaxis": ordered_axis(categories, tickvals=categories, ticktext=labels, tickfont={"size": 10}),
    })
    rows = [(SEGMENTS[segment], number(sum(rate.total for rate in pair)), signed(value),
             *(rate_cell(rate) for rate in pair)) for segment, pair, value in eligible]
    return chart(
        "bretxa-segments", "Bretxa de cancel·lació per segment comercial", graphics,
        f"Positiu: taxa més alta a l’urbà. Negatiu: taxa més alta al complex. "
        f"Mínim de {MIN_GROUP} reserves per hotel i segment. El mapa complet a Exploració mostra la resta de categories.",
        rows, ("Segment", "Reserves", "Bretxa (pp)", *RATE_HEADINGS),
    )


def segment_composition(segment_rates, long_total):
    primary = ("Groups", "Online TA", "Offline TA/TO")
    counts = segment_totals(segment_rates, LONG_BAND)
    counts["Altres"] = sum(counts[key] for key in SEGMENTS if key not in primary)
    labels = {
        "Groups": "Grups", "Online TA": "Agències en línia",
        "Offline TA/TO": "Agències fora de línia o operadors", "Altres": "Altres",
    }
    colors = {"Groups": "#205e52", "Online TA": "#ab5233", "Offline TA/TO": "#9ba99f", "Altres": "#d8dfd9"}
    blocks = "".join(
        f'<div class="tram-composicio" style="--proporcio:{100 * counts[key] / long_total}%;--color:{colors[key]}" '
        f'title="{labels[key]} · {percent(100 * counts[key] / long_total)} · {number(counts[key])} reserves"></div>'
        for key in (*primary, "Altres")
    )
    legend = "".join(
        f'<li><span style="--color:{colors[key]}"></span>{labels[key]} · '
        f'{percent(100 * counts[key] / long_total)}</li>' for key in (*primary, "Altres")
    )
    return f'<div class="composicio-segments" role="img" aria-label="Pes dins del tram llarg">{blocks}</div><ul class="llegenda-composicio">{legend}</ul>'


def segment_totals(segment_rates, band=None):
    totals = {}
    for segment in SEGMENTS:
        totals[segment] = sum(
            rate.total for (key, lead, hotel), rate in segment_rates.items()
            if key == segment and (band is None or lead == band) and hotel in HOTELS
        )
    return totals


def segment_mosaic(segment_rates, total):
    counts = segment_totals(segment_rates)
    groups = ("Online TA", "Offline TA/TO", "Groups")
    counts["Altres"] = sum(counts[key] for key in SEGMENTS if key not in (*groups, "Direct", "Corporate"))
    counts["Direct"] = counts["Direct"]
    items = (
        ("Online TA", "Agències en línia", "#ab5233"),
        ("Offline TA/TO", "Agències fora de línia o operadors", "#9ba99f"),
        ("Groups", "Grups", "#205e52"),
        ("Direct", "Directe", "#718c7d"),
        ("Corporate", "Empreses", "#b8c2bb"),
        ("Altres", "Altres", "#d8dfd9"),
    )
    first_row = items[:2]
    second_row = items[2:]
    def row_markup(row):
        subtotal = sum(counts[key] for key, _, _ in row)
        cells = []
        for key, label, color in row:
            count = counts[key] if key != "Altres" else counts["Altres"]
            share = 100 * count / total
            width = 100 * count / subtotal if subtotal else 0
            text = f'{label} · {percent(share)}' if share >= 8 else label
            cells.append(
                f'<div class="cel-la-mosaic" style="--proporcio:{width}%;--color:{color}" '
                f'aria-label="{label}: {number(count)} reserves, {percent(share)}">{text}</div>'
            )
        return f'<div class="fila-mosaic">{"".join(cells)}</div>'
    first_share = sum(counts[key] for key, _, _ in first_row) / total
    second_share = sum(counts[key] for key, _, _ in second_row) / total
    mosaic = (
        f'<div class="mosaic-segments" style="--row-one:{first_share}fr;--row-two:{second_share}fr">'
        + row_markup(first_row) + row_markup(second_row) + '</div>'
    )
    legend = "".join(
        f'<li><span style="--color:{color}"></span>{label} · {number(counts[key])} · {percent(100 * counts[key] / total)}</li>'
        for key, label, color in items
    )
    return (
        '<div role="group" aria-label="Mosaic proporcional de les reserves per segment">'
        + mosaic + '</div><ul class="llegenda-mosaic">' + legend + '</ul>'
        + f'<p class="peu-mosaic">Percentatge sobre les {number(total)} reserves filtrades.</p>'
    )


def glossary(segment_rates, total):
    counts = segment_totals(segment_rates)
    definitions = {
        "Direct": "Reserva contractada directament amb l’hotel.",
        "Groups": "Reserva associada a un grup.",
        "Online TA": "Reserva intermediada per una agència de viatges en línia.",
        "Offline TA/TO": "Reserva d’una agència presencial o d’un operador turístic.",
        "Corporate": "Reserva vinculada a una empresa.",
        "Aviation": "Reserva associada a personal o serveis d’aviació.",
        "Complementary": "Estada de cortesia sense tarifa habitual.",
        "Undefined": "Segment sense classificar a les dades.",
    }
    rows = [(SEGMENTS[key], number(counts[key]), percent(100 * counts[key] / total), definitions[key])
            for key in SEGMENTS]
    return table("Vuit segments comercials de la mostra filtrada",
                 ("Segment", "Reserves", "Pes", "Què identifica"), rows)


def long_other_summary(segment_rates):
    totals = segment_totals(segment_rates, LONG_BAND)
    residual = ["Direct", "Corporate", "Aviation", "Complementary", "Undefined"]
    pieces = [f'{SEGMENTS[key]} ({number(totals[key])})' for key in residual if totals[key]]
    return "Altres inclou " + ", ".join(pieces) + "."


def discovery(pairs):
    panels = []
    rows = []
    for segment in LONG_SEGMENTS:
        label = SEGMENTS[segment]
        pair = pairs[segment]
        points = [
            (float(rate.percent), HOTEL_NAMES[hotel], f"{label}<br>{hover_rate(hotel, rate)}")
            for hotel, rate in zip(HOTELS, pair)
        ]
        trace = series(
            label, points,
            HOTEL_COLORS[HOTELS[0]], orientation="h",
            marker={"color": [HOTEL_COLORS[hotel] for hotel in HOTELS]},
            text=[percent(rate.percent) for rate in pair], textposition="outside", cliponaxis=False,
        )
        graphic = plot([trace], {
            "showlegend": False, "margin": {"t": 5, "r": 20, "b": 36, "l": 8},
            "xaxis": {"range": [0, 100], "tickvals": [0, 25, 50, 75, 100],
                      "ticktext": ["0 %", "25 %", "50 %", "75 %", "100 %"], "showgrid": True},
            "yaxis": ordered_axis(RATE_HEADINGS, tickvals=RATE_HEADINGS,
                                  ticktext=["Hotel urbà", "Complex<br>turístic"]),
        })
        panels.append(f"<div><h4>{label}</h4>{graphic}</div>")
        rows.append((label, *(rate_cell(rate) for rate in pair)))
    groups, online = (pairs[segment] for segment in LONG_SEGMENTS)
    group_gap = number(groups[0].percent - groups[1].percent, 1)
    online_gap = number(online[1].percent - online[0].percent, 1)
    return chart(
        "taxes-segments", None,
        '<div class="panells-grafic panells-relat">' + "".join(panels) + '</div>',
        f"En les reserves de grup, la taxa de l’urbà és {group_gap} punts més alta. En les d’agències en línia, "
        f"l’ordre canvia i la taxa del complex és {online_gap} punts més alta.",
        rows, ("Segment", *RATE_HEADINGS),
        summary="Consulta les taxes i els recomptes",
        aria_label="Taxes de cancel·lació per segment en reserves fetes amb 181 dies o més d’antelació",
    )


def sections(data):
    rates = data["cancellations"]
    segments = data["segment_rates"]
    pairs = {segment: tuple(segments.get((segment, LONG_BAND, hotel)) for hotel in HOTELS) for segment in SEGMENTS}
    long_total = sum(rates[hotel, LONG_BAND].total for hotel in HOTELS)
    global_rates = "".join(
        f'<div class="xifra-hotel" style="--hotel-color:{HOTEL_COLORS[hotel]}">'
        f'<span class="etiqueta-taxaglobal">Taxa global de cancel·lació</span><dt>{HOTEL_NAMES[hotel]}</dt><dd>{percent(rates[hotel, "total"].percent)}'
        f'<small>{number(rates[hotel, "total"].canceled)} cancel·lades de {number(rates[hotel, "total"].total)} reserves</small></dd>'
        '</div>'
        for hotel in HOTELS
    )
    reservation_date = date(2016, 2, 1)
    arrival_date = date(2016, 8, 1)
    lead_days = (arrival_date - reservation_date).days
    long_gap = number(gap(rates, LONG_BAND), 1)
    return (
        ("context", "Quines reserves analitzem?",
         '<dl class="fitxa-context" aria-label="Dades principals de la mostra">'
         f'<div><dt>Mostra</dt><dd>{number(data["total"])} reserves<small>Filtrades; s’hi inclouen les cancel·lades</small></dd></div>'
         '<div class="fitxa-context-hotels"><dt>Hotels</dt><dd>Hotel urbà · Lisboa<small>Complex turístic · Algarve</small>'
         '<div class="mapa-hotels" role="img" aria-label="Portugal amb Lisboa i l’Algarve identificats">'
         '<svg viewBox="0 0 140 210" aria-hidden="true"><path d="M50 10 93 18 105 42 94 61 101 81 87 101 90 125 74 144 69 174 51 199 39 186 44 159 32 141 39 118 26 96 34 74 25 52 38 32Z"/></svg>'
         '<span class="punt-mapa lisboa">Lisboa</span><span class="punt-mapa algarve">Algarve</span></div></dd></div>'
         f'<div><dt>Període</dt><dd>{date_text(data["first"])} — {date_text(data["last"])}<small>Dates d’arribada previstes</small></dd></div>'
         '</dl>'
         '<p class="context-relat">Cada registre correspon a una reserva. Per entendre com varia la cancel·lació entre els dos hotels, mirem amb quants dies d’antelació es va fer, quin segment comercial tenia assignat i si es va cancel·lar.</p>'
         '<div class="fitxa-reserva"><h3>Què vol dir reservar amb antelació?</h3>'
         '<p class="etiqueta-exemple">Exemple il·lustratiu</p><div class="dates-reserva">'
         '<div><strong>Data de reserva</strong><span>1 de febrer de 2016</span></div>'
         f'<div class="temps-antelacio"><b>{number(lead_days)} dies</b><span>d’antelació</span></div>'
         '<div><strong>Arribada prevista</strong><span>1 d’agost de 2016</span></div></div>'
         '<ul><li><b>Hotel</b> · urbà</li><li><b>Segment comercial</b> · grups</li>'
         '<li><b>Estat</b> · No cancel·lada</li></ul></div>'
         '<h3 class="titol-mosaic">Quins segments tenen més reserves?</h3>'
         '<p>Cada reserva té una etiqueta comercial. Algunes descriuen la intermediació, com les agències en línia, i d’altres identifiquen un tipus de reserva, com els grups o les empreses. En el conjunt de les dades, les agències en línia apleguen gairebé la meitat de les reserves. Quan analitzem les cancel·lacions, comparem els dos hotels dins de cada segment.</p>'
         + segment_mosaic(segments, data["total"])
         + details("Consulta els vuit segments i els seus recomptes", glossary(segments, data["total"]))
         + '<p>La taxa de cancel·lació és el nombre de reserves cancel·lades dividit pel total de reserves del mateix grup.</p>'
         ),
        ("evidencia", "En quin tram s’eixampla la bretxa?",
         f'<dl class="xifres-relat">{global_rates}</dl>'
         + lead_chart(rates)
         + f'<p class="transicio-relat">La bretxa arriba a {long_gap} punts percentuals en les reserves fetes amb 181 dies o més. Quins segments tenen més pes en aquest tram?</p>'),
        ("panoramica", "Quines reserves hi ha al tram llarg?",
         f'<p>En el tram de 181 dies o més hi ha {number(long_total)} reserves.</p>'
         + '<h3 class="titol-composicio">Com es reparteixen les reserves fetes amb 181 dies o més?</h3>'
         + segment_composition(segments, long_total)
         + f'<p class="peu-mosaic">Denominador: {number(long_total)} reserves. {long_other_summary(segments)}</p>'
         + '<p class="transicio-relat">Grups i agències en línia concentren dues de cada tres reserves del tram. Si comparem els hotels dins de cadascun, quin té la taxa més alta?</p>'
         + details("Com varia la bretxa en els altres segments?", segment_chart(pairs))),
        ("comprovacio", "L’ordre dels hotels canvia segons el segment",
         '<p class="subtitol-grafic">Reserves fetes amb 181 dies o més d’antelació</p>' + discovery(pairs)),
        ("conclusio", "Què cal mirar abans de comparar les taxes?",
         '<p>En aquests dos hotels, l’antelació ajuda a localitzar on s’eixampla la bretxa i el segment mostra quan canvia de sentit. '
         'Per interpretar una taxa global de cancel·lació, convé mirar els dos factors conjuntament.</p>'
         '<a class="enllac-relat" href="exploracio/index.html#contrast-cancel-lacio">Veure l’anàlisi completa a Exploració</a>'),
    )
