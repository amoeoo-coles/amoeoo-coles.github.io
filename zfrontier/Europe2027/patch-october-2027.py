#!/usr/bin/env python3
"""Patch Europe2027 HTML for October 2027 trip focus. Run from repo root."""
from pathlib import Path
import re

REPO = Path(__file__).resolve().parents[2]
BASE = REPO / "zfrontier/Europe2027"

OCT_CSS = """
.oct-hero{background:color-mix(in srgb,var(--accent,#0e7490) 12%,var(--card));border:2px solid color-mix(in srgb,var(--accent,#0e7490) 35%,var(--line));border-radius:var(--radius);padding:1rem 1.15rem;margin:0 0 1.1rem}
.oct-hero h2{margin:0 0 .5rem;font-size:1.15rem}
.oct-hero p{margin:0 0 .4rem}
table.climate .oct-col{background:color-mix(in srgb,#c41e24 14%,var(--bg-accent));font-weight:650}
table.climate th.oct-col{color:var(--ink)}
.trip-badge{display:inline-block;background:#c41e24;color:#fff;font-weight:700;padding:.2rem .55rem;border-radius:6px;font-size:.85rem;margin-right:.35rem}
"""

# hi°C, lo°C, rain days (≥1 mm, 1991–2020 style), daylight hrs (approx mid-Oct)
OCT_PLACES = {
    "London": (15, 8, 12, 10.8),
    "Paris": (16, 8, 11, 10.6),
    "Heidelberg": (15, 7, 12, 10.5),
    "Lucerne": (14, 5, 11, 10.4),
    "Innsbruck": (14, 4, 9, 10.6),
    "Florence": (21, 11, 9, 10.8),
    "Rome": (22, 12, 8, 10.9),
    "Madrid": (20, 9, 8, 11.0),
    "Granada": (23, 10, 6, 11.0),
    "Seville": (26, 13, 6, 11.0),
    "Faro (Algarve)": (23, 14, 7, 11.1),
    "Lisbon": (22, 15, 9, 11.0),
    "Porto": (20, 11, 11, 10.8),
    "Salamanca": (18, 6, 9, 10.9),
    "Amsterdam": (14, 7, 12, 10.4),
    "St Goar": (14, 6, 11, 10.3),
    "Interlaken (Swiss Alps)": (13, 4, 10, 10.5),
    "Dijon (Burgundy)": (16, 7, 10, 10.5),
    "Venice": (18, 10, 9, 10.6),
    "Naples": (22, 13, 9, 11.0),
    "Matera": (20, 11, 7, 10.8),
    "Taormina": (22, 15, 8, 11.0),
    "Palermo": (23, 16, 8, 11.0),
    "Athens": (23, 15, 6, 11.0),
    "Ohrid": (18, 8, 8, 10.7),
    "Dubrovnik": (20, 12, 9, 11.0),
    "Sarajevo": (16, 6, 9, 10.6),
    "Ljubljana": (15, 6, 11, 10.4),
    "Budapest": (16, 7, 7, 10.5),
    "Sofia": (17, 6, 7, 10.8),
    "Thessaloniki": (20, 11, 6, 10.8),
    "Kalabaka": (17, 7, 8, 10.7),
    "Delphi": (18, 9, 8, 10.8),
    "Olympia": (22, 12, 7, 11.0),
    "Nafplio": (22, 13, 6, 11.0),
}

