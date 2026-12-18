"""Contingut metodològic i de disseny de la PAC 3."""

from html import escape

from content.exploracio import (
    BIG_IDEA_FINAL, CITY, RESORT, HOTEL_COLORS, HOTEL_NAMES, LEAD_BANDS, MIN_GROUP,
    number, percent, signed, gap,
)
from src.analysis.exploracio import HOTELS
from src.presentation.grafics import details, table


DESCRIPTION = (
    "De l'exploració de les dades a la construcció d'una història visual: "
    "metodologia, decisions de disseny i revisió crítica del procés."
)


def storyboard():
    """Primera versió del guió, conservada com a registre de procés."""
    vignettes = (
        ("Context global", "Estableix la diferència inicial de cancel·lació entre els hotels.",
         '<div>Urbà<b>42,2 %</b></div><div>Complex<b>28,1 %</b></div>'),
        ("Antelació", "Justifica per què s’obre el tram de 181 dies o més.",
         '<div>0–7 dies<b>5,9 punts</b></div><div>181 dies o més<b>22,5 punts</b></div>'),
        ("Segment", "En les reserves fetes amb 181 dies o més d’antelació, l’urbà té la taxa més alta en grups (83,0 % davant del 43,6 % del complex). En agències en línia, la taxa és més alta al complex (56,7 % davant del 52,0 % de l’urbà).",
         '<div class="mini-parella"><strong>Grups</strong><div class="mini-barres">'
         '<div class="mini-barra mini-urbana mini-83"><span>Urbà</span><i></i></div>'
         '<div class="mini-barra mini-complex mini-44"><span>Complex</span><i></i></div></div></div>'
         '<div class="mini-parella"><strong>Agències en línia</strong><div class="mini-barres">'
         '<div class="mini-barra mini-urbana mini-52"><span>Urbà</span><i></i></div>'
         '<div class="mini-barra mini-complex mini-57"><span>Complex</span><i></i></div></div></div>'),
        ("Conclusió", "La bretxa canvia segons l’antelació i el segment comercial.",
         '<div class="mini-conclusio"><b>Mira l’antelació i el segment</b>'
         '<span>En reserves fetes amb 181 dies o més, l’hotel urbà té més cancel·lacions que el complex en grups '
         '(83,0 % davant de 43,6 %). En agències en línia, la taxa és més alta al complex '
         '(56,7 % davant de 52,0 % a l’urbà).</span></div>'),
    )
    cards = "".join(
        f'<li><h3>{escape(title)}</h3><div class="mini-guio" aria-hidden="true">{sketch}</div><p>{escape(purpose)}</p></li>'
        for title, purpose, sketch in vignettes
    )
    return f'<ol class="vinyetes-guio">{cards}</ol><p>Python permet reutilitzar els càlculs verificats a Exploració, Plotly mostra les taxes i els seus denominadors, i el web estàtic permet llegir la història de dalt a baix i enllaçar amb l’evidència.</p>'


def _n(value):
    return number(value)


def _table(caption, headings, rows):
    return table(caption, headings, rows)


def _filter_table(data):
    previous = data["original_total"]
    labels = (
        "Adults < 5",
        "Infants < 5 i nadons < 5 (per separat)",
        "ADR > 0 € i < 1.000 €",
        "Almenys una persona i almenys una nit",
    )
    rows = []
    for index, (label, kept) in enumerate(zip(labels, data["filter_counts"]), 1):
        excluded = previous - kept
        criterion = (
            f"{label}; assignació de zero als {_n(data['missing_children'])} valors absents de `children`"
            if index == 2 else label
        )
        rows.append((str(index), escape(criterion), _n(kept), _n(excluded)))
        previous = kept
    return _table("Aplicació seqüencial dels filtres", ("Pas", "Criteri aplicat", "Registres conservats", "Exclosos en el pas"), rows)


def _filters_diagram(data):
    city = data["hotel_totals"][CITY]
    resort = data["hotel_totals"][RESORT]
    return (
        '<figure class="diagrama-filtratge" aria-labelledby="titol-filtratge">'
        '<figcaption id="titol-filtratge">De la mostra original a la mostra analitzada</figcaption>'
        f'<div class="mostra-pas"><span>Reserves originals</span><strong>{_n(data["original_total"])}</strong><small>{_n(data["original_columns"])} variables</small></div>'
        '<div class="filtre-fletxa" aria-hidden="true">↓ <span>Preparació i quatre filtres seqüencials</span></div>'
        f'<div class="mostra-pas mostra-final"><span>Reserves analitzades</span><strong>{_n(data["total"])}</strong><small>{_n(data["original_total"] - data["total"])} reserves excloses</small></div>'
        f'<div class="repartiment-hotels"><div style="--hotel:{HOTEL_COLORS[CITY]}"><span>{escape(HOTEL_NAMES[CITY])}</span><strong>{_n(city)}</strong></div>'
        f'<div style="--hotel:{HOTEL_COLORS[RESORT]}"><span>{escape(HOTEL_NAMES[RESORT])}</span><strong>{_n(resort)}</strong></div></div>'
        '</figure>'
    )


def _formula(label, numerator, denominator, result, operator="÷", multiply=True):
    multiplier = '<b>×</b>' if multiply else ""
    return (f'<article class="formula-metode"><h4>{label}</h4>'
            f'<p><span>{numerator}</span><b>{operator}</b><span>{denominator}</span>'
            f'{multiplier}<strong>{result}</strong></p></article>')


