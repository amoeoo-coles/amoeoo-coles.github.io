#!/usr/bin/env python3
"""Inject clickable itineraries + stop cards on Europe 2027 leg pages."""
from __future__ import annotations

import re
import html as html_lib
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent

ITIN_CSS = """
.itin-list{list-style:none;padding:0;margin:0 0 1rem}
.itin-list li{padding:.45rem 0;border-bottom:1px solid var(--line);line-height:1.45}
.itin-list li a{font-weight:650}
.nights-badge{display:inline-block;font-size:.78rem;font-weight:700;padding:.1rem .45rem;border-radius:6px;background:var(--chip,#334155);margin-left:.25rem}
.nights-badge.pass{font-weight:600;opacity:.9}
.nights-badge.tbc{font-weight:600;font-style:italic;opacity:.85}
.itin-drive{font-size:.85rem;display:inline-block;margin-left:.35rem}
.itin-drive a{font-weight:500}
.drive-chunks{margin:0 0 1.2rem;padding-left:1.2rem}
.drive-chunks li{margin:.35rem 0}
.stop-cards{display:grid;gap:.85rem;margin:0 0 1.1rem}
.stop-card{margin:0!important}
.stop-card h3{margin-top:0}
.stop-actions{font-size:.92rem}
.stop-card,.itin-list a{scroll-margin-top:5.5rem}
""".strip()

PAGE_MENU = (
    '<ol class="page-menu">'
    '<li><a href="#map">Map</a></li>'
    '<li><a href="#route">Route</a></li>'
    '<li><a href="#itinerary">Itinerary</a></li>'
    '<li><a href="#stops">Stop details</a></li>'
    '<li><a href="#october-focus">October at a glance</a></li>'
    '<li><a href="#climate">October climate</a></li>'
    '<li><a href="#driving">Driving</a></li>'
    '</ol>'
)


def q(s: str) -> str:
    return quote(s, safe="")


def drive_dir(origin: str, dest: str) -> str:
    return (
        "https://www.google.com/maps/dir/?api=1"
        f"&origin={q(origin)}&destination={q(dest)}&travelmode=driving"
    )


def place_search(maps: str) -> str:
    return f"https://www.google.com/maps/search/?api=1&query={q(maps)}"


def parse_sights_table(text: str) -> dict[str, dict]:
    """Map normalized place keys to sight row fields."""
    out: dict[str, dict] = {}
    m = re.search(
        r'<h2 id="sights">.*?</thead><tbody>(.*?)</tbody>',
        text,
        re.DOTALL | re.IGNORECASE,
    )
    if not m:
        return out
    for row in re.findall(r"<tr>(.*?)</tr>", m.group(1), re.DOTALL):
        place = re.search(r"<td><strong>(.*?)</strong>", row, re.DOTALL)
        if not place:
            continue
        name = re.sub(r"<[^>]+>", "", place.group(1)).strip()
        cols = re.findall(r"<td[^>]*>(.*?)</td>", row, re.DOTALL)
        if len(cols) < 4:
            continue
        why = re.sub(r"<[^>]+>", "", cols[0]).strip()
        when = re.sub(r"<[^>]+>", "", cols[1]).strip()
        tips = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", cols[3])).strip()
        key = re.sub(r"[^a-z0-9]+", "", name.lower())
        out[key] = {"name": name, "why": why, "when": when, "tips": tips}
    return out


def match_sight(sights: dict[str, dict], label: str) -> dict | None:
    norm = re.sub(r"[^a-z0-9]+", "", label.lower())
    if norm in sights:
        return sights[norm]
    for k, v in sights.items():
        if k in norm or norm in k:
            return v
        # first word match
        w = norm[:5]
        if w and len(w) >= 4 and k.startswith(w):
            return v
    return None


def nights_badge(map_nights: int | None, pass_day: bool = False) -> str:
    if map_nights is not None:
        word = "night" if map_nights == 1 else "nights"
        return f'<span class="nights-badge">{map_nights} {word}</span>'
    if pass_day:
        return '<span class="nights-badge pass">pass / day</span>'
    return '<span class="nights-badge tbc">nights TBC</span>'


def nights_line_text(map_nights: int | None, pass_day: bool = False) -> str:
    if map_nights is not None:
        return str(map_nights)
    if pass_day:
        return "Pass-through / day stop (0 on owner list)"
    return "Nights TBC (not shown on map)"


