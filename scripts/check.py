"""Comprova la sortida estàtica de la PAC 3."""

import argparse
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from posixpath import dirname, join, normpath
from urllib.parse import unquote, urlsplit


DIST = Path(__file__).resolve().parents[1] / "dist"
ROUTES = {"index.html", "exploracio/index.html", "metode/index.html"}
CROSS_LINKS = {
    "index.html": {("exploracio/index.html", "contrast-cancel-lacio")},
    "exploracio/index.html": {
        ("index.html", ""),
        ("metode/index.html", "fonts-i-preparacio"),
    },
}


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.languages = []
        self.h1_count = 0
        self.ids = Counter()
        self.links = []
        self.main_nav_count = 0
        self.in_main_nav = False
        self.scaffold = False

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "html":
            self.languages.append(attrs.get("lang"))
        if tag == "h1":
            self.h1_count += 1
        if attrs.get("id"):
            self.ids[attrs["id"]] += 1
        if "data-scaffold" in attrs:
            self.scaffold = True
        if tag == "nav" and attrs.get("aria-label") == "Navegació principal":
            self.main_nav_count += 1
            self.in_main_nav = True
        if tag == "a" and "href" in attrs:
            self.links.append(
                (attrs["href"] or "", self.in_main_nav, attrs.get("aria-current") == "page")
            )

    def handle_endtag(self, tag):
        if tag == "nav":
            self.in_main_nav = False


def read_page(path):
    page = Page()
    page.feed(path.read_text(encoding="utf-8"))
    page.close()
    return page


def local_destination(route, href):
    parts = urlsplit(href)
    if parts.scheme or parts.netloc:
        return None
    path = unquote(parts.path)
    if path.startswith("/") or "\\" in path:
        raise ValueError("cal un enllaç relatiu")
    if not path:
        return route, unquote(parts.fragment)
    target = normpath(join(dirname(route), path))
    if target == ".." or target.startswith("../"):
        raise ValueError("l’enllaç surt de dist/")
    if path.endswith("/") or path.rsplit("/", 1)[-1] in {".", ".."}:
        target = normpath(join(target, "index.html"))
    return target, unquote(parts.fragment)


def check_site(output, release=False):
    errors = []
    pages = {}
    for route in sorted(ROUTES):
        try:
            pages[route] = read_page(output / route)
        except (OSError, UnicodeError) as error:
            errors.append(f"{route} · No s’ha pogut llegir la pàgina ({error}).")

    linked_pages = pages.copy()
    for route, page in pages.items():
        if page.languages != ["ca"]:
            errors.append(f'{route} · Cal un element html amb lang="ca".')
        if page.h1_count != 1:
            errors.append(f"{route} · Cal un sol H1. Trobats {page.h1_count}.")
        duplicates = sorted(anchor for anchor, count in page.ids.items() if count > 1)
        if duplicates:
            errors.append(f"{route} · ID duplicats ({', '.join(duplicates)}).")
        if release and page.scaffold:
            errors.append(f"{route} · La pàgina encara té el marcador data-scaffold.")

        nav_targets = Counter()
        nav_current = []
        cross_links = set()
        for href, in_nav, current in page.links:
            try:
                if not href.strip():
                    raise ValueError("l’enllaç és buit")
                destination = local_destination(route, href)
                if in_nav:
                    nav_targets[destination] += 1
                    if current:
                        nav_current.append(destination)
                if destination is None:
                    continue
                target, fragment = destination
                path = output / target
                if not path.is_file():
                    raise ValueError(f"no existeix {target}")
                if fragment and path.suffix.lower() == ".html":
                    if target not in linked_pages:
                        linked_pages[target] = read_page(path)
                    if fragment not in linked_pages[target].ids:
                        raise ValueError(f"no existeix el fragment #{fragment} a {target}")
                if not in_nav:
                    cross_links.add(destination)
            except (OSError, ValueError) as error:
                errors.append(f"{route} · Enllaç {href!r} ({error}).")

        expected_nav = Counter((destination, "") for destination in ROUTES)
        if page.main_nav_count != 1 or nav_targets != expected_nav:
            errors.append(f"{route} · La navegació ha de contenir un enllaç a cadascuna de les tres rutes.")
        if nav_current != [(route, "")]:
            errors.append(f'{route} · Cal marcar la ruta activa amb aria-current="page".')
        for target, fragment in sorted(CROSS_LINKS.get(route, set()) - cross_links):
            errors.append(f"{route} · Falta l’enllaç de contingut a {target}#{fragment}.")

    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", action="store_true", help="També detecta pàgines amb data-scaffold.")
    args = parser.parse_args()
    errors = check_site(DIST, release=args.release)
    if errors:
        print("\n".join(errors))
        return 1
    print("Verificades les tres rutes, la navegació, els fragments interns, l’idioma i els H1.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