def _reweight(data):
    check = data["cancel_comparable"]["Mostra filtrada"][MIN_GROUP]
    city_obs = check["hotels"][CITY]["observed"].percent
    resort_obs = check["hotels"][RESORT]["observed"].percent
    observed = city_obs - resort_obs
    weighted = check["hotels"][CITY]["weighted"] - check["hotels"][RESORT]["weighted"]
    rows = []
    for hotel in HOTELS:
        values = check["hotels"][hotel]
        coverage = values["observed"].total
        weight = values["weighted"]
        rows.append((HOTEL_NAMES[hotel],
                     f'{percent(values["observed"].percent)} ({_n(coverage)} reserves)',
                     f'{percent(weight)}',
                     f'{_n(coverage)} de {_n(values["total"])} ({percent(100 * coverage / values["total"])})'))
    thresholds = data["cancel_comparable"]["Mostra filtrada"]
    gaps = [thresholds[n]["hotels"][CITY]["weighted"] - thresholds[n]["hotels"][RESORT]["weighted"] for n in (30, 50, 100)]
    return (
        '<p>Els dos hotels tenen distribucions diferents entre trams d’antelació i segments comercials. '
        'Per explorar fins a quin punt aquesta composició s’associa amb la bretxa global, s’ha calculat una comparació reponderada.</p>'
        '<p>Per a cada combinació comparable de segment i tram, es calcula una taxa per hotel. A continuació, '
        's’aplica a tots dos hotels el mateix pes: la proporció conjunta de reserves d’aquella cel·la dins del total de referència.</p>'
        '<p class="formula-reponderacio"><strong>Taxa reponderada de l’hotel</strong> = Σ (taxa de cancel·lació de cada cel·la × pes conjunt de la cel·la)</p>'
        f'<div class="bretxes-reponderades"><div><span>Bretxa observada</span><strong>{number(observed, 1)} pp</strong><small>Composició pròpia de cada hotel</small></div>'
        f'<i aria-hidden="true">→</i><div><span>Bretxa reponderada</span><strong>{number(weighted, 1)} pp</strong><small>Mateixos pesos de referència</small></div></div>'
        f'<p>Mostra filtrada; llindar de {MIN_GROUP} reserves per hotel i cel·la. La referència comuna suma {_n(check["total_reference"])} reserves distribuïdes entre les cel·les elegibles.</p>'
        + _table("Cobertura observada i taxa reponderada", ("Hotel", "Taxa observada", "Taxa reponderada", "Cobertura de les cel·les"), rows)
        + f'<p>Amb llindars de 30, 50 i 100 reserves, la bretxa reponderada queda entre {number(min(gaps), 1)} i {number(max(gaps), 1)} punts. '
        'La bretxa es redueix amb una composició comuna, però continua present. És una comparació descriptiva de variables observades; '
        'altres característiques de les reserves poden continuar diferint entre hotels.</p>'
        '<p><a href="../exploracio/index.html#robustesa-cancel-lacio">Consulta les taules completes de sensibilitat a Exploració.</a></p>'
    )


def _mini(title, labels, kind="mini-cols"):
    pieces = "".join(f'<span>{escape(label)}</span>' for label in labels)
    return f'<div class="miniatura-metode {kind}" role="img" aria-label="Miniatura esquemàtica: {escape(title)}">{pieces}</div>'