def total_map_nights(stops: list[dict]) -> tuple[int, int]:
    numbered = [s for s in stops if s.get("map_nights") is not None]
    return sum(s["map_nights"] for s in numbered), len(numbered)


class Stop:
    def __init__(
        self,
        id: str,
        label: str,
        maps: str,
        *,
        map_nights: int | None = None,
        pass_day: bool = False,
        list_prefix: str = "",
        is_start: bool = False,
        is_end: bool = False,
        notes: str = "",
        oct: str = "",
        see: list[tuple[str, str, str]] | None = None,
    ):
        self.id = id
        self.label = label
        self.maps = maps
        self.map_nights = map_nights
        self.pass_day = pass_day
        self.list_prefix = list_prefix
        self.is_start = is_start
        self.is_end = is_end
        self.notes = notes
        self.oct = oct
        self.see = see or []


def list_title(s: Stop, num: int | None) -> str:
    if s.is_start:
        return f"Start: {s.label}"
    if s.is_end:
        return f"{s.label} (end)" if "end" not in s.label.lower() else s.label
    if s.list_prefix:
        return f"{s.list_prefix}{s.label}"
    if num is not None:
        return f"{num}. {s.label}"
    return s.label


def render_stop_card(s: Stop, sights: dict[str, dict]) -> str:
    sight = match_sight(sights, s.label)
    oct_text = s.oct
    if not oct_text and sight and sight.get("tips"):
        tip = sight["tips"]
        om = re.search(r"October:\s*([^.<]+(?:\.[^.<]+)?)", tip, re.I)
        oct_text = om.group(1).strip() if om else tip[:200]
    if not oct_text:
        oct_text = "October shoulder season — check driving section for regional weather notes."

    see_items = list(s.see)
    if not see_items and sight:
        see_items = [(sight["name"], sight.get("when", "Half day"), sight.get("why", ""))]
    if not see_items:
        see_items = [(s.label, "Half day", "Highlights along the mapped route.")]

    see_ul = "".join(
        f"<li><strong>{html_lib.escape(t)}</strong> — {html_lib.escape(w)} — {html_lib.escape(d)}</li>"
        for t, w, d in see_items
    )
    notes = f'<p class="muted">{html_lib.escape(s.notes)}</p>' if s.notes else ""
    h3 = list_title(s, None) if s.is_start or s.is_end else s.label
    return (
        f'<article class="card stop-card" id="stop-{s.id}">\n'
        f"<h3>{html_lib.escape(h3)}</h3>\n"
        f"<p><strong>Nights:</strong> {html_lib.escape(nights_line_text(s.map_nights, s.pass_day))}</p>\n"
        f"<p><strong>October:</strong> {html_lib.escape(oct_text)}</p>\n"
        f"<p><strong>See:</strong></p>\n<ul>{see_ul}</ul>\n"
        f"{notes}"
        f'<p class="stop-actions"><a href="{place_search(s.maps)}">Open in Google Maps</a> · '
        f'<a href="#itinerary">Back to itinerary</a></p>\n</article>'
    )


