"""Relat narratiu de cancel·lacions per antelació i segment comercial."""

from datetime import date

from content.exploracio import HOTEL_COLORS, HOTEL_NAMES, gap, number, percent, rate_cell, signed
from src.analysis.exploracio import HOTELS, LEAD_BANDS, MIN_GROUP
from src.presentation.grafics import details, plot, series, table


TITLE = "Com canvia la bretxa de cancel·lació entre dos hotels?"
DESCRIPTION = "Cancel·lació per antelació i segment comercial en un hotel urbà i un complex turístic."
SEGMENTS = {
    "Direct": "Directe", "Groups": "Grups", "Online TA": "Agències en línia",
    "Offline TA/TO": "Agències fora de línia i operadors turístics",
    "Corporate": "Empreses", "Aviation": "Aviació", "Complementary": "Cortesia",
    "Undefined": "Sense classificar",
}
SEGMENT_COLORS = {
    "Groups": "#7253A3", "Online TA": "#316E9F", "Offline TA/TO": "#8999AD",
    "Direct": "#66727D", "Corporate": "#BAC5CE", "Aviation": "#E1E6EA",
    "Complementary": "#E1E6EA", "Undefined": "#E1E6EA", "Altres": "#E1E6EA",
}
SEGMENT_TEXT = {"Groups": "#fffefa", "Online TA": "#fffefa", "Offline TA/TO": "#17362f",
                "Direct": "#fffefa", "Corporate": "#17362f", "Aviation": "#17362f",
                "Complementary": "#17362f", "Undefined": "#17362f", "Altres": "#17362f"}
LONG_BAND = LEAD_BANDS[-1]
RATE_HEADINGS = tuple(HOTEL_NAMES[hotel] for hotel in HOTELS)
ZERO_LINE = {"zeroline": True, "zerolinecolor": "#647e74", "zerolinewidth": 1.5}
MONTHS_CA = ("gener", "febrer", "març", "abril", "maig", "juny", "juliol", "agost", "setembre", "octubre", "novembre", "desembre")


def period_text(start, end):
    return f"{MONTHS_CA[start.month - 1].capitalize()} {start.year} — {MONTHS_CA[end.month - 1]} {end.year}"


def introduction(data):
    return "Seguim les reserves de dos hotels portuguesos per veure com varia la cancel·lació segons l’antelació i el segment comercial."


def hover_rate(hotel, rate):
    return (f"{HOTEL_NAMES[hotel]} · {percent(rate.percent)}<br>"
            f"{number(rate.canceled)} cancel·lades de {number(rate.total)} reserves")


def hover_rates(label, rates):
    return "<br>".join([label, *(hover_rate(hotel, rate) for hotel, rate in zip(HOTELS, rates))])


def ordered_axis(categories, **options):
    return {"type": "category", "categoryorder": "array", "categoryarray": categories,
            "autorange": "reversed", **options}


def chart(key, title, graphics, caption, rows, headings, *, summary="Consulta les dades del gràfic", aria_label=""):
    title_markup = f'<h3 id="{key}-titol">{title}</h3>' if title else ""
    label = f'aria-labelledby="{key}-titol"' if title else f'aria-label="{aria_label}"'
    return (f'<figure class="grafic-relat" id="{key}" {label}>{title_markup}{graphics}'
            f'<figcaption>{caption}</figcaption>{details(summary, table(title or aria_label, headings, rows))}</figure>')