MONTHS = ["Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct"]
# Apr-Sep max/min from existing generic (Oct from OCT_PLACES or fallbacks)
MONTHLY = {
    "London": [(14, 5), (17, 8), (20, 11), (23, 14), (22, 14), (19, 11), (15, 8)],
    "Paris": [(15, 6), (20, 10), (24, 14), (27, 16), (26, 16), (21, 12), (16, 8)],
    "Heidelberg": [(15, 6), (20, 10), (24, 14), (27, 16), (26, 16), (21, 12), (15, 7)],
    "Lucerne": [(12, 2), (17, 6), (21, 10), (24, 12), (23, 12), (19, 9), (14, 5)],
    "Innsbruck": [(12, 2), (17, 6), (21, 10), (24, 12), (23, 12), (19, 9), (14, 4)],
    "Florence": [(15, 6), (20, 10), (24, 14), (27, 16), (26, 16), (21, 12), (21, 11)],
    "Rome": [(18, 9), (23, 13), (28, 17), (32, 20), (32, 20), (27, 17), (22, 12)],
    "Madrid": [(18, 7), (23, 11), (29, 16), (33, 18), (32, 18), (26, 14), (20, 9)],
    "Granada": [(20, 7), (25, 11), (31, 15), (35, 17), (34, 17), (28, 14), (23, 10)],
    "Seville": [(24, 11), (28, 14), (33, 17), (37, 19), (36, 19), (31, 17), (26, 13)],
    "Faro (Algarve)": [(20, 11), (23, 13), (26, 16), (29, 17), (29, 18), (26, 16), (23, 14)],
    "Lisbon": [(20, 12), (23, 14), (26, 17), (29, 18), (29, 18), (27, 17), (22, 15)],
    "Porto": [(18, 9), (21, 12), (24, 14), (27, 16), (27, 16), (24, 14), (20, 11)],
    "Salamanca": [(16, 4), (20, 8), (26, 11), (30, 13), (29, 13), (24, 10), (18, 6)],
    "Amsterdam": [(13, 4), (17, 8), (20, 11), (22, 13), (22, 13), (18, 10), (14, 7)],
    "St Goar": [(14, 5), (19, 9), (22, 12), (25, 14), (24, 14), (20, 11), (14, 6)],
    "Interlaken (Swiss Alps)": [(11, 2), (16, 6), (20, 9), (23, 11), (22, 11), (18, 8), (13, 4)],
    "Dijon (Burgundy)": [(14, 5), (19, 9), (23, 12), (26, 14), (25, 14), (21, 11), (16, 7)],
    "Venice": [(16, 7), (21, 12), (25, 16), (28, 18), (28, 17), (23, 14), (18, 10)],
    "Naples": [(19, 10), (24, 14), (28, 17), (31, 19), (31, 19), (26, 16), (22, 13)],
    "Matera": [(17, 8), (22, 12), (27, 15), (31, 18), (31, 17), (25, 14), (20, 11)],
    "Taormina": [(19, 12), (23, 15), (28, 18), (32, 21), (32, 21), (27, 18), (22, 15)],
    "Palermo": [(20, 13), (24, 16), (28, 19), (31, 22), (31, 22), (27, 19), (23, 16)],
    "Athens": [(20, 10), (25, 14), (30, 18), (33, 21), (32, 21), (28, 17), (23, 15)],
    "Ohrid": [(16, 5), (21, 9), (26, 12), (29, 14), (29, 14), (24, 11), (18, 8)],
    "Dubrovnik": [(17, 9), (22, 13), (26, 16), (29, 19), (29, 19), (24, 15), (20, 12)],
    "Sarajevo": [(14, 4), (19, 8), (24, 11), (27, 13), (27, 12), (22, 9), (16, 6)],
    "Ljubljana": [(14, 4), (19, 8), (24, 12), (27, 14), (26, 14), (21, 11), (15, 6)],
    "Budapest": [(16, 5), (22, 10), (26, 14), (29, 16), (28, 16), (23, 12), (16, 7)],
    "Sofia": [(16, 5), (21, 9), (26, 12), (29, 14), (29, 13), (23, 10), (17, 6)],
    "Thessaloniki": [(18, 8), (24, 12), (29, 16), (32, 18), (31, 18), (27, 15), (20, 11)],
    "Kalabaka": [(15, 4), (20, 8), (26, 11), (30, 13), (29, 13), (24, 10), (17, 7)],
    "Delphi": [(16, 6), (21, 9), (27, 12), (31, 14), (30, 14), (25, 11), (18, 9)],
    "Olympia": [(19, 9), (24, 12), (29, 15), (33, 18), (32, 18), (27, 15), (22, 12)],
    "Nafplio": [(19, 9), (24, 12), (29, 16), (33, 18), (32, 18), (27, 15), (22, 13)],
}