def render_route_block(
    mode: str,
    stops: list[Stop],
    total_note: str,
    sights: dict[str, dict],
) -> str:
    total, n_count = total_map_nights([s.__dict__ for s in stops])
    total_p = (
        f'<p class="muted"><strong>Total nights (numbers shown on map only):</strong> '
        f"{total} across {n_count} labelled stops — unlabelled stops show "
        f'<em>nights TBC</em>. {html_lib.escape(total_note)}</p>'
    )
    if any(s.pass_day for s in stops):
        total_p = f'<p class="muted"><strong>Total nights (numbered on owner itinerary):</strong> {total_note}</p>'

    ol: list[str] = []
    num = 0
    prev_maps: str | None = None
    for s in stops:
        if not s.is_start:
            num += 1
        li_id = f'itin-{s.id}'
        title = list_title(s, num if not s.is_start else None)
        badge = nights_badge(s.map_nights, s.pass_day)
        drive = ""
        if prev_maps is not None:
            drive = (
                f' <span class="itin-drive"><a href="{drive_dir(prev_maps, s.maps)}">'
                f"Driving route</a></span>"
            )
        ol.append(
            f'<li id="{li_id}"><a href="#stop-{s.id}">{html_lib.escape(title)}</a> '
            f"{badge}{drive}</li>"
        )
        prev_maps = s.maps

    itin = '<h3 id="itinerary">Clickable itinerary</h3>\n<ol class="itin-list" start="0">\n'
    itin += "".join(ol) + "\n</ol>\n"

    # Driving chunks (up to 8 intermediates per link)
    chunks_html = ""
    if len(stops) > 2:
        maps_list = [s.maps for s in stops]
        chunk_starts = [0]
        i = 0
        while i < len(maps_list) - 1:
            j = min(i + 9, len(maps_list) - 1)
            chunk_starts.append(j)
            i = j
        if chunk_starts[-1] != len(maps_list) - 1:
            chunk_starts.append(len(maps_list) - 1)
        chunk_starts = sorted(set(chunk_starts))

        ul = []
        labels = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        ci = 0
        for a, b in zip(chunk_starts, chunk_starts[1:]):
            origin, dest = maps_list[a], maps_list[b]
            waypoints = maps_list[a + 1 : b]
            url = (
                "https://www.google.com/maps/dir/?api=1"
                f"&origin={q(origin)}&destination={q(dest)}&travelmode=driving"
            )
            if waypoints:
                url += "&waypoints=" + "|".join(q(w) for w in waypoints)
            leg = labels[ci] if ci < len(labels) else str(ci + 1)
            ul.append(
                f'<li><a href="{url}">Leg {leg} — {html_lib.escape(stops[a].label)} to '
                f"{html_lib.escape(stops[b].label)}</a> "
                f'<span class="muted">({html_lib.escape(stops[a].label)} → '
                f"{html_lib.escape(stops[b].label)})</span></li>"
            )
            ci += 1
        chunks_html = (
            '<h3 id="drive-chunks">Driving routes (Google Maps)</h3>\n'
            '<p class="muted">Multi-stop directions in logical chunks (plus per-hop links in the list above).</p>\n'
            f'<ul class="drive-chunks">{"".join(ul)}</ul>\n'
        )

    cards = "".join(render_stop_card(s, sights) for s in stops)
    stops_sec = f'<h2 id="stops">Stop details</h2>\n<div class="stop-cards">\n{cards}\n</div>\n'

    return (
        f'<h2 id="route">Route overview</h2>\n'
        f"<p><strong>Mode:</strong> {mode}</p>\n"
        f"{total_p}\n{itin}{chunks_html}{stops_sec}"
    )


def fix_broken_style(html: str) -> str:
    """Merge orphaned CSS after a premature </style> before </head>."""
    pat = re.compile(
        r"(h2\[id\],h3\[id\],td\[id\],li\[id\]\{scroll-margin-top:5\.5rem\}\s*)\n\n</style>\n(.*?)\n</style>\n</head>",
        re.DOTALL,
    )

    def merge(m: re.Match) -> str:
        inner = m.group(2)
        return m.group(1) + "\n\n" + inner.strip() + "\n</style>\n</head>"

    return pat.sub(merge, html, count=1)


def ensure_itin_css(html: str) -> str:
    if ".itin-list" in html and ".nights-badge.tbc" in html:
        return html
    if ".itin-list" in html and ".nights-badge.tbc" not in html:
        html = html.replace(
            ".nights-badge.pass{font-weight:600;opacity:.9}",
            ".nights-badge.pass{font-weight:600;opacity:.9}\n.nights-badge.tbc{font-weight:600;font-style:italic;opacity:.85}",
        )
        return html
    insert_at = ".map-figure img"
    if insert_at in html:
        return html.replace(insert_at, ITIN_CSS + "\n\n" + insert_at)
    return html.replace("</head>", f"<style>\n{ITIN_CSS}\n</style>\n</head>", 1)


def update_page_menu(html: str) -> str:
    html = re.sub(
        r'<ol class="page-menu">.*?</ol>',
        PAGE_MENU,
        html,
        count=1,
        flags=re.DOTALL,
    )
    return html