def _final_storyboard(data):
    city_total = data["hotel_totals"][CITY]
    resort_total = data["hotel_totals"][RESORT]
    rates = data["cancellations"]
    long_rates = data["segment_rates"]
    city_global = percent(rates[CITY, "total"].percent)
    resort_global = percent(rates[RESORT, "total"].percent)
    long_gap = gap(rates, LEAD_BANDS[-1])
    total_gap = rates[CITY, "total"].percent - rates[RESORT, "total"].percent
    groups_gap = long_rates["Groups", LEAD_BANDS[-1], CITY].percent - long_rates["Groups", LEAD_BANDS[-1], RESORT].percent
    online_gap = long_rates["Online TA", LEAD_BANDS[-1], CITY].percent - long_rates["Online TA", LEAD_BANDS[-1], RESORT].percent
    scenes = (
        ("Context geogràfic", "Quines reserves analitzem?", "Situar els establiments i presentar la dimensió, la naturalesa i la cobertura de les dades.", "../index.html#context", "Lisboa · Portugal · Algarve", "Mapa de Portugal, fotografies i indicadors del conjunt de dades.", None),
        ("Comprensió de les variables", "Què vol dir reservar amb antelació i què són els segments?", "Introduir els conceptes necessaris per llegir les comparacions posteriors.", "../index.html#context", "Reserva ─ 182 dies ─ Arribada", "Línia temporal de la reserva i mosaic proporcional dels segments.", "Consulta desplegable de les definicions i els recomptes dels segments."),
        ("Plantejament del problema", "En quin tram s’eixampla més la diferència?", "Establir el contrast global i identificar el tram de 181 dies o més.", "../index.html#evidencia", f"{city_global} · {resort_global} · màxim {number(long_gap, 1)} pp", "Targetes de taxes globals i barres horitzontals per tram d'antelació.", "Consulta de taxes, recomptes i denominadors mitjançant tooltips i taules."),
        ("Composició", "Com canvia la composició comercial al tram llarg?", "Justificar el pas de l’antelació al detall per segment.", "../index.html#panoramica", "Mostra global ↔ tram llarg", "Dues barres apilades al 100 % i anotació del pes dels grups.", "Consulta dels percentatges i recomptes de cada mostra."),
        ("Context de la troballa", "La diferència es manté en tots els segments comparables?", "Mostrar magnitud i sentit de les bretxes abans de focalitzar dos segments.", "../index.html#bretxa-segments", "− ← 0 → +", "Gràfic de barres divergents amb origen a zero.", "Consulta de les taxes i els denominadors dels segments comparables."),
        ("Revelació", "Quin hotel té la taxa més alta dins de cada segment?", "Revelar que l’ordre canvia: urbà en grups i complex en agències en línia.", "../index.html#taxes-segments", "Grups · agències en línia", f"Gràfic de punts connectats amb una escala comuna del 0 al 100 %.", "Consulta de les taxes exactes i els recomptes de cada hotel i segment."),
        ("Conclusió", "Què aporta la troballa a la lectura global?", "Sintetitzar el resultat i delimitar-ne l’abast descriptiu.", "../index.html#conclusio", f"{number(total_gap, 1)} pp → {number(long_gap, 1)} pp → canvi de sentit", "Composició visual dels tres descobriments principals.", "Enllaç a l’anàlisi completa d'Exploració."),
    )
    cards = []
    for index, (title, question, role, href, visual, resource, interaction) in enumerate(scenes, 1):
        interaction_html = f'<p><strong>Interacció</strong> {escape(interaction)}</p>' if interaction else ""
        cards.append(
            f'<li class="vinyeta-metode"><span class="numero-vinyeta">{index:02d}</span><h3>{escape(title)}</h3>'
            f'{_mini(title, visual.split(" · "), "miniatura-" + str(index))}'
            f'<p><strong>Pregunta</strong> {escape(question)}</p><p><strong>Funció</strong> {escape(role)}</p>'
            f'<p><strong>Recurs visual</strong> {escape(resource)}</p>{interaction_html}<a href="{href}">Veure l’escena a Història →</a></li>'
        )
    return '<ol class="guio-final">' + "".join(cards) + '</ol>'