def lead_chart(rates):
    rows_data = [(f"{band} dies" if band != LONG_BAND else "181 dies o més",
                  gap(rates, band), tuple(rates[hotel, band] for hotel in HOTELS)) for band in LEAD_BANDS]
    categories = [label for label, _, _ in rows_data]
    values = [value for _, value, _ in rows_data]
    pairs = [pair for _, _, pair in rows_data]
    trace = series("Bretxa", [(float(value), label, hover_rates(label, pair))
                              for label, value, pair in rows_data], "#87968f", orientation="h",
                   marker={"color": ["#173d33" if label == "181 dies o més" else "#87968f" for label in categories]},
                   text=[f"{signed(value)} pp" for value in values], textposition="outside", cliponaxis=False)
    maximum = max(float(value) for value in values)
    graphics = plot([trace], {
        "showlegend": False, "margin": {"t": 4, "r": 54, "b": 48, "l": 112},
        "xaxis": {"title": {"text": "Bretxa (punts percentuals)"}, "range": [0, maximum * 1.25],
                  "rangemode": "tozero", "showgrid": True, **ZERO_LINE},
        "yaxis": ordered_axis(categories, tickfont={"size": 11}), "bargap": .34,
    })
    rows = [(label, f"{signed(value)} pp", *(rate_cell(rate) for rate in pair)) for label, value, pair in rows_data]
    return chart("bretxa-antelacio", None, graphics,
                 "Bretxa en punts percentuals, calculada com la taxa de l’hotel urbà menys la del complex turístic.",
                 rows, ("Antelació", "Bretxa", *RATE_HEADINGS),
                 aria_label="Bretxa de cancel·lació segons l’antelació")


def segment_totals(segment_rates, band=None):
    return {segment: sum(rate.total for (key, lead, hotel), rate in segment_rates.items()
                         if key == segment and (band is None or lead == band) and hotel in HOTELS)
            for segment in SEGMENTS}


def segment_chart(pairs):
    eligible = [(segment, pair, pair[0].percent - pair[1].percent)
                for segment, pair in pairs.items()
                if all(rate and rate.total >= MIN_GROUP for rate in pair)]
    eligible.sort(key=lambda item: item[2], reverse=True)
    categories = [SEGMENTS[key] for key, _, _ in eligible]
    tick_labels = ["Agències fora de línia<br>i operadors turístics" if key == "Offline TA/TO" else SEGMENTS[key]
                   for key, _, _ in eligible]
    traces = []
    for segment, pair, value in eligible:
        name = SEGMENTS[segment]
        hover = hover_rates(name, pair) + f"<br>Bretxa: {signed(value)} pp"
        traces.append(series(name, [(float(value), name, hover)], SEGMENT_COLORS[segment], orientation="h",
                            marker={"color": SEGMENT_COLORS[segment]},
                            text=[f"{signed(value)} pp"], textposition="outside", cliponaxis=False))
    bound = max(50, float(max(abs(value) for _, _, value in eligible)) * 1.28)
    graphics = plot(traces, {
        "showlegend": False, "margin": {"t": 8, "r": 56, "b": 58, "l": 142},
        "xaxis": {"title": {"text": "Bretxa (punts percentuals)"}, "range": [-bound, bound],
                  "showgrid": True, **ZERO_LINE},
        "yaxis": ordered_axis(categories, tickvals=categories, ticktext=tick_labels, tickfont={"size": 11}), "bargap": .38,
    })
    rows = [(SEGMENTS[segment], number(sum(rate.total for rate in pair)), f"{signed(value)} pp",
             *(rate_cell(rate) for rate in pair)) for segment, pair, value in eligible]
    return chart("bretxa-segments", None, graphics,
                 f"Reserves fetes amb 181 dies o més. Positiu: taxa superior a l’urbà; negatiu: taxa superior al complex. "
                 f"Es mostren segments amb almenys {MIN_GROUP} reserves a cada hotel.",
                 rows, ("Segment", "Reserves", "Bretxa", *RATE_HEADINGS),
                 aria_label="Bretxa de cancel·lació per segment comercial")


def composition(global_total, long_total, all_counts, long):
    categories = ["Groups", "Online TA", "Offline TA/TO", "Resta"]
    labels = ["Grups", "Agències en línia", "Agències fora de línia i operadors", "Resta de segments"]
    counts = [
        [all_counts["Groups"], long["Groups"]],
        [all_counts["Online TA"], long["Online TA"]],
        [all_counts["Offline TA/TO"], long["Offline TA/TO"]],
        [sum(all_counts[k] for k in ("Direct", "Corporate", "Aviation", "Complementary", "Undefined")),
         sum(long[k] for k in ("Direct", "Corporate", "Aviation", "Complementary", "Undefined"))],
    ]
    totals = [global_total, long_total]
    row_labels = [f"Totes les reserves · {number(global_total)}", f"181 dies o més · {number(long_total)}"]
    markup = ['<div class="comparacio-composicio" role="group" aria-label="Composició percentual de les reserves per mostra">']
    for j, row_label in enumerate(row_labels):
        cells = []
        for i, label in enumerate(labels):
            share = 100 * counts[i][j] / totals[j]
            color_key = categories[i] if categories[i] != "Resta" else "Altres"
            color = SEGMENT_COLORS[color_key]
            visible_label = f"{percent(share)}" if share >= 8 else ""
            text_color = SEGMENT_TEXT[color_key]
            cells.append(f'<span class="segment-apilat" style="--proporcio:{share}%;--color:{color};--text-color:{text_color}" '
                         f'title="{label}: {number(counts[i][j])} reserves · {percent(share)}">{visible_label}</span>')
        markup.append(f'<div class="fila-composicio"><strong>{row_label}</strong><div class="barra-apilada" aria-label="{row_label}">{"".join(cells)}</div></div>')
    markup.append('</div>')
    legend = []
    for i, label in enumerate(labels):
        color_key = categories[i] if categories[i] != "Resta" else "Altres"
        visible_label = (f"Resta de segments · {percent(100 * counts[i][1] / long_total)} "
                         "al tram de 181 dies o més" if categories[i] == "Resta" else label)
        legend.append(f'<li><span style="--color:{SEGMENT_COLORS[color_key]}"></span>{visible_label}</li>')
    markup.append('<ul class="llegenda-segments">' + ''.join(legend) + '</ul>')
    rows = [(labels[i], f"{number(counts[i][0])} · {percent(100 * counts[i][0] / global_total)}",
             f"{number(counts[i][1])} · {percent(100 * counts[i][1] / long_total)}") for i in range(4)]
    return ''.join(markup) + '<p class="peu-composicio">La resta de segments agrupa les reserves directes, d\'empreses, d\'aviació, de cortesia i sense classificar.</p>' + details("Consulta els recomptes i percentatges exactes", table(
        "Composició de les mostres", ("Segment", "Totes les reserves", "181 dies o més"), rows))


def segment_mosaic(segment_rates, total):
    counts = segment_totals(segment_rates)
    primary = ("Online TA", "Offline TA/TO", "Groups", "Direct", "Corporate")
    counts["Altres"] = sum(counts[key] for key in SEGMENTS if key not in primary)
    items = (("Online TA", "Agències en línia"), ("Offline TA/TO", "Agències fora de línia i operadors"),
             ("Groups", "Grups"), ("Direct", "Directe"), ("Corporate", "Empreses"), ("Altres", "Altres"))
    rows = (items[:2], items[2:])
    def row_markup(row):
        subtotal = sum(counts[key] for key, _ in row)
        cells = []
        for key, label in row:
            count = counts[key]
            share = 100 * count / total
            width = 100 * count / subtotal if subtotal else 0
            title = f"{label} · {number(count)} reserves · {percent(share)}"
            shown = f"{label}<br>{percent(share)}" if share >= 8 else label
            cells.append(f'<div class="cel-la-mosaic" style="--proporcio:{width}%;--color:{SEGMENT_COLORS[key]};--text-color:{SEGMENT_TEXT[key]}" '
                         f'title="{title}" aria-label="{title}">{shown}</div>')
        return f'<div class="fila-mosaic">{"".join(cells)}</div>'
    shares = [sum(counts[key] for key, _ in row) / total for row in rows]
    mosaic = (f'<div class="mosaic-segments" style="--row-one:{shares[0]}fr;--row-two:{shares[1]}fr">'
              + ''.join(row_markup(row) for row in rows) + '</div>')
    legend = ''.join(f'<li><span style="--color:{SEGMENT_COLORS[key]}"></span>{label} · {number(counts[key])} · '
                     f'{percent(100 * counts[key] / total)}</li>' for key, label in items)
    return ('<div role="group" aria-label="Mosaic proporcional de les reserves per segment">' + mosaic
            + '</div><ul class="llegenda-mosaic">' + legend + '</ul>'
            + f'<p class="peu-mosaic">Percentatge sobre les {number(total)} reserves filtrades. El mosaic representa el volum de reserves; les taxes de cancel·lació es comparen més endavant.</p>')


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
    rows = [(SEGMENTS[key], number(counts[key]), percent(100 * counts[key] / total), definitions[key]) for key in SEGMENTS]
    return table("Vuit segments comercials de la mostra filtrada", ("Segment", "Reserves", "Pes", "Què identifica"), rows)


def discovery(pairs):
    segment_keys = ("Groups", "Online TA")
    labels = [SEGMENTS[key] for key in segment_keys]
    traces = []
    for segment, label in zip(segment_keys, labels):
        pair = pairs[segment]
        traces.append({"type": "scatter", "mode": "lines", "x": [float(pair[0].percent), float(pair[1].percent)],
                       "y": [label, label], "line": {"color": "#a9b2ad", "width": 4},
                       "hoverinfo": "skip", "showlegend": False})
    for hotel, symbol, position in ((HOTELS[0], "square", "top center"), (HOTELS[1], "diamond", "bottom center")):
        points = []
        for segment, label in zip(segment_keys, labels):
            rate = pairs[segment][HOTELS.index(hotel)]
            points.append((float(rate.percent), label, f"{label}<br>{hover_rate(hotel, rate)}"))
        traces.append(series(HOTEL_NAMES[hotel], points, HOTEL_COLORS[hotel], kind="scatter", mode="markers+text",
                             marker={"color": HOTEL_COLORS[hotel], "size": 12, "symbol": symbol,
                                     "line": {"color": "#fffefa", "width": 1.5}},
                             text=[percent(pairs[s][HOTELS.index(hotel)].percent) for s in segment_keys],
                             textposition=position, textfont={"size": 12, "color": "#17362f"}, cliponaxis=False))
    graphics = plot(traces, {
        "showlegend": True, "legend": {"orientation": "h", "x": 0, "y": 1.14},
        "margin": {"t": 55, "r": 32, "b": 50, "l": 132}, "height": 390,
        "xaxis": {"range": [0, 100], "tickvals": [0, 20, 40, 60, 80, 100],
                  "ticktext": ["0 %", "20 %", "40 %", "60 %", "80 %", "100 %"],
                  "title": {"text": "Taxa de cancel·lació"}, "showgrid": True},
        "yaxis": ordered_axis(labels, tickfont={"size": 13}),
    })
    rows = [(SEGMENTS[s], *(rate_cell(rate) for rate in pairs[s])) for s in segment_keys]
    group_gap = number(pairs["Groups"][0].percent - pairs["Groups"][1].percent, 1)
    online_gap = number(pairs["Online TA"][1].percent - pairs["Online TA"][0].percent, 1)
    return (chart("taxes-segments", None, graphics,
                  "La forma i el color identifiquen cada hotel. L’escala comuna va del 0 al 100 %. "
                  "Les diferències en punts percentuals es calculen abans d’arrodonir les taxes.", rows,
                  ("Segment", *RATE_HEADINGS), summary="Consulta les taxes i els recomptes",
                  aria_label="Taxes de cancel·lació connectades per segment")
            + f'<div class="anotacions-troballa"><p><strong>Grups</strong><span>{group_gap} punts percentuals més a l’hotel urbà.</span></p>'
            + f'<p><strong>Agències en línia</strong><span>{online_gap} punts percentuals més al complex turístic.</span></p></div>'
            + '<p class="revelacio-relat">Dins del mateix tram d’antelació de 181 dies o més, l’hotel amb la taxa de cancel·lació més alta varia segons el segment comercial. La diferència global entre els hotels amaga comportaments diferents dins dels segments.</p>')