def apply_leg(
    slug: str,
    mode: str,
    stops: list[Stop],
    total_note: str,
    *,
    skip_if_itinerary: bool = False,
) -> None:
    path = ROOT / slug / "index.html"
    text = path.read_text(encoding="utf-8")
    sights = parse_sights_table(text)
    text = fix_broken_style(text)
    text = ensure_itin_css(text)
    text = update_page_menu(text)

    if skip_if_itinerary and 'class="itin-list"' in text:
        path.write_text(text, encoding="utf-8")
        print(f"{slug}: skipped itinerary (already present), css/menu updated")
        return

    block = render_route_block(mode, stops, total_note, sights)
    pattern = re.compile(
        r"<h2 id=\"route\">.*?(?=<div class=\"oct-hero\" id=\"october-focus\")",
        re.DOTALL,
    )
    if not pattern.search(text):
        raise SystemExit(f"{slug}: could not find route block")
    text = pattern.sub(block, text, count=1)
    path.write_text(text, encoding="utf-8")
    print(f"{slug}: applied {len(stops)} stops")


# --- Leg stop lists (order + map nights only; no guessing) ---

LONDON_TO_ROME = [
    Stop("london", "London", "London, UK", map_nights=1, is_start=True),
    Stop("paris", "Paris", "Paris, France", map_nights=2),
    Stop("champagne", "Champagne Region", "Reims, Champagne, France"),
    Stop("luxembourg", "Luxembourg", "Luxembourg City, Luxembourg"),
    Stop("heidelberg", "Heidelberg", "Heidelberg, Germany", map_nights=1),
    Stop("black-forest", "Black Forest", "Freiburg im Breisgau, Germany"),
    Stop("rhine-falls", "Rhine Falls", "Rhine Falls, Switzerland"),
    Stop("lucerne", "Lucerne Region", "Lucerne, Switzerland", map_nights=2),
    Stop("neuschwanstein", "Neuschwanstein Castle", "Neuschwanstein Castle, Germany"),
    Stop("liechtenstein", "Liechtenstein", "Vaduz, Liechtenstein"),
    Stop("innsbruck", "Innsbruck", "Innsbruck, Austria", map_nights=1),
    Stop("modena", "Modena", "Modena, Italy"),
    Stop("tuscany", "Tuscany", "San Gimignano, Tuscany, Italy", map_nights=2),
    Stop("pisa", "Pisa", "Pisa, Italy"),
    Stop("florence", "Florence", "Florence, Italy"),
    Stop("rome", "Rome", "Rome, Italy", is_end=True, notes="One-way end point on map."),
]

IBERIAN = [
    Stop("madrid-start", "Madrid", "Madrid, Spain", map_nights=1, is_start=True),
    Stop("toledo", "Toledo", "Toledo, Spain"),
    Stop("granada", "Granada", "Granada, Spain", map_nights=1),
    Stop("ronda", "Ronda", "Ronda, Spain"),
    Stop("seville", "Seville", "Seville, Spain", map_nights=2),
    Stop("algarve", "Algarve", "Faro, Algarve, Portugal"),
    Stop("lisbon", "Lisbon", "Lisbon, Portugal", map_nights=2),
    Stop("obidos", "Óbidos", "Óbidos, Portugal"),
    Stop("porto", "Porto", "Porto, Portugal", map_nights=1),
    Stop("ciudad-rodrigo", "Ciudad Rodrigo", "Ciudad Rodrigo, Spain"),
    Stop("salamanca", "Salamanca", "Salamanca, Spain", map_nights=1),
    Stop("avila", "Ávila", "Ávila, Spain"),
    Stop("madrid-end", "Madrid", "Madrid, Spain", is_end=True, notes="Loop closes Madrid."),
]

LONDON_WESTERN = [
    Stop("london-start", "London", "London, UK", is_start=True, notes="Map: London (start & end)."),
    Stop("ghent", "Ghent", "Ghent, Belgium"),
    Stop("amsterdam", "Amsterdam", "Amsterdam, Netherlands", map_nights=1),
    Stop("rhine-valley", "Rhine Valley", "Bingen am Rhein, Germany", map_nights=1),
    Stop("st-goar", "St Goar (Rhine cruise)", "Sankt Goar, Germany"),
    Stop("swiss-alps", "Swiss Alps", "Interlaken, Switzerland", map_nights=2),
    Stop("burgundy", "Burgundy", "Beaune, Burgundy, France"),
    Stop("paris", "Paris", "Paris, France", map_nights=2),
    Stop(
        "london-end",
        "London",
        "London, UK",
        is_end=True,
        notes="Return leg to close loop (implied on map legend).",
    ),
]