def sections(data):
    city_count = data["hotel_totals"][CITY]
    resort_count = data["hotel_totals"][RESORT]
    rates = data["cancellations"]
    total_gap = rates[CITY, "total"].percent - rates[RESORT, "total"].percent
    long_gap = gap(rates, LEAD_BANDS[-1])
    reweighted = data["cancel_comparable"]["Mostra filtrada"][MIN_GROUP]
    observed_gap = reweighted["hotels"][CITY]["observed"].percent - reweighted["hotels"][RESORT]["observed"].percent
    adjusted_gap = reweighted["hotels"][CITY]["weighted"] - reweighted["hotels"][RESORT]["weighted"]
    long_total = sum(rate.total for (segment, band, _), rate in data["segment_rates"].items() if band == LEAD_BANDS[-1])
    long_rates = data["segment_rates"]
    groups_gap = long_rates["Groups", LEAD_BANDS[-1], CITY].percent - long_rates["Groups", LEAD_BANDS[-1], RESORT].percent
    online_gap = long_rates["Online TA", LEAD_BANDS[-1], CITY].percent - long_rates["Online TA", LEAD_BANDS[-1], RESORT].percent
    weighted_values = [data["cancel_comparable"]["Mostra filtrada"][n]["hotels"][CITY]["weighted"] - data["cancel_comparable"]["Mostra filtrada"][n]["hotels"][RESORT]["weighted"] for n in (30, 50, 100)]
    original_gap_long = data["original_cancellations"][CITY, LEAD_BANDS[-1]].percent - data["original_cancellations"][RESORT, LEAD_BANDS[-1]].percent

    source = (
        '<h3>El conjunt de dades</h3>'
        '<p>L’anàlisi es basa en el conjunt <cite>Hotel booking demand datasets</cite>, publicat per Nuno Antonio, Ana de Almeida i Luis Nunes el 2019. '
        'Les dades recullen reserves de dos establiments hotelers portuguesos: un hotel urbà de Lisboa i un complex turístic de l’Algarve.</p>'
        '<p>Cada observació representa una reserva i conté informació sobre les seves característiques, l’antelació, el segment comercial, la tarifa, els ocupants i el resultat final.</p>'
        f'<dl class="indicadors-metode"><div><dt>Reserves originals</dt><dd>{_n(data["original_total"])}</dd></div><div><dt>Variables</dt><dd>{_n(data["original_columns"])}</dd></div><div><dt>Establiments</dt><dd>2</dd></div><div><dt>Cobertura temporal</dt><dd>26 mesos</dd></div></dl>'
        '<p>Les arribades previstes van de l’1 de juliol de 2015 al 31 d’agost de 2017. El 2016 és l’únic any complet.</p>'
        '<h3>Preparació i control de qualitat</h3>'
        '<p>La preparació reprodueix els criteris del guió d’R de l’assignatura. S’hi van identificar valors extrems en ocupants i tarifa, valors absents en el nombre d’infants i reserves sense persones o sense nits. Els filtres s’apliquen seqüencialment.</p>'
        + _filters_diagram(data) + _filter_table(data)
        + '<p>Els llindars segueixen l’exploració guiada d’R. Assignar zero als quatre valors absents de `children` permet conservar aquestes reserves i és una decisió de tractament. Els apartats següents contrasten la sensibilitat dels resultats als filtres.</p>'
        + '<h3>Variables i transformacions principals</h3>'
        + _table("Variables utilitzades en l’anàlisi", ("Variable", "Significat i ús"), [
            ("hotel", "Identifica l’hotel urbà o el complex turístic."), ("is_canceled", "Indica si la reserva consta com a cancel·lada; s’utilitza per calcular les taxes."),
            ("lead_time", "Dies entre la reserva i l’arribada prevista."), ("market_segment", "Categoria comercial assignada a la reserva."),
            ("adr", "Tarifa diària mitjana, expressada en euros."), ("adults, children, babies", "Nombre d’ocupants; permet comparar reserves de composició diferent."),
            ("Variables de data d’arribada", "Permeten estudiar estacionalitat i agrupar per any, mes o setmana."),
            ("stays_in_week_nights, stays_in_weekend_nights", "Permeten obtenir el nombre total de nits."),
        ])
        + '<p>`market_segment` combina etiquetes comercials de naturalesa diversa. Algunes descriuen la intermediació i d’altres el tipus de demanda, com grups o empreses. Aquesta característica condiciona la interpretació. <a href="../index.html#context">Consulta el mosaic i les definicions dels segments a Història.</a></p>'
        + '<h3>Criteris de càlcul i comparació</h3>'
        + '<div class="formules-metode">'
        + _formula("Taxa de cancel·lació", "reserves cancel·lades", "reserves totals del grup", "100 %")
        + _formula("Bretxa de cancel·lació", "taxa de l’hotel urbà", "taxa del complex turístic", "pp", operator="−", multiply=False)
        + _formula("Pes d’un segment", "reserves del segment", "reserves de la mostra", "100 %")
        + '</div><p>La taxa es calcula sobre totes les reserves del grup. La bretxa és la diferència en punts percentuals: si és positiva, la taxa és més alta a l’urbà; si és negativa, al complex. Els càlculs es fan amb valors originals i s’arrodoneixen en presentar-los; per això, la resta de percentatges visibles pot diferir lleument de la bretxa publicada.</p>'
        + '<h4>Trams d’antelació</h4><ol class="trams-metode"><li><strong>0–7</strong><span>dies</span></li><li><strong>8–30</strong><span>dies</span></li><li><strong>31–90</strong><span>dies</span></li><li><strong>91–180</strong><span>dies</span></li><li><strong>181+</strong><span>dies · extrem obert</span></li></ol>'
        + '<p>L’últim interval agrupa totes les reserves fetes amb almenys 181 dies d’antelació.</p>'
        + '<h4>Criteris de comparabilitat</h4><p>En les comparacions detallades de cancel·lació per segment seleccionades per a la narrativa i en el contrast principal amb composició comuna s’utilitza un llindar mínim de 50 reserves a cadascun dels hotels. Durant l’exploració també es mostren grups amb recomptes inferiors, identificats explícitament per facilitar-ne una interpretació prudent.</p><p>La sensibilitat de la comparació reponderada també s’ha comprovat amb llindars de 30 i 100 reserves. <a href="../exploracio/index.html#contrast-cancel-lacio">Ves als contrastos per segment d’Exploració.</a></p>'
        + details("Com s’ha contrastat la influència de la composició comercial?", _reweight(data))
    )

    audience = (
        '<h3>Objectiu de comunicació</h3><p>L’objectiu de la visualització és explicar com varia la diferència de cancel·lació entre dos establiments hotelers portuguesos segons l’antelació i el segment comercial de les reserves, i mostrar com els resultats globals poden ocultar comportaments diferents.</p>'
        '<h3>Públic destinatari</h3><ul class="public-metode"><li><strong>Gestió hotelera</strong><span>Interpretar indicadors de demanda i cancel·lació.</span></li><li><strong>Àrea comercial</strong><span>Entendre diferències entre canals i tipus de demanda.</span></li><li><strong>Gestió de reserves i d’ingressos</strong><span>Identificar grups que poden requerir una revisió més detallada.</span></li></ul>'
        '<p>El públic coneix l’activitat hotelera, però pot tenir nivells diferents de coneixement estadístic. Per això, la història introdueix les variables gradualment, utilitza percentatges i etiquetes directes i permet aprofundir en denominadors i dades.</p>'
        '<h3>Selecció de la troballa</h3><p>Durant l’exploració es van considerar tres línies: estacionalitat de la tarifa diària, cancel·lació segons antelació i segment, i presència de menors segons l’antelació. La troballa seleccionada passa de la diferència global al tram llarg i després al detall comercial: la magnitud varia i, en alguns segments, també el sentit.</p>'
        '<p><a href="../exploracio/index.html#seleccio-idea-principal">Consulta la comparació i la selecció de les troballes a Exploració.</a></p>'
        '<div class="evolucio-idea"><article><span>Formulació del guió inicial</span><blockquote>La bretxa canvia segons l’antelació i el segment comercial.</blockquote></article>'
        f'<article><span>Formulació final</span><blockquote>{BIG_IDEA_FINAL}</blockquote></article></div>'
        '<p>L’evolució concreta el missatge: l’anàlisi inicial mostrava una diferència global; els contrastos posteriors van identificar una bretxa de 22,5 punts en el tram de 181 dies o més i un canvi de sentit entre grups i agències en línia.</p>'
    )

    story = (
        '<p>El guió ordena les evidències perquè la comprensió avanci del context a la comparació i la conclusió. La proposta inicial es va ampliar per incorporar més context, justificar els passos analítics i donar més força visual a la troballa.</p>'
        + details("Consulta la primera versió del guió gràfic", '<p><strong>Versió inicial · quatre moments:</strong> diferència global, antelació, contrast per segment i conclusió.</p>' + storyboard())
        + '<h3>Storyboard definitiu · set escenes</h3><p>Les miniatures són esquemes del guió; els gràfics finals i les seves dades es consulten a Història.</p>'
        + _final_storyboard(data)
        + '<h3>Què ha canviat durant el disseny?</h3>'
        + _table("Evolució del guió", ("Canvi", "Justificació"), [
            ("Mapa i fotografies", "Situar els dos entorns i establir el context dels hotels."),
            ("Explicació visual de l’antelació", "Introduir una variable clau amb un exemple concret."),
            ("Context dels segments", "Explicar les categories abans d’interpretar-ne els resultats."),
            ("Comparació de composicions", "Justificar amb dades el pas de l’antelació al detall comercial."),
            ("Gràfic divergent", "Mostrar els altres segments comparables i contextualitzar la selecció."),
            ("Punts connectats", "Fer visibles alhora la magnitud de les diferències i el canvi de sentit."),
            ("Conclusió ampliada", "Recuperar evidència, rellevància i límits de la Big Idea."),
        ])
    )

    design = (
        '<p>Les representacions s’han triat segons la comparació que han de facilitar. La jerarquia visual combina context, xifres directes i gràfics amb escales explícites.</p>'
        + _table("Decisions de visualització", ("Element", "Representació", "Motiu"), [
            ("Context geogràfic", "Mapa i fotografies", "Situar Lisboa i l’Algarve sense atribuir als recursos una funció analítica."),
            ("Antelació", "Línia temporal", "Fer comprensible la distància entre reserva i arribada."),
            ("Composició", "Mosaic proporcional", "Comparar volum de categories sense confondre’l amb taxes."),
            ("Taxes globals", "Targetes i barres", "Llegir els valors directament amb denominadors disponibles."),
            ("Composició de mostres", "Barres apilades al 100 %", "Comparar distribucions amb una escala comuna."),
            ("Bretxes per segment", "Barres divergents", "Mostrar signe i magnitud respecte del zero."),
            ("Resultat final", "Punts connectats", "Comparar taxes amb una escala comuna i fer visible l’ordre dels hotels."),
            ("Conclusió", "Seqüència de tres xifres", "Connectar bretxa global, tram llarg i canvi per segment."),
        ])
        + '<h3>Color, escala i precisió</h3><div class="paletes-metode"><div><strong>Hotels</strong><span style="--mostra:#205e52">Hotel urbà · verd</span><span style="--mostra:#ab5233">Complex · terracota</span></div>'
        '<div><strong>Segments comercials</strong><span style="--mostra:#7253A3">Grups</span><span style="--mostra:#316E9F">Agències en línia</span><span style="--mostra:#8999AD">Agències fora de línia</span><span style="--mostra:#66727D">Directe</span><span style="--mostra:#BAC5CE">Empreses</span><span style="--mostra:#E1E6EA">Altres</span></div></div>'
        '<p>Els hotels mantenen verd i terracota; els segments tenen una paleta pròpia per evitar associacions equívoques. Les comparacions de taxes comparteixen escala; les barres divergents tenen zero central i les àrees del mosaic són proporcionals als recomptes. Les etiquetes indiquen unitat i sentit de la bretxa.</p>'
        '<h4>Jerarquia tipogràfica</h4><div class="mostres-tipografia"><p class="mostra-serif">Titulars i missatge · tipografia serif</p><p class="mostra-sans">Etiquetes, dades i explicacions · tipografia sans serif</p></div>'
        '<p>La tipografia serif aporta caràcter editorial als titulars i als missatges principals. La tipografia sans serif facilita la lectura de les dades, les etiquetes dels gràfics i els textos explicatius. La combinació de mides i pesos tipogràfics reforça la jerarquia visual de la narrativa.</p>'
        '<h3>Interacció i accessibilitat</h3>'
        + _table("Funció dels elements interactius", ("Recurs", "Funció"), [
            ("Etiquetes emergents", "Consultar taxes i denominadors sense carregar el text principal."),
            ("Taules de dades", "Oferir una alternativa textual a les figures."),
            ("Glossari", "Consultar les definicions dels segments."),
            ("Índex de pàgina", "Anar directament a una secció."),
            ("Desplegables", "Ampliar la metodologia de reponderació o consultar el guió inicial."),
            ("Enllaços entre pàgines", "Connectar evidència, història i decisions metodològiques."),
        ])
        + '<p>Les taules tenen capçaleres semàntiques; els desplegables natius funcionen amb teclat; les miniatures decoratives s’identifiquen com esquemes, i les conclusions també apareixen en text.</p>'
    )

    tools = (
        _table("Eines i funcions", ("Eina", "Ús", "Per què"), [
            ("R i RStudio", "Exploració guiada inicial i gràfics del guió de l’assignatura.", "Conservar el recorregut exploratori i la cronologia original."),
            ("Python", "Reproducció dels filtres, agregats i contrastos.", "Generar resultats reutilitzables i consistents entre pàgines."),
            ("Plotly.js", "Figures interactives d’Història i Exploració.", "Consultar sèries i valors amb les taules accessibles associades."),
            ("HTML i CSS", "Estructura, estil i composicions visuals.", "Generar pàgines estàtiques amb jerarquia i rutes relatives."),
            ("JavaScript", "Renderització local dels gràfics Plotly.", "Carregar les figures a partir dels agregats incrustats."),
            ("Git i GitHub", "Control de versions i publicació prevista.", "Conservar canvis i facilitar el lliurament web."),
            ("GitHub Pages", "Publicació de la web estàtica.", "Servir les pàgines i els recursos amb rutes relatives."),
        ])
        + '<figure class="arquitectura-metode"><figcaption>Del CSV a la publicació</figcaption><ol><li>CSV original</li><li>Exploració en R <span>i</span> càlculs reproduïbles en Python</li><li>Agregats i contrastos verificats</li><li>Contingut i figures de les tres pàgines</li><li>Web estàtica i publicació</li></ol></figure>'
        + '<p>El web es genera a partir dels resultats analítics i de components de presentació reutilitzables. R conserva l’exploració inicial; Python alimenta la web. Aquesta separació facilita mantenir la correspondència entre dades, gràfics i textos.</p>'
    )

    process = (
        '<p class="introduccio-proces">Aquest apartat documenta com van canviar les interpretacions i com es van revisar les propostes d’anàlisi, disseny i assistència d’IA.</p>'
        '<h3>Fases del projecte</h3><ol class="linia-temporal-metode">'
        + "".join(f'<li><span>{i:02d}</span><strong>{escape(title)}</strong><p>{escape(description)}</p></li>' for i, (title, description) in enumerate((
            ("Comprensió de les dades", "Lectura de les fonts i identificació de les variables."),
            ("Preguntes analítiques", "Formulació de preguntes sobre tarifes, cancel·lacions i composició."),
            ("Exploració en R", "Execució del guió docent i revisió dels resultats inicials."),
            ("Aprofundiment analític", "Comparacions segmentades, cobertura i robustesa."),
            ("Selecció de la troballa", "Comparació de les alternatives i definició de la Big Idea."),
            ("Guió gràfic", "Organització inicial de les evidències i seqüència narrativa."),
            ("Desenvolupament visual", "Construcció web i iteració de gràfics i textos."),
            ("Validació final", "Revisió de la coherència analítica, narrativa i visual."),
        ), 1)) + '</ol>'
        + '<h3>Què s’ha revisat durant l’anàlisi?</h3><div class="revisions-analitiques">'
        + '<article><h4>Tarifa diària i estacionalitat</h4><p><strong>Expectativa inicial</strong> El complex presenta una mediana de tarifa superior a l’estiu.</p><p><strong>Resultat i revisió</strong> La inversió es concreta al juliol i a l’agost dels tres anys disponibles. El 2016 es manté quan es comparen segments comercials amb composició comuna.</p><p><strong>Decisió</strong> Troballa contrastada a Exploració; la història se centra en les cancel·lacions.</p></article>'
        + '<article><h4>Cancel·lació i antelació</h4><p><strong>Expectativa inicial</strong> La bretxa es reduiria en comparar reserves del mateix tram.</p><p><strong>Resultat i revisió</strong> És inferior a la global en quatre trams, però arriba a ' + f'{number(long_gap, 1)} punts amb 181 dies o més. El detall comercial revela patrons oposats.</p><p><strong>Decisió</strong> Troballa escollida: permet seguir el pas del resultat global a l’antelació i al segment.</p></article>'
        + '<article><h4>Antelació i presència de menors</h4><p><strong>Expectativa inicial</strong> Les reserves amb menors tindrien més antelació, sobretot al complex i a l’estiu.</p><p><strong>Resultat i revisió</strong> Al complex, la relació és superior en dos de tres estius; a l’urbà és negativa o nul·la en les comparacions de juliol i agost agrupades per any.</p><p><strong>Decisió</strong> Troballa secundària: depèn del període, l’hotel i el segment.</p></article></div>'
        + '<p><a href="../exploracio/index.html#contrast-cancel-lacio">Consulta les proves detallades a Exploració.</a></p>'
        + '<h3>La IA com a suport a l’aprenentatge i al desenvolupament</h3>'
        + '<p>Durant el desenvolupament del projecte s\'han utilitzat eines d\'intel·ligència artificial generativa com a suport per comprendre conceptes, explorar alternatives metodològiques i narratives, revisar les interpretacions i facilitar la implementació tècnica de la visualització.</p>'
        + '<p>Les propostes s\'han valorat de manera crítica, tenint en compte les evidències disponibles, els objectius de l\'anàlisi i les necessitats del públic destinatari. ChatGPT s\'ha utilitzat com a eina de consulta i reflexió, i Codex, integrat a Visual Studio Code, com a assistent de desenvolupament.</p>'
        + _table("Aportacions de la IA i revisió crítica", ("Àmbit de suport", "Ús de la IA", "Revisió i decisió pròpia"), [
            ("Comprensió de les dades", "Aclariment del significat d'algunes variables i conceptes estadístics.", "Interpretació de les variables en el context de les dades hoteleres i identificació de les limitacions."),
            ("Aprofundiment analític", "Discussió d'alternatives metodològiques i possibles comprovacions addicionals.", "Selecció dels contrastos rellevants, revisió dels resultats i valoració de la solidesa de les troballes."),
            ("Implementació dels càlculs", "Assistència en la programació dels càlculs i les visualitzacions.", "Revisió de la coherència dels resultats amb les dades i els objectius de l'anàlisi."),
            ("Organització narrativa", "Proposta d'alternatives per estructurar la informació.", "Definició del fil conductor, selecció de les evidències i adaptació al públic destinatari."),
            ("Disseny visual", "Exploració d'alternatives de representació gràfica i composició visual.", "Selecció dels gràfics, revisió de la jerarquia visual i incorporació de context."),
            ("Claredat i precisió", "Revisió de textos i detecció de possibles ambigüitats.", "Reformulació de les explicacions per garantir que les conclusions no excedeixin les evidències disponibles."),
            ("Desenvolupament web", "Assistència amb el codi, la interactivitat i les correccions de format.", "Definició dels requisits, revisió de la visualització i refinament iteratiu del resultat."),
        ]).replace('class="marc-taula"', 'class="marc-taula taula-ia"', 1)
        + '<h3>De les propostes inicials a les decisions finals</h3><div class="fitxes-critica">'
        + ''.join(f'<article><h4>{escape(title)}</h4><p><strong>Proposta inicial</strong>{escape(initial)}</p><p><strong>Revisió crítica</strong>{escape(review)}</p><p><strong>Decisió final</strong>{escape(decision)}</p></article>' for title, initial, review, decision in (
            ("Profunditat de l’anàlisi", "Comparar taxes per trams d’antelació.", "La comparació localitza la bretxa, però cal caracteritzar les reserves.", "Afegir segments, recomptes, subtrams i composició comuna."),
            ("Significat dels segments", "Comparar directament grups i agències en línia.", "Les categories descriuen dimensions diferents; cal explicar-les.", "Afegir glossari, mosaic i composicions. Seleccionar segments pel volum i el contrast."),
            ("Coherència cromàtica", "Reutilitzar verd i terracota per hotels i categories.", "Podia associar entitats diferents amb el mateix color.", "Diferenciar paleta d’hotels i paleta comercial."),
            ("Rigor de la conclusió", "Comparar reserves amb antelació similar.", "El tram 181+ és obert i agrupa antelacions diverses.", "Limitar la interpretació al tram i descriure associacions, no causes."),
        ))
        + '</div>'
    )

    validation_rows = [
        ("Dimensions originals", f'{_n(data["original_total"])} files i {_n(data["original_columns"])} columnes'),
        ("Mostra filtrada", f'{_n(data["total"])} reserves'),
        ("Hotel urbà", f'{_n(city_count)} reserves'),
        ("Complex turístic", f'{_n(resort_count)} reserves'),
        ("ADR mitjana", f'{number(data["adr_mean"], 2)} €'),
        ("ADR mediana", f'{number(data["adr_median"], 2)} €'),
        ("Taxa global · urbà", percent(rates[CITY, "total"].percent)),
        ("Taxa global · complex", percent(rates[RESORT, "total"].percent)),
        ("Bretxa global", f'{number(total_gap, 1)} pp'),
        ("Reserves amb 181 dies o més", f'{_n(long_total)}'),
        ("Bretxa · 181 dies o més", f'{number(long_gap, 1)} pp'),
        ("Bretxa · Grups · tram llarg", f'{signed(groups_gap)} pp'),
        ("Bretxa · Agències en línia · tram llarg", f'{signed(online_gap)} pp'),
    ]
    robustness = [
        ("Mostra original i filtrada", f'La bretxa al tram 181+ es manté: {number(original_gap_long, 1)} pp a l’original i {number(long_gap, 1)} pp a la filtrada.'),
        ("Llindars de 30, 50 i 100", f'La bretxa reponderada queda entre {number(min(weighted_values), 1)} i {number(max(weighted_values), 1)} pp.'),
        ("Composició comuna · llindar 50", f'La bretxa observada de {number(observed_gap, 1)} pp passa a {number(adjusted_gap, 1)} pp.'),
        ("Subtrams del tram llarg", "El contrast de grups persisteix; en agències en línia la magnitud varia i el subtram 366+ té pocs casos."),
    ]
    validation = (
        '<h3>Comprovació dels resultats</h3><p>La implementació en Python reprodueix els criteris de preparació del guió d’R. Els controls següents es calculen a partir dels agregats que alimenten el web.</p>'
        + _table("Controls analítics", ("Comprovació", "Resultat calculat"), validation_rows)
        + '<h3>Contrast de robustesa</h3><p>S’ha comprovat la sensibilitat als filtres, al nombre mínim de reserves per grup i a la composició comercial.</p>'
        + _table("Robustesa de la troballa", ("Contrast", "Resultat"), robustness)
        + '<p>Aquests contrasts delimiten la interpretació i recorden que cada comparació s’ha de llegir amb la seva cobertura i els denominadors. <a href="../exploracio/index.html#robustesa-cancel-lacio">Consulta les proves completes a Exploració.</a></p>'
        + '<h3>Revisió visual i funcional</h3>'
        + _table("Controls executats en aquesta iteració", ("Àmbit", "Resultat"), [
            ("Correspondència entre dades i contingut", "Valors generats des dels agregats analítics compartits."),
            ("Generació de pàgines", "Executada amb `python -m scripts.build`."),
            ("Rutes, fragments, idioma i estructura", "Executada amb `python -m scripts.check`."),
            ("Navegació amb teclat i renderització visual", "No revisades al navegador en aquesta iteració."),
            ("Adaptació a diferents mides", "No comprovada en aquesta iteració."),
        ])
        + '<h3>Abast i limitacions</h3>'
        + _table("Limitacions de la interpretació", ("Limitació", "Implicació"), [
            ("Dos establiments concrets", "Abast geogràfic i empresarial limitat."),
            ("Període 2015–2017", "El comportament actual de les reserves pot haver evolucionat."),
            ("Anàlisi observacional", "Les relacions són descriptives i no demostren causalitat."),
            ("Trams d’antelació amplis", "Un tram pot incloure reserves amb dies d’antelació força diferents."),
            ("Variables addicionals", "Polítiques de cancel·lació, dipòsits i altres factors poden estar associats als resultats."),
            ("Classificació comercial", "Els segments barregen intermediació i tipus de demanda."),
            ("Grups amb pocs casos", "Algunes comparacions tenen suport empíric reduït i s’han de llegir amb els recomptes."),
            ("Preparació de la mostra", "Els filtres i el tractament dels valors absents condicionen la mostra final."),
        ])
        + '<p>La visualització identifica patrons en aquests dos establiments i ofereix una base descriptiva per formular noves preguntes sobre el comportament de les reserves.</p>'
    )

    references = (
        '<h3>Fonts de dades i bibliografia acadèmica</h3><ol class="referencies-metode">'
        '<li>Antonio, N., Almeida, A. de, i Nunes, L. (2019). <cite>Hotel booking demand datasets</cite>. <em>Data in Brief, 22</em>, 41–49. <a href="https://doi.org/10.1016/j.dib.2018.11.126">doi:10.1016/j.dib.2018.11.126</a><p>Font del conjunt de dades i descripció de les variables i reserves.</p></li>'
        '<li>Ramos, C. M. Q., Ashqar, R. I., i Contreiras, A. (2025). <cite>Design of Dashboards for CRM Associated with Health and Wellbeing Tourism</cite>. <em>Lecture Notes in Computer Science, 15376</em>, 154–172. <a href="https://doi.org/10.1007/978-3-031-76809-5_12">doi:10.1007/978-3-031-76809-5_12</a><p>Referència de l’assignatura sobre visualització de dades hoteleres i gestió comercial.</p></li>'
        '<li>Minguillón, J. (2026). <cite>Visual analytics of hotel bookings data</cite>. Guió d’R de l’assignatura, UOC.</li>'
        '</ol>'
        '<p><a href="https://gitlab.com/UOC/eimt/datascience/MUCD/VD/hotel-bookings">Repositori de dades de l’assignatura a GitLab</a>.</p>'
        '<h3>Documentació tècnica</h3>'
        + _table("Documentació de les eines emprades", ("Recurs", "Documentació"), [
            ("R", '<a href="https://www.r-project.org/">r-project.org</a>'), ("RStudio", '<a href="https://posit.co/download/rstudio-desktop/">Posit RStudio</a>'),
            ("ggplot2", '<a href="https://ggplot2.tidyverse.org/">ggplot2</a>'), ("Python", '<a href="https://docs.python.org/">docs.python.org</a>'),
            ("Plotly.js", '<a href="https://plotly.com/javascript/">Plotly JavaScript</a>'), ("HTML i CSS", '<a href="https://developer.mozilla.org/">MDN Web Docs</a>'),
            ("GitHub Pages", '<a href="https://docs.github.com/pages">Documentació de GitHub Pages</a>'),
        ])
        + '<h3>Recursos visuals</h3><ul class="referencies-metode">'
        '<li>Fotografia de Lisboa: <a href="https://commons.wikimedia.org/wiki/File:Lisbon_cityscape_(22341918126).jpg">Bex Walton</a>, <a href="https://creativecommons.org/licenses/by/2.0/">CC BY 2.0</a>.</li>'
        '<li>Fotografia de l’Algarve: <a href="https://commons.wikimedia.org/wiki/File:Images_from_Algarve_in_Portugal_15.jpg">Øyvind Holmstad</a>, <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>.</li>'
        '<li>Geometria del mapa: <a href="https://www.naturalearthdata.com/">Natural Earth</a>, domini públic.</li>'
        '</ul><p>Les fotografies utilitzades a Història s’han redimensionat i retallat.</p>'
    )

    return (
        ("fonts-i-preparacio", "Fonts i preparació de les dades", source),
        ("objectiu-i-public", "Objectiu, públic i Big Idea", audience),
        ("storyboard-i-decisions", "Guió gràfic i evolució", story),
        ("decisions-de-disseny", "Decisions de visualització i disseny", design),
        ("seleccio-eines", "Selecció d’eines", tools),
        ("proces-i-ia", "Procés, ús de la IA i revisió", process),
        ("limitacions-i-proces", "Validació i limitacions", validation),
        ("referencies", "Referències", references),
    )