LEG_PLACES = {
    "london-to-rome": ["London", "Paris", "Heidelberg", "Lucerne", "Innsbruck", "Florence", "Rome"],
    "iberian-loop": ["Madrid", "Granada", "Seville", "Faro (Algarve)", "Lisbon", "Porto", "Salamanca"],
    "london-western-europe-loop": ["London", "Amsterdam", "St Goar", "Interlaken (Swiss Alps)", "Dijon (Burgundy)", "Paris"],
    "italy-grand-tour": ["Rome", "Venice", "Florence", "Naples", "Matera", "Taormina", "Palermo"],
    "balkans-loop": ["Athens", "Ohrid", "Dubrovnik", "Sarajevo", "Ljubljana", "Budapest", "Sofia", "Thessaloniki"],
    "greece-classical-loop": ["Athens", "Kalabaka", "Delphi", "Olympia", "Nafplio"],
}

DRIVING_OCT = {
    "london-to-rome": """<ul>
<li><strong>October 2027 weather:</strong> Cool and wetter in the north (London ~15/8°C); still pleasant in Rome (~22/12°C) with fewer summer crowds. Pack layers and a rain shell for Rhine and Alps stops.</li>
<li><strong>Daylight & clocks:</strong> Days shorten through the month (~11 h mid-October). <strong>UK and EU clocks go back</strong> at 02:00 on the <strong>last Sunday in October 2027 (31 Oct)</strong> — plan drives before ~17:30 local light in the north after that weekend.</li>
<li><strong>Alps (Lucerne, Innsbruck, Brenner corridor):</strong> High passes usually stay open in October but first snow can dust peaks above ~1,800 m; check <em>auffahrt.ch</em> / ASFINAG traffic info morning-of. Carry chains if renting — required when signs flash in Austria (often from November, but early storms happen in October).</li>
<li><strong>Winter tyres:</strong> Germany “situational” M+S until a legal change; <strong>Austria</strong> requires winter tyres (or all-season with M+S mark) in wintry conditions — increasingly relevant from late October. <strong>Italy</strong> may require chains on some autostrada sections when signed.</li>
<li><strong>Channel crossing:</strong> Autumn swell can delay Dover/Calais ferries; Eurotunnel less weather-sensitive. Allow buffer on the London start/end.</li>
<li><strong>Tolls & vignettes:</strong> Swiss highway vignette still mandatory. Austrian vignette valid for the motorways you use in October. French wet-autoroute spray — longer stopping distances.</li>
<li><strong>Urban:</strong> Florence/Pisa/Rome ZTL enforcement unchanged; shorter days mean plan hill-town drives in daylight.</li>
</ul>""",
    "iberian-loop": """<ul>
<li><strong>October 2027 weather:</strong> Ideal shoulder month — warm Andalusia (Seville ~26/13°C) without July heat; Portugal coast mild (~22/15°C Lisbon). Madrid mornings cool (~9°C).</li>
<li><strong>Daylight:</strong> ~11 h; Iberia stays on summer time until the <strong>last Sunday in October</strong> (same 31 Oct 2027 clock change), then sunset ~18:15 on the coast.</li>
<li><strong>Rain:</strong> Atlantic fronts hit Porto/Galicia and northwest Spain more often in October (Porto ~11 rain days) — allow flexible routing on the return leg.</li>
<li><strong>Mountain roads:</strong> Granada–Ronda (Sierra) and northern plateaus can see fog; no routine snow closures in October at pass level.</li>
<li><strong>Tolls:</strong> Portuguese electronic tolls still apply on A2/A22; ensure Via Verde. Spanish APs busy with domestic holiday traffic early October (Puente holidays sometimes early Oct — check calendar).</li>
<li><strong>Harvest:</strong> Grape and olive harvest traffic on rural A roads in Andalusia and Alentejo — tractors on blind bends.</li>
</ul>""",
    "london-western-europe-loop": """<ul>
<li><strong>October 2027 weather:</strong> Benelux and Rhine can be grey and damp (Amsterdam ~14/7°C, ~12 rain days). Swiss Alps cooler (~13/4°C Interlaken) — clear days give excellent visibility.</li>
<li><strong>Rhine cruise:</strong> KD and similar lines run reduced <strong>autumn timetables</strong> from late October; some castle-landing stops end for the season mid-Oct — book sailing before arrival. River levels low after dry summers can mean slower sailings (check KD notices).</li>
<li><strong>Swiss Alps:</strong> Cable cars to high summits begin seasonal maintenance late October; Jungfraujoch usually still open but weather windows narrower. Early snow on Grimsel/Furka scenic routes may close briefly — not usually full winter closure until November.</li>
<li><strong>Clocks:</strong> 31 Oct 2027 UK/EU change — return leg to London after that date is on GMT.</li>
<li><strong>Winter tyres:</strong> Switzerland recommends; Germany situational; France no general rule but mountain departements may sign chain requirements in sudden October storms.</li>
<li><strong>Burgundy harvest:</strong> Narrow village roads during vendange (wine harvest) — October weekends busy around Beaune/Dijon.</li>
</ul>""",
    "italy-grand-tour": """<ul>
<li><strong>October 2027 weather:</strong> Excellent for Rome–Tuscany (mild ~21–22°C max); Sicily still warm (Palermo ~23/16°C). Amalfi and Cinque Terre see more rain by late October — check forecast before coastal drives.</li>
<li><strong>Daylight:</strong> ~11 h; plan Amalfi Coast and mountain hairpins in daylight; avoid first/last light on SS163.</li>
<li><strong>Sicily ferry (map):</strong> Tirrenia/Grimaldi etc. run year-round but <strong>frequency drops after summer</strong> — October has fewer night sailings than August; book Palermo–mainland cabin early and arrive port 90 min ahead.</li>
<li><strong>Seasonal closures:</strong> Some beach lidos and minor archaeological sites shorten hours; major sites (Colosseum, Pompeii, Valley of Temples) remain open on winter schedules.</li>
<li><strong>Winter gear:</strong> Etna upper cable car can close in high wind or first snow in late October; chains may be required on Rifugio roads when signed.</li>
<li><strong>Crowds:</strong> Much lower than August in Venice/Florence; still busy on Rome weekends — book timed tickets.</li>
</ul>""",
    "balkans-loop": """<ul>
<li><strong>October 2027 weather:</strong> Mild on coast (Dubrovnik ~20/12°C); cooler inland (Sarajevo ~16/6°C). Generally dry in Greece/ southern Balkans; Hungary can be foggy mornings.</li>
<li><strong>Mountain passes:</strong> Bosnia/Serbia high routes and toward Sofia can see <strong>first snow</strong> in late October — monitor local traffic police channels. Coastal Croatia (A1) reliable; no snow.</li>
<li><strong>Winter tyres:</strong> <strong>Slovenia</strong> and <strong>North Macedonia</strong> often require winter equipment from 15 Nov to 15 Mar — late October storms can trigger chain signs earlier in mountains.</li>
<li><strong>Borders:</strong> EU roaming mostly OK; Albania/North Macedonia still passport checks — allow time at peak October tourist tail.</li>
<li><strong>Daylight:</strong> ~10.5–11 h; Plitvice and mountain lookouts best before 16:00 local.</li>
<li><strong>Seasonal ferries:</strong> Adriatic island hops reduced; main coastal highway routing unaffected.</li>
</ul>""",
    "greece-classical-loop": """<ul>
<li><strong>October 2027 weather:</strong> Comfortable touring month — Athens ~23/15°C, Peloponnese warm afternoons, cool evenings. Much less heat stress at Olympia/Delphi than summer.</li>
<li><strong>Daylight:</strong> ~11 h; ancient sites close around sunset (many official winter hours from November — October often still “summer” schedule until late month; verify each site).</li>
<li><strong>Rain:</strong> First autumn storms can cause brief motorway spray on A8/A7; rare flooding in low Athens suburbs in heavy cells.</li>
<li><strong>Mountain roads:</strong> Meteora and Delphi access usually snow-free in October; no chain requirement unless exceptional forecast.</li>
<li><strong>Crowds:</strong> Cruise day-trippers drop in Olympia and Nafplion — October weekdays are relaxed. Olympia museum quieter afternoons.</li>
<li><strong>Clocks:</strong> Greece uses last-Sunday October change (31 Oct 2027) — sunset shifts earlier after that weekend.</li>
</ul>""",
}