ITALY = [
    Stop("rome-start", "Rome", "Rome, Italy", map_nights=3, is_start=True),
    Stop("orvieto", "Orvieto", "Orvieto, Italy"),
    Stop("venice", "Venice", "Venice, Italy", map_nights=2),
    Stop("lake-garda", "Lake Garda", "Sirmione, Lake Garda, Italy"),
    Stop("cinque-terre", "Cinque Terre", "Monterosso al Mare, Italy"),
    Stop("pisa", "Pisa", "Pisa, Italy"),
    Stop("florence", "Florence", "Florence, Italy"),
    Stop("tuscany", "Tuscany", "Chianti, Tuscany, Italy", map_nights=2),
    Stop("san-gimignano", "San Gimignano", "San Gimignano, Italy"),
    Stop("siena", "Siena", "Siena, Italy"),
    Stop("rome-mid", "Rome", "Rome, Italy", notes="Mid-loop Rome stop on map."),
    Stop("pompeii", "Pompeii", "Pompeii, Italy"),
    Stop("amalfi", "Amalfi Coast", "Amalfi, Italy", map_nights=2),
    Stop("matera", "Matera", "Matera, Italy"),
    Stop("alberobello", "Alberobello", "Alberobello, Italy", map_nights=1),
    Stop("taormina", "Taormina", "Taormina, Sicily, Italy", map_nights=2),
    Stop("mt-etna", "Mt Etna", "Mount Etna, Sicily, Italy"),
    Stop("syracuse", "Syracuse", "Syracuse, Sicily, Italy"),
    Stop("agrigento", "Agrigento", "Agrigento, Sicily, Italy", map_nights=1),
    Stop("palermo", "Palermo", "Palermo, Sicily, Italy", map_nights=1),
    Stop("cefalu", "Cefalù", "Cefalù, Sicily, Italy"),
    Stop(
        "overnight-ferry",
        "Overnight ferry",
        "Palermo, Sicily, Italy",
        notes="Ferry segment on map — driving link is illustrative to mainland port.",
    ),
    Stop("rome-end", "Rome", "Rome, Italy", is_end=True),
]

GREECE = [
    Stop("athens-start", "Athens", "Athens, Greece", map_nights=2, is_start=True),
    Stop("thermopylae", "Thermopylae", "Thermopylae, Greece"),
    Stop("kalabaka-meteora", "Kalabaka / Meteora", "Kalabaka, Greece", map_nights=1),
    Stop("delphi", "Delphi", "Delphi, Greece", map_nights=1),
    Stop("trizonia", "Trizonia Island", "Trizonia, Greece"),
    Stop("olympia", "Olympia", "Olympia, Greece", map_nights=1),
    Stop("nafplion", "Nafplion", "Nafplio, Greece", map_nights=1),
    Stop("mycenae", "Mycenae", "Mycenae, Greece"),
    Stop("corinth-canal", "Corinth Canal", "Corinth Canal, Greece"),
    Stop("athens-end", "Athens", "Athens, Greece", is_end=True),
]


def fix_balkans_typo(html: str) -> str:
    return html.replace("colourful方块", "colourful streets")


def main() -> None:
    apply_leg(
        "london-to-rome",
        "Coach / self-drive style route (one-way)",
        LONDON_TO_ROME,
        "Map totals 9 labelled nights; other stops unlabelled.",
    )
    apply_leg(
        "iberian-loop",
        "Coach / self-drive loop",
        IBERIAN,
        "Map totals 8 labelled nights on eight stops.",
    )
    apply_leg(
        "london-western-europe-loop",
        "Mixed: coach route + Rhine river cruise segment (map legend)",
        LONDON_WESTERN,
        "Map totals 6 labelled nights; London return added for loop closure.",
    )
    apply_leg(
        "italy-grand-tour",
        "Coach route + overnight ferry Palermo–mainland (map legend)",
        ITALY,
        "Map totals 13 labelled nights; ferry night not numbered on map.",
    )
    apply_leg(
        "greece-classical-loop",
        "Coach / self-drive loop",
        GREECE,
        "Map totals 6 labelled nights.",
    )

    balkans = ROOT / "balkans-loop" / "index.html"
    bt = balkans.read_text(encoding="utf-8")
    bt = fix_balkans_typo(bt)
    bt = fix_broken_style(bt)
    bt = ensure_itin_css(bt)
    bt = update_page_menu(bt)
    balkans.write_text(bt, encoding="utf-8")
    print("balkans-loop: typo/css/menu fix")


if __name__ == "__main__":
    main()