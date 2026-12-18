"""Genera les tres pàgines estàtiques de la PAC 3."""

from html import escape
from pathlib import Path
from posixpath import relpath
from shutil import copyfile

from content.exploracio import sections as exploration_sections
from content.historia import DESCRIPTION, TITLE, introduction, sections as story_sections
from content.metode import storyboard
from src.analysis.exploracio import aggregate


ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
EXPLORATION = "exploracio/index.html"
PLOTLY = "plotly-cartesian-3.3.0.min.js"
SITE_TITLE = "Reserves hoteleres"
STORY_INDEX_LABELS = {
    "context": "Les dades",
    "evidencia": "Antelació",
    "panoramica": "Segments del tram llarg",
    "comprovacio": "Comparació per segment",
    "conclusio": "Conclusió",
}
PAGES = {
    "index.html": (
        "Història",
        DESCRIPTION,
        (),
    ),
    EXPLORATION: (
        "Exploració",
        "De les preguntes inicials al contrast de les troballes sobre tarifes, cancel·lacions i antelació.",
        (),
    ),
    "metode/index.html": (
        "Mètode i procés",
        "Les fonts, els criteris de càlcul i les decisions que guien la visualització.",
        (
            ("fonts-i-preparacio", "Fonts i preparació", "<p>Fonts, cobertura, filtres i criteris de càlcul.</p>"),
            ("storyboard-i-decisions", "Guió gràfic i decisions", storyboard()),
            ("limitacions-i-proces", "Limitacions i procés", "<p>Registre de revisions, ús d’IA i verificació de les aportacions.</p>"),
            ("referencies", "Referències", "<p>Fitxes de les fonts de dades i de disseny.</p>"),
        ),
    ),
}


def render_page(route, title, description, sections):
    page_directory = Path(route).parent.as_posix()
    home_href = escape(relpath("index.html", start=page_directory))
    style_href = escape(relpath("assets/estil.css", start=page_directory))
    scripts = ""
    scaffold = " data-scaffold"
    is_story = route == "index.html"
    if route == EXPLORATION or is_story:
        scaffold = ""
        scripts = "\n".join(
            f'  <script defer src="{escape(relpath(f"assets/{name}", start=page_directory))}"></script>'
            for name in (PLOTLY, "grafics.js")
        )
    cover_class = " capcalera-pagina--portada" if is_story else ""
    page_class = " cos-pagina--historia" if is_story else ""
    page_title = TITLE if is_story else title
    cover_credit = ""
    navigation_items = []
    for destination, (label, _, _) in PAGES.items():
        href = escape(relpath(destination, start=page_directory))
        current = ' aria-current="page"' if destination == route else ""
        navigation_items.append(
            f'        <li><a href="{href}"{current}>{escape(label)}</a></li>'
        )
    navigation = "\n".join(navigation_items)
    section_links = "\n".join(
        f'          <li><a href="#{escape(anchor)}">{escape(STORY_INDEX_LABELS.get(anchor, heading) if is_story else heading)}</a></li>'
        for anchor, heading, _ in sections
    )
    body = "\n".join(
        f'        <section class="bloc" id="{escape(anchor)}">\n'
        f"          <h2>{escape(heading)}</h2>\n"
        f"          {body_html}\n"
        "        </section>"
        for anchor, heading, body_html in sections
    )
    return f"""<!doctype html>
<html lang="ca"{scaffold}>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(page_title)} · {SITE_TITLE}</title>
  <meta name="description" content="{escape(description)}">
  <link rel="stylesheet" href="{style_href}">
{scripts}
</head>
<body>
  <a class="salt-contingut" href="#contingut">Ves al contingut</a>
  <header class="capcalera-web">
    <div class="amplada barra">
      <a class="marca" href="{home_href}">
        <span class="marca-grafic" aria-hidden="true"><i></i><i></i><i></i></span>
        <span>{SITE_TITLE}</span>
      </a>
      <nav class="navegacio" aria-label="Navegació principal">
        <ul>
{navigation}
        </ul>
      </nav>
    </div>
  </header>
  <main class="amplada" id="contingut" tabindex="-1">
    <header class="capcalera-pagina{cover_class}">
      <div class="presentacio">
        <p class="context-pagina">PAC 3 · Analítica visual</p>
        <h1>{escape(page_title)}</h1>
        <p class="descripcio">{escape(description)}</p>
      </div>
      {cover_credit}
    </header>
    <div class="cos-pagina{page_class}">
      <nav class="index-pagina" aria-labelledby="titol-index">
        <h2 id="titol-index">En aquesta pàgina</h2>
        <ul>
{section_links}
        </ul>
      </nav>
      <div class="blocs">
{body}
      </div>
    </div>
  </main>
  <footer class="amplada peu">
    <span>PAC 3 · Visualització de dades</span>
    <a href="#contingut">Torna a l’inici <span aria-hidden="true">↑</span></a>
  </footer>
</body>
</html>
"""


def build_site(output):
    data = aggregate(ROOT / "inputs" / "hotel_bookings.csv")
    asset_output = output / "assets"
    asset_output.mkdir(parents=True, exist_ok=True)
    for filename in ("estil.css", "costa-portuguesa.jpg", PLOTLY, "grafics.js"):
        copyfile(ROOT / "assets" / filename, asset_output / filename)

    for route, (title, description, sections) in PAGES.items():
        if route == "index.html":
            description = introduction(data)
            sections = story_sections(data)
        elif route == EXPLORATION:
            sections = exploration_sections(data)
        target = output / route
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render_page(route, title, description, sections), encoding="utf-8")


if __name__ == "__main__":
    build_site(DIST)
    print(f"Generades {len(PAGES)} pàgines a dist/.")