SIGHTS_OCT = {
    "london-to-rome": {
        "Paris": "October Fashion Week hangover and autumn museum exhibitions; shorter queues than summer.",
        "Champagne Region": "October is harvest (vendange) — busy cellars; book tastings; Reims cathedral fine in crisp light.",
        "Rhine Falls & Lucerne": "Falls high after autumn rain; Lucerne fewer tour buses than August.",
        "Neuschwanstein Castle": "October still busy weekends — midweek slots easier; mountain mist adds atmosphere, can obscure view.",
        "Innsbruck": "Autumn foliage on Nordkette; cable car runs but pack warm layer for summit.",
        "Tuscany, Pisa & Florence": "Truffle and olive harvest season in hills; Florence museums less packed; golden hour earlier after clock change.",
        "Rome": "Comfortable walking temps; RomExpo/exhibitions season; Vatican museums still need advance ticket in October weekends.",
    },
    "iberian-loop": {
        "Toledo": "October heat gone — comfortable walled-city walking.",
        "Granada": "Alhambra easier to book than peak summer; evening Albayzín cool.",
        "Ronda": "Fewer day-trippers; gorge views clear after rain washes air.",
        "Seville": "Still warm but bearable; Feria season over — easier hotel rates.",
        "Algarve": "Beach season winding down; many beach bars close late October.",
        "Lisbon & Porto": "Port wine harvest in Douro (day trip from Porto); Lisbon crowds moderate.",
        "Salamanca": "University term in session — lively evenings; Plaza Mayor lit earlier after DST ends.",
    },
    "london-western-europe-loop": {
        "Ghent": "Autumn light on Graslei; Lokerse Feesten season over — calmer old town.",
        "Amsterdam": "Museumplein without summer queues; rainy-day museums shine — pack umbrella.",
        "Rhine Valley & St Goar": "Wine festivals and grape harvest along Middle Rhine; cruise decks cold — dress warm.",
        "Swiss Alps": "Fall hiking season ends late October; some lifts on weekend-only schedules.",
        "Burgundy": "Peak vendange — road traffic around Nuits-Saint-Georges; book wine tours ahead.",
        "Paris": "Shoulder-season culture calendar; sunset Eiffel views before 19:00 after clock change.",
    },
    "italy-grand-tour": {
        "Orvieto": "Truffle fairs in Umbria often October; funicular busy on weekends.",
        "Venice": "Acqua alta season can start mid-October — pack boots; crowds down, but cruise ships still call.",
        "Cinque Terre & Lake Garda": "Some trails/maintain seasonal shuttles; Garda ferries on reduced timetable late October.",
        "Tuscany cluster": "Vendemmia (grape harvest) and sagre food festivals in villages.",
        "Pompeii & Amalfi": "Amalfi roads less jammed than August; Pompeii midday sun still strong — go early.",
        "Matera & Alberobello": "Mild evenings; some cave hotels heating up for season.",
        "Sicily arc": "Taormina Film Fest period sometimes October; beaches quiet; ferries see fewer foot passengers.",
    },
    "balkans-loop": {
        "Delphi & Meteora": "Clear October visibility from monasteries; dress in layers for wind.",
        "Ohrid": "Off-peak lakeside — some restaurants close mid-October.",
        "Albanian coast": "Kotor/Budva still pleasant; summer beach clubs closing.",
        "Dubrovnik": "Cruise ship count drops sharply in October — old town more walkable.",
        "Mostar & Sarajevo": "Fall colours in Sarajevo hills; cooler evenings.",
        "Plitvice & Ljubljana": "Plitvice autumn foliage peak early October; park can be busy on sunny weekends.",
        "Budapest": "Wine and seasonal festivals; thermal baths ideal on cool days.",
        "Bulgaria & Thessaloniki": "Rila Monastery road clear; Thessaloniki food scene busy with return of students.",
    },
    "greece-classical-loop": {
        "Thermopylae": "Quick stop; interpretive centre hours check for October.",
        "Meteora": "Monasteries less crowded; Sunday dress codes still apply.",
        "Delphi": "Site windy in October — bring jacket; museum excellent on rain days.",
        "Trizonia Island": "Summer ferry frequency reduced — verify boat times in October.",
        "Olympia": "Archaeological park pleasant temperature; site closes earlier as days shorten.",
        "Nafplio & Mycenae": "Harvest activity in Argolis countryside; Palamidi fortress views crisp after rain.",
        "Corinth Canal": "All-year photo stop; canal submersible bridge operations normal.",
    },
}


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")


def oct_hero_table(place_names):
    rows = []
    for name in place_names:
        hi, lo, rain, day = OCT_PLACES[name]
        rows.append(
            f"<tr><td><strong>{esc(name)}</strong></td>"
            f'<td class="n">{hi}° / {lo}°</td><td class="n">~{rain} days</td><td class="n">~{day} h</td></tr>'
        )
    return (
        '<div class="oct-hero" id="october-focus">'
        "<h2>October 2027 at a glance</h2>"
        "<p>Climate averages (1991–2020 style normals), not a weather forecast. Rain = days with measurable precipitation in a typical October. Daylight = approximate mid-month sun hours.</p>"
        '<div class="table-wrap"><table class="climate oct-summary"><thead><tr>'
        "<th>Place</th><th>Avg high / low</th><th>Rain days</th><th>Daylight</th>"
        f"</tr></thead><tbody>{''.join(rows)}</tbody></table></div></div>"
    )


def monthly_table(place_names):
    hdr = "".join(
        f'<th class="oct-col">Oct ★</th>' if m == "Oct" else f"<th>{m}</th>" for m in MONTHS
    )
    # reorder: Oct first for highlight
    order = ["Oct", "Sep", "Aug", "Jul", "Jun", "May", "Apr"]
    hdr2 = "".join(f'<th class="oct-col">Oct ★</th>' if m == "Oct" else f"<th>{m}</th>" for m in order)
    rows = []
    for name in place_names:
        vals = MONTHLY[name]
        cells = []
        for m in order:
            idx = MONTHS.index(m)
            hi, lo = vals[idx]
            cls = ' class="n oct-col"' if m == "Oct" else ' class="n"'
            cells.append(f"<td{cls}>{hi}° / {lo}°</td>")
        rows.append(f"<tr><td>{esc(name)}</td>{''.join(cells)}</tr>")
    return (
        '<div class="table-wrap"><table class="climate"><thead><tr><th>Place</th>'
        f"{hdr2}</tr></thead><tbody>{''.join(rows)}</tbody></table></div>"
    )


def climate_section(place_names):
    return (
        f'{oct_hero_table(place_names)}'
        "<h2 id=\"climate\">October climate &amp; year-round context</h2>"
        "<p>Trip month: <strong>October 2027</strong>. The summary box above is what matters for packing; the table keeps other months for comparison — <strong>October column highlighted</strong>.</p>"
        f"{monthly_table(place_names)}"
        '<div id="meteo-forecast" class="note-box muted" style="font-size:.92rem">Loading Open-Meteo 7-day sample forecast (illustrative near-term weather, not October 2027)…</div>'
    )


def patch_sights(html, slug):
    tips = SIGHTS_OCT.get(slug, {})
    if not tips:
        return html

    def repl_row(m):
        place = m.group(1)
        rest = m.group(2)
        extra = tips.get(place)
        if not extra:
            return m.group(0)
        # append to last td (tips)
        if rest.count("<td>") >= 3:
            return m.group(0).replace("</td></tr>", f" <em>October:</em> {extra}</td></tr>", 1)
        return m.group(0)

    pattern = re.compile(
        r"<tr><td><strong>([^<]+)</strong></td>(.*?)</tr>", re.DOTALL
    )
    # only in sights section
    start = html.find('id="sights"')
    if start < 0:
        return html
    end = html.find("</table>", start)
    chunk = html[start:end]
    new_chunk = pattern.sub(repl_row, chunk)
    return html[:start] + new_chunk + html[end:]


