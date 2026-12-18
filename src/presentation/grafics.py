"""Converteix les dades agregades en figures interactives i taules HTML."""

import json
from html import escape


CITY_COLOR = "#205e52"
RESORT_COLOR = "#ab5233"
PALE_GREEN = "#bcd2c7"


def series(name, points, color, kind="bar", **options):
    x, y, hover = zip(*points)
    trace = {
        "name": name, "type": kind, "x": x, "y": y,
        "hovertext": hover, "hovertemplate": "%{hovertext}<extra></extra>",
        "marker": {"color": color},
        **options,
    }
    if kind == "scatter":
        trace["line"] = {"color": color, "width": 2.5, **trace.get("line", {})}
    return trace


def table(caption, headings, rows):
    headers = "".join(f'<th scope="col">{escape(heading)}</th>' for heading in headings)
    body = []
    for label, *cells in rows:
        values = "".join(f"<td>{value}</td>" for value in cells)
        body.append(f'<tr><th scope="row">{escape(label)}</th>{values}</tr>')
    return (
        f'<div class="marc-taula" role="region" aria-label="{escape(caption)}" tabindex="0">'
        f"<table><caption>{escape(caption)}</caption><thead><tr>{headers}</tr></thead>"
        f"<tbody>{''.join(body)}</tbody></table></div>"
    )


def details(label, body):
    return f"<details><summary>{escape(label)}</summary>{body}</details>"


def plot(traces, layout):
    spec = json.dumps({"data": traces, "layout": layout}, ensure_ascii=False).replace("<", "\\u003c")
    return (
        '<div class="grafic" aria-hidden="true" hidden></div>'
        f'<script type="application/json" class="dades-grafic">{spec}</script>'
    )


def figure(key, title, caption, traces, data_table, *, heading=True, panels=(), **layout):
    title_id = f"{key}-titol"
    heading_html = f'<h3 id="{title_id}">{escape(title)}</h3>' if heading else ""
    label = f'aria-labelledby="{title_id}"' if heading else f'aria-label="{escape(title)}"'
    if panels:
        panel_style = {
            "margin": {"t": 62, "r": 12, "b": 65, "l": 70},
            "legend": {"x": 0, "y": 1.05, "yanchor": "bottom"},
        }
        plots = "".join(
            f'<div><h4>{escape(name)}</h4>{plot(panel_traces, {**panel_style, **layout, **panel_layout})}</div>'
            for name, panel_traces, panel_layout in panels
        )
        charts = f'<div class="panells-grafic">{plots}</div>'
    else:
        charts = plot(traces, layout)
    return f"""
    <figure class="figura" id="{key}" {label}>
      {heading_html}
      {charts}
      <figcaption>{escape(caption)}</figcaption>
      {details("Consulta les dades del gràfic", data_table)}
    </figure>"""