def long_other_summary(segment_rates):
    totals = segment_totals(segment_rates, LONG_BAND)
    included = ("Direct", "Corporate", "Aviation", "Complementary", "Undefined")
    return "La resta de segments agrupa " + ", ".join(f"{SEGMENTS[k].lower()} ({number(totals[k])})" for k in included if totals[k]) + "."


def sections(data):
    rates, segments = data["cancellations"], data["segment_rates"]
    pairs = {key: tuple(segments.get((key, LONG_BAND, hotel)) for hotel in HOTELS) for key in SEGMENTS}
    long_total = sum(rates[hotel, LONG_BAND].total for hotel in HOTELS)
    global_total = data["total"]
    global_segment_counts = segment_totals(segments)
    long_segment_counts = segment_totals(segments, LONG_BAND)
    global_cards = ''.join(
        f'<div class="xifra-hotel" style="--hotel-color:{HOTEL_COLORS[hotel]}"><span class="etiqueta-taxaglobal">Taxa global de cancel·lació</span>'
        f'<dt>{HOTEL_NAMES[hotel]}</dt><dd>{percent(rates[hotel, "total"].percent)}<small>{number(rates[hotel, "total"].canceled)} cancel·lades de {number(rates[hotel, "total"].total)} reserves</small></dd></div>'
        for hotel in HOTELS)
    overall_gap = number(gap(rates, "total"), 1)
    long_gap = number(gap(rates, LONG_BAND), 1)
    lead_days = (date(2016, 8, 1) - date(2016, 2, 1)).days
    months_in_sample = (data["last"].year - data["first"].year) * 12 + data["last"].month - data["first"].month + 1
    global_groups_share = percent(100 * global_segment_counts["Groups"] / global_total)
    long_groups_share = percent(100 * long_segment_counts["Groups"] / long_total)
    focus_share = percent(100 * (long_segment_counts["Groups"] + long_segment_counts["Online TA"]) / long_total)
    return_relevance = "Per als responsables de gestió hotelera i comercial, aquests resultats mostren el valor d'analitzar la cancel·lació de manera segmentada. Les taxes globals poden ocultar comportaments diferents, fins i tot dins d'un mateix tram d'antelació. Analitzar els dos factors conjuntament permet identificar en quins segments es concentren les diferències."
    return (
        ("context", "Quines reserves analitzem?",
         '<div class="geografia-hotels">'
         f'<article class="fitxa-hotel fitxa-hotel-urba"><img src="assets/lisboa.jpg" alt="Panoràmica urbana de Lisboa, amb edificis històrics i teulades de la ciutat." loading="lazy"><p class="lloc-foto">Lisboa</p><h3>Hotel urbà</h3><p class="reserves-hotel">{number(rates[HOTELS[0], "total"].total)} reserves</p></article>'
         '<figure class="mapa-portugal"><img src="assets/portugal-continental.svg" alt="Mapa amb la silueta de Portugal continental. Lisboa és al sud-oest i l’Algarve al litoral sud."><figcaption>Portugal continental<br><small>Geometria: <a href="https://www.naturalearthdata.com/">Natural Earth</a>, domini públic</small></figcaption></figure>'
         f'<article class="fitxa-hotel fitxa-hotel-algarve"><img src="assets/algarve.jpg" alt="Costa de l’Algarve, amb penya-segats i platja a la regió de Lagos." loading="lazy"><p class="lloc-foto">Algarve</p><h3>Complex turístic</h3><p class="reserves-hotel">{number(rates[HOTELS[1], "total"].total)} reserves</p></article>'
         '<p class="credit-fotos">Imatges il·lustratives dels dos entorns geogràfics. Lisboa: <a href="https://commons.wikimedia.org/wiki/File:Lisbon_cityscape_(22341918126).jpg">Bex Walton</a>, <a href="https://creativecommons.org/licenses/by/2.0/">CC BY 2.0</a>. Algarve: <a href="https://commons.wikimedia.org/wiki/File:Images_from_Algarve_in_Portugal_15.jpg">Øyvind Holmstad</a>, <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>. Imatges redimensionades i retallades.</p>'
         '</div>'
         f'<div class="indicadors-mostra"><div><strong>{number(global_total)}</strong><span>Reserves analitzades</span><small>Mostra filtrada</small></div><div><strong>{number(months_in_sample)} mesos</strong><span>Període analitzat</span><small>{period_text(data["first"],data["last"])}</small></div><div><strong>{number(len(HOTELS))}</strong><span>Hotels</span><small>Lisboa i Algarve</small></div></div>'
         '<p>El conjunt de dades recull reserves de dos establiments portuguesos, incloses les que finalment es van cancel·lar. Cada registre correspon a una reserva. Per entendre les diferències de cancel·lació entre els hotels, analitzem amb quants dies d\'antelació es va fer, quin segment comercial tenia assignat i quin va ser el seu resultat.</p>'
         '<p class="font-dades">Font: <cite>Hotel booking demand datasets</cite>. Consulta els <a href="metode/index.html#fonts-i-preparacio">criteris de preparació i filtratge</a>.</p>'
         '<div class="fitxa-reserva"><h3>Què vol dir reservar amb antelació?</h3><p class="etiqueta-exemple">Exemple il·lustratiu</p>'
         '<div class="dates-reserva"><div><strong>Data de reserva</strong><span>1 de febrer de 2016</span></div>'
         f'<div class="temps-antelacio"><b>{lead_days} dies</b><span>d’antelació</span></div>'
         '<div><strong>Arribada prevista</strong><span>1 d’agost de 2016</span></div></div>'
         '<ul><li><b>Hotel</b> · urbà</li><li><b>Segment comercial</b> · grups</li><li><b>Estat</b> · No cancel·lada</li></ul>'
         f'<p>L’antelació és el nombre de dies que transcorren entre la data en què es fa la reserva i la data d’arribada prevista. En aquest exemple, la reserva s’ha fet amb {number(lead_days)} dies d’antelació.</p></div>'
         '<div class="mosaic-bloc"><h3>Quins segments tenen més reserves?</h3>'
         '<p>Cada reserva té una etiqueta comercial. Algunes descriuen la intermediació, com les agències en línia, i d’altres identifiquen un tipus de reserva, com els grups o les empreses. Aquesta classificació permet comparar el comportament de les reserves dins de cada segment.</p>'
         + segment_mosaic(segments, global_total)
         + '<p>Les agències en línia concentren gairebé la meitat de totes les reserves, seguides de les agències fora de línia i els operadors turístics, i dels grups.</p>'
         + details("Consulta la definició i el recompte dels vuit segments", glossary(segments, global_total))
         + '<p class="taxa-definicio">La taxa de cancel·lació és el percentatge de reserves cancel·lades sobre el total de reserves del mateix grup.</p></div>'
        ),
        ("evidencia", "Una primera diferència entre els dos hotels",
         '<p>En el conjunt de les reserves analitzades, l’hotel urbà presenta una taxa de cancel·lació superior a la del complex turístic.</p>'
         + f'<dl class="xifres-relat">{global_cards}</dl>'
         + f'<div class="bretxa-global"><strong>{overall_gap} punts percentuals</strong><span>Diferència global entre els dos hotels</span></div>'
         + '<p class="transicio-relat">Aquesta diferència es manté quan comparem les reserves dins de cada tram d’antelació?</p>'
         + '<h3>En quin tram s’eixampla la bretxa?</h3>' + lead_chart(rates)
         + f'<p class="interpretacio-relat">L’hotel urbà presenta una taxa de cancel·lació superior en tots els trams d’antelació. La diferència és especialment pronunciada en les reserves fetes amb 181 dies o més, en què la taxa arriba al {percent(rates[HOTELS[0],LONG_BAND].percent)} a l’hotel urbà i al {percent(rates[HOTELS[1],LONG_BAND].percent)} al complex turístic.</p>'
         + f'<div class="bretxa-maxima"><strong>{long_gap} punts percentuals</strong><span>La bretxa més gran dels cinc trams d’antelació.</span></div>'
         + '<p class="transicio-relat">Quines reserves hi ha en aquest tram i com es distribueixen entre els segments comercials?</p>'),
        ("panoramica", "Com canvia la composició de les reserves?",
         f'<p>De les {number(global_total)} reserves analitzades, {number(long_total)} es van fer amb 181 dies o més d’antelació. Aquest subconjunt presenta una composició comercial diferent de la del conjunt global.</p>'
         + composition(global_total, long_total, global_segment_counts, long_segment_counts)
         + f'<div class="canvi-composicio" style="--segment-color:{SEGMENT_COLORS["Groups"]}"><span class="titol-canvi">Pes dels grups</span><div class="canvi-pes"><div><strong>{global_groups_share}</strong><small>Totes les reserves</small></div><i aria-hidden="true">→</i><div><strong>{long_groups_share}</strong><small>Tram de 181 dies o més</small></div></div></div>'
         + '<p>Els grups tenen més del doble de pes relatiu en les reserves de llarga antelació que en el conjunt global.</p>'
         + f'<p>Grups i agències en línia són els dos segments amb més volum en aquest tram i, conjuntament, concentren el {focus_share} de les reserves.</p>'
         + '<p class="transicio-relat">Ara que coneixem la composició de les reserves de llarga antelació, podem examinar si els dos hotels presenten les mateixes diferències dins de cada segment.</p>'
         + '<h3>La bretxa varia segons el segment</h3>' + segment_chart(pairs)
         + '<p>Les diferències entre els hotels són especialment pronunciades en els grups i les agències fora de línia. En les reserves directes i les d’agències en línia, la taxa de cancel·lació és superior al complex turístic, tot i que la diferència és reduïda en les reserves directes.</p>'
         + '<p>Ens centrarem en els grups i les agències en línia perquè són els dos segments més presents en les reserves de llarga antelació i mostren dos comportaments diferents.</p>'),
        ("comprovacio", "L’ordre dels hotels canvia segons el segment",
         '<p class="subtitol-grafic">Reserves fetes amb 181 dies o més d’antelació</p>' + discovery(pairs)),
        ("conclusio", "Conclusió",
         '<div class="tancament-relat"><p class="missatge-final">La diferència de cancel·lació entre els dos hotels és especialment gran en les reserves de llarga antelació i canvia de sentit segons el segment comercial.</p>'
         f'<div class="recorregut-final"><article><span>Punt de partida</span><strong>{overall_gap} pp</strong><p>Bretxa global entre els hotels</p></article>'
         f'<article><span>Aprofundiment</span><strong>{long_gap} pp</strong><p>Bretxa en reserves amb 181 dies o més</p></article>'
         '<article><span>Descobriment</span><strong>Canvi de sentit</strong><p>La taxa més alta correspon a un hotel diferent segons el segment</p></article></div>'
         f'<p>{return_relevance}</p>'
         '<p class="limitacio-relat">Els resultats descriuen dos establiments concrets durant el període 2015–2017. Les relacions observades són descriptives i poden estar associades a altres característiques de les reserves.</p>'
         '<a class="enllac-relat" href="exploracio/index.html#contrast-cancel-lacio">Veure l’anàlisi completa a Exploració</a></div>'),
    )