def patch_file(path: Path, slug: str):
    html = path.read_text(encoding="utf-8")
    places = LEG_PLACES[slug]

    if OCT_CSS.strip() not in html:
        html = html.replace(".leg-nav p a { margin-right: .5rem; }", ".leg-nav p a { margin-right: .5rem; }\n" + OCT_CSS)

    html = re.sub(
        r"<div><b>Suggested season</b>.*?</div>",
        "<div><b>Trip month</b>October 2027</div>",
        html,
        count=1,
    )
    html = re.sub(
        r"<p class=\"ver\">Europe 2027 road-trip plan · Map leg \d+</p>",
        lambda m: m.group(0).replace(
            "Europe 2027 road-trip plan",
            '<span class="trip-badge">Trip: October 2027</span> Europe 2027 road-trip plan',
        ),
        html,
        count=1,
    )
    html = html.replace(
        '<li><a href="#climate">Temperature</a></li>',
        '<li><a href="#october-focus">October at a glance</a></li><li><a href="#climate">October climate</a></li>',
        1,
    )

    new_climate = climate_section(places)
    html = re.sub(
        r"<h2 id=\"climate\">Temperature</h2>.*?<h2 id=\"driving\">",
        new_climate + "\n<h2 id=\"driving\">",
        html,
        flags=re.DOTALL,
    )

    html = re.sub(
        r"<h2 id=\"driving\">Driving conditions</h2>\s*<ul>.*?</ul>",
        f'<h2 id="driving">Driving in October 2027</h2>\n{DRIVING_OCT[slug]}',
        html,
        count=1,
        flags=re.DOTALL,
    )

    html = patch_sights(html, slug)

    html = html.replace(
        "Climate table: indicative normals",
        "Climate: October 2027 focus; indicative normals",
    )
    path.write_text(html, encoding="utf-8")
    print("patched", path.relative_to(REPO))


def patch_index():
    path = BASE / "index.html"
    html = path.read_text(encoding="utf-8")
    if OCT_CSS.strip() not in html:
        html = html.replace(
            "h2[id],h3[id],td[id],li[id]{scroll-margin-top:5.5rem}\n\n</style>",
            "h2[id],h3[id],td[id],li[id]{scroll-margin-top:5.5rem}\n" + OCT_CSS + "\n</style>",
        )
    html = html.replace(
        "<p class=\"ver\">Six mapped legs · Planning for Aung (Melbourne)</p>",
        '<p class="ver"><span class="trip-badge">Trip: October 2027</span> Six mapped legs · Planning for Aung (Melbourne)</p>',
    )
    html = html.replace(
        "Six tour-map legs for a 2027 Europe trip (dates TBD). Each leg page has the map image, stop list, monthly climate normals, driving notes, and sights along the route.",
        "Six tour-map legs planned for <strong>October 2027</strong>. Each leg page leads with October climate (highs/lows, rain days, daylight), October driving notes (Alps/Balkans weather, ferries, clocks), and seasonal tips at each sight.",
    )
    html = html.replace(
        '<div class="facts"><div><b>Legs</b>6</div>',
        '<div class="facts"><div><b>Trip</b>October 2027</div><div><b>Legs</b>6</div>',
    )
    path.write_text(html, encoding="utf-8")
    print("patched index")


def main():
    for slug in LEG_PLACES:
        patch_file(BASE / slug / "index.html", slug)
    patch_index()


if __name__ == "__main__":
    main()