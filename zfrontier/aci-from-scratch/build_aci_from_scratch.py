#!/usr/bin/env python3
"""Generate static ACI From Scratch class pages. Run from repo root or this directory."""
from __future__ import annotations
import html
import pathlib
import re
import textwrap

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT.parent.parent

def esc(s: str) -> str:
    return html.escape(s, quote=False)

def row2(taught: str, gap: str) -> str:
    return f'''<div class="row2">
<div class="cell taught"><h4>What the class taught</h4>{taught}</div>
<div class="cell gap"><h4>Architect · CCIE · BAU</h4>{gap}</div>
</div>'''

def adv_table(rows: list[tuple[str, str, str]]) -> str:
    body = "".join(
        f"<tr><td><strong>{esc(a)}</strong></td><td>{b}</td><td>{c}</td></tr>"
        for a, b, c in rows
    )
    return f'''<table class="adv"><thead><tr><th>Concept</th><th>Advantages</th><th>Disadvantages</th></tr></thead><tbody>{body}</tbody></table>'''

def diag(svg: str, caption: str, aid: str) -> str:
    return f'''<figure class="diag" aria-labelledby="{aid}"><svg viewBox="{svg.split('"', 1)[0] if False else ''}" role="img" aria-label="{esc(caption)}">{svg}</svg><figcaption id="{aid}">{esc(caption)}</figcaption></figure>'''

def checkpoint(q: str, a: str) -> str:
    return f"<details><summary>{esc(q)}</summary><p>{a}</p></details>"

def load_fragments():
    head = (ROOT / "_shell_head.fragment").read_text()
    start = (ROOT / "_body_start.fragment").read_text()
    end = (ROOT / "_body_end.fragment").read_text()
    return head, start, end

def inject_head(head: str, title: str, desc: str) -> str:
    head = re.sub(r"<title>[^<]*</title>", f"<title>{esc(title)}</title>", head, count=1)
    head = re.sub(
        r'<meta name="description" content="[^"]*"',
        f'<meta name="description" content="{html.escape(desc, quote=True)}"',
        head,
        count=1,
    )
    extra = '''
<link rel="stylesheet" href="aci-class.css">
<style>
.aci-series .kicker{background:#15803d}
</style>
'''
    return head.replace("</head>", extra + "</head>", 1)

def render_page(
    *,
    filename: str,
    title: str,
    desc: str,
    h1: str,
    lede: str,
    source_note: str,
    body: str,
    prev_href: str | None,
    prev_label: str | None,
    next_href: str | None,
    next_label: str | None,
) -> str:
    head, start, end = load_fragments()
    head = inject_head(head, title, desc)
    pn = '<nav class="pn" aria-label="Class navigation">'
    if prev_href:
        pn += f'<a rel="prev" href="{prev_href}">← {esc(prev_label or "Previous")}</a>'
    else:
        pn += '<span></span>'
    pn += '<a href="index.html">Hub</a>'
    if next_href:
        pn += f'<a rel="next" href="{next_href}">{esc(next_label or "Next")} →</a>'
    else:
        pn += '<span></span>'
    pn += '</nav>'
    main = f'''<main class="aci-series">
<div class="tr17" style="text-align:right;font-size:13px;margin:0 0 10px"><span class="uv" style="background:#198754;color:#fff;border-radius:4px;padding:2px 8px;font-size:13px;white-space:nowrap">Unique visitors (this page): <b class="uvc">…</b></span></div>
<nav class="crumb"><a href="/">Home</a> › <a href="/zfrontier/">zFrontier</a> › <a href="index.html">ACI From Scratch</a> › {esc(h1)}</nav>
<span class="kicker">ACI From Scratch · Vishnu Dutt</span>
<h1>{esc(h1)}</h1>
<p class="lede">{lede}</p>
<p class="source">{esc(source_note)}</p>
<div class="rel"><a href="/roadmap/bridgewhy/cisco-aci/">BridgeWhy ACI lessons</a><a href="/zfrontier/ScenariosACI/">ACI Scenarios</a><a href="/aci-gui/">ACI GUI walkthroughs</a><a href="/zfrontier/arr-largepod/">ARR Large Pod design</a><a href="/aci-lab-guide/aci-basics/">Demo Guide · ACI basics</a></div>
{body}
{pn}
</main>
'''
    page_title = title.rsplit(" —", 1)[0] if " —" in title else title
    return head + start + main + end.replace("🌠 zFrontier", esc(page_title)).replace("v9 · 1 Dec 2026, 7:13 PM AEDT", "aci-from-scratch · Dec 2026")

# --- SVG fragments (hand-written, offline) ---
SVG_3TIER = textwrap.dedent('''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 280" role="img">
  <text x="260" y="22" text-anchor="middle" font-weight="700" font-size="14">Classic 3-tier (2005–2010)</text>
  <rect x="200" y="40" width="120" height="36" rx="6" fill="#dbeafe" stroke="#2563eb"/>
  <text x="260" y="63" text-anchor="middle">Core layer</text>
  <rect x="160" y="100" width="90" height="36" rx="6" fill="#fde68a" stroke="#d97706"/>
  <rect x="270" y="100" width="90" height="36" rx="6" fill="#fde68a" stroke="#d97706"/>
  <text x="205" y="123" text-anchor="middle" font-size="11">Agg / Dist</text>
  <text x="315" y="123" text-anchor="middle" font-size="11">Agg / Dist</text>
  <line x1="260" y1="76" x2="205" y2="100" stroke="#64748b" stroke-width="2"/>
  <line x1="260" y1="76" x2="315" y2="100" stroke="#64748b" stroke-width="2"/>
  <rect x="40" y="170" width="70" height="32" rx="5" fill="#bbf7d0" stroke="#16a34a"/>
  <rect x="130" y="170" width="70" height="32" rx="5" fill="#bbf7d0" stroke="#16a34a"/>
  <rect x="320" y="170" width="70" height="32" rx="5" fill="#bbf7d0" stroke="#16a34a"/>
  <rect x="410" y="170" width="70" height="32" rx="5" fill="#bbf7d0" stroke="#16a34a"/>
  <text x="75" y="190" text-anchor="middle" font-size="10">Access</text>
  <text x="375" y="190" text-anchor="middle" font-size="10">Access</text>
  <line x1="205" y1="136" x2="75" y2="170" stroke="#16a34a"/>
  <line x1="205" y1="136" x2="165" y2="170" stroke="#94a3b8" stroke-dasharray="6 4"/>
  <text x="185" y="158" font-size="10" class="mut" fill="#64748b">STP blocked</text>
  <rect x="248" y="230" width="24" height="20" fill="#c4b5fd" stroke="#7c3aed"/>
  <text x="260" y="258" text-anchor="middle" font-size="10">ESXi / VM</text>
</svg>''')

SVG_ECMP = textwrap.dedent('''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 220" role="img">
  <text x="240" y="20" text-anchor="middle" font-weight="700">STP (one path) vs ECMP (all paths)</text>
  <text x="120" y="42" text-anchor="middle" font-size="12">STP</text>
  <circle cx="120" cy="70" r="22" fill="#e2e8f0" stroke="#64748b"/>
  <circle cx="60" cy="130" r="18" fill="#bbf7d0" stroke="#16a34a"/>
  <circle cx="180" cy="130" r="18" fill="#bbf7d0" stroke="#16a34a"/>
  <line x1="120" y1="92" x2="60" y2="112" stroke="#16a34a" stroke-width="3"/>
  <line x1="120" y1="92" x2="180" y2="112" stroke="#94a3b8" stroke-dasharray="5 4" stroke-width="2"/>
  <text x="360" y="42" text-anchor="middle" font-size="12">ECMP</text>
  <circle cx="360" cy="70" r="22" fill="#e2e8f0" stroke="#64748b"/>
  <circle cx="300" cy="130" r="18" fill="#bbf7d0" stroke="#16a34a"/>
  <circle cx="420" cy="130" r="18" fill="#bbf7d0" stroke="#16a34a"/>
  <line x1="360" y1="92" x2="300" y2="112" stroke="#2563eb" stroke-width="3"/>
  <line x1="360" y1="92" x2="420" y2="112" stroke="#2563eb" stroke-width="3"/>
  <text x="240" y="195" text-anchor="middle" font-size="11" class="mut" fill="#64748b">Routed fabric uses ECMP; L2 STP blocks redundant links</text>
</svg>''')

SVG_SPINE_LEAF = textwrap.dedent('''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 260" role="img">
  <text x="250" y="22" text-anchor="middle" font-weight="700">Spine–leaf (non-blocking pod)</text>
  <rect x="205" y="42" width="90" height="34" rx="6" fill="#dbeafe" stroke="#2563eb"/>
  <text x="250" y="64" text-anchor="middle" font-size="12">Spine</text>
  <rect x="50" y="140" width="80" height="34" rx="6" fill="#bbf7d0" stroke="#16a34a"/>
  <rect x="170" y="140" width="80" height="34" rx="6" fill="#bbf7d0" stroke="#16a34a"/>
  <rect x="290" y="140" width="80" height="34" rx="6" fill="#bbf7d0" stroke="#16a34a"/>
  <rect x="410" y="140" width="80" height="34" rx="6" fill="#bbf7d0" stroke="#16a34a"/>
  <text x="90" y="162" text-anchor="middle" font-size="11">Leaf</text>
  <text x="450" y="162" text-anchor="middle" font-size="11">Leaf</text>
  <line x1="250" y1="76" x2="90" y2="140" stroke="#2563eb" stroke-width="2"/>
  <line x1="250" y1="76" x2="210" y2="140" stroke="#2563eb" stroke-width="2"/>
  <line x1="250" y1="76" x2="330" y2="140" stroke="#2563eb" stroke-width="2"/>
  <line x1="250" y1="76" x2="450" y2="140" stroke="#2563eb" stroke-width="2"/>
  <rect x="350" y="210" width="100" height="28" rx="5" fill="#fae8ff" stroke="#a855f7"/>
  <text x="400" y="228" text-anchor="middle" font-size="10">APIC → Leaf</text>
  <line x1="400" y1="174" x2="400" y2="210" stroke="#a855f7" stroke-dasharray="4 3"/>
  <text x="250" y="248" text-anchor="middle" font-size="10" class="mut" fill="#64748b">Rule: leaf–spine only; no leaf–leaf or spine–spine transit</text>
</svg>''')

SVG_DISCOVERY = textwrap.dedent('''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 620 200" role="img">
  <text x="310" y="20" text-anchor="middle" font-weight="700">Fabric discovery (simplified)</text>
  <rect x="20" y="50" width="90" height="40" rx="6" fill="#fae8ff" stroke="#a855f7"/><text x="65" y="75" text-anchor="middle" font-size="11">APIC</text>
  <rect x="140" y="50" width="90" height="40" rx="6" fill="#bbf7d0" stroke="#16a34a"/><text x="185" y="75" text-anchor="middle" font-size="11">Leaf</text>
  <text x="280" y="75" font-size="11">1 LLDP</text>
  <text x="280" y="95" font-size="11">2 Infra VLAN (e.g. 3967)</text>
  <text x="280" y="115" font-size="11">3 DHCP → TEP IP</text>
  <text x="280" y="135" font-size="11">4 Register with APIC</text>
  <rect x="480" y="50" width="120" height="40" rx="6" fill="#dbeafe" stroke="#2563eb"/><text x="540" y="75" text-anchor="middle" font-size="11">Spine / fabric</text>
  <line x1="110" y1="70" x2="140" y2="70" stroke="#64748b" marker-end="url(#a)"/>
  <line x1="230" y1="70" x2="480" y2="70" stroke="#64748b"/>
  <defs><marker id="a" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6" fill="#64748b"/></marker></defs>
</svg>''')

SVG_ISIS = textwrap.dedent('''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 240" role="img">
  <text x="260" y="22" text-anchor="middle" font-weight="700">Underlay: IS-IS in overlay-1 VRF + TEP pool</text>
  <rect x="30" y="50" width="460" height="70" rx="8" fill="none" stroke="#94a3b8" stroke-dasharray="6 4"/>
  <text x="260" y="70" text-anchor="middle" font-size="11">VRF overlay-1 (fabric infrastructure)</text>
  <circle cx="100" cy="110" r="24" fill="#e2e8f0" stroke="#64748b"/><text x="100" y="115" text-anchor="middle" font-size="10">TEP</text>
  <circle cx="260" cy="110" r="24" fill="#e2e8f0" stroke="#64748b"/><text x="260" y="115" text-anchor="middle" font-size="10">TEP</text>
  <circle cx="420" cy="110" r="24" fill="#e2e8f0" stroke="#64748b"/><text x="420" y="115" text-anchor="middle" font-size="10">TEP</text>
  <line x1="124" y1="110" x2="236" y2="110" stroke="#2563eb" stroke-width="2"/><text x="180" y="105" text-anchor="middle" font-size="9">IS-IS adj</text>
  <text x="260" y="175" text-anchor="middle" font-size="11">Data-plane VXLAN uses VTEP addresses from TEP pool (verify sizing on your release)</text>
  <text x="260" y="195" text-anchor="middle" font-size="11" class="mut" fill="#64748b">Tenant overlay = separate control (COOP); underlay ≠ tenant routing</text>
</svg>''')

SVG_APIC_CLUSTER = textwrap.dedent('''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 220" role="img">
  <text x="270" y="22" text-anchor="middle" font-weight="700">APIC cluster (typical 3-node)</text>
  <rect x="60" y="50" width="100" height="50" rx="6" fill="#fae8ff" stroke="#a855f7"/>
  <rect x="220" y="50" width="100" height="50" rx="6" fill="#fae8ff" stroke="#a855f7"/>
  <rect x="380" y="50" width="100" height="50" rx="6" fill="#fae8ff" stroke="#a855f7"/>
  <text x="110" y="80" text-anchor="middle" font-size="11">APIC-1</text>
  <text x="270" y="80" text-anchor="middle" font-size="11">APIC-2</text>
  <text x="430" y="80" text-anchor="middle" font-size="11">APIC-3</text>
  <line x1="110" y1="100" x2="270" y2="100" stroke="#64748b"/>
  <line x1="270" y1="100" x2="430" y2="100" stroke="#64748b"/>
  <text x="270" y="135" text-anchor="middle" font-size="11">MIT DB sharded (e.g. 32 shards) · 3 replicas · quorum majority</text>
  <text x="270" y="165" text-anchor="middle" font-size="10" class="mut" fill="#64748b">Split-brain: minority partition read-only; verify 5/7 sizing for large fabrics</text>
</svg>''')


def fig(svg: str, cap: str, aid: str) -> str:
    return f'<figure class="diag" role="group" aria-labelledby="{aid}">{svg}<figcaption id="{aid}">{esc(cap)}</figcaption></figure>'


def bau_block(items: list[str], cli: list[str]) -> str:
    lis = "".join(f"<li>{x}</li>" for x in items)
    codes = "".join(f"<li><code>{esc(c)}</code></li>" for c in cli)
    return f'''<aside class="bau" aria-labelledby="bau-h"><h2 id="bau-h">BAU — day-2 operations</h2><ul>{lis}</ul><p><strong>Verification CLI</strong></p><ul>{codes}</ul></aside>'''

def chk_block(qas: list[tuple[str, str]]) -> str:
    inner = "".join(checkpoint(q, a) for q, a in qas)
    return f'<section class="chk" aria-labelledby="chk-h"><h2 id="chk-h">Interview / CCIE checkpoints</h2>{inner}</section>'


def build_class_01() -> str:
    body = ""
    body += '<section class="topic"><h2>Why ACI, and why 2005–2010?</h2>'
    body += row2(
        "<p>Vishnu opens by arguing that legacy data-center pain is still relevant: thousands of production fabrics run designs rooted in the 2005–2010 era. The course uses history so new engineers feel why ACI exists, not only what buttons to click.</p>",
        "<p>For Aung: map this to <em>your</em> BAU — count how many config touches a single VLAN change still needs. ACI ROI is often justified on change risk and speed, not only bandwidth. Align study with <a href=\"/aci-lab-guide/aci-basics/\">ACI basics</a> lab vocabulary early.</p>",
    )
    body += row2(
        "<p>The story follows <strong>Rahul</strong>, a bank network engineer (Bharat Heritage Bank). His team runs a small but real three-tier data center: access, distribution/aggregation, and core.</p>",
        "<p>Architect view: persona-based storytelling matches how you sell design to application owners — tie each legacy pain to a measurable ops metric (MTTR, change window length, audit findings).</p>",
    )
    body += fig(SVG_3TIER, "Three-tier reference topology from the class narrative", "d1")
    body += adv_table([
        ("3-tier DC design", "Familiar; clear role separation; works for north–south heavy traffic", "STP blocks links; east–west hairpins; gateway on agg; VLAN sprawl"),
        ("Per-box CLI truth", "Fine-grained control on each device", "Drift; no single source of truth; hard audits"),
        ("VLAN + SVI + HSRP", "Simple default gateway model", "One active gateway; stretched VLANs; failure domains blur"),
    ])
    body += "</section>"

    body += '<section class="topic"><h2>Legacy pain the class highlights</h2>'
    body += row2(
        "<p><strong>Spanning Tree</strong> leaves redundant uplinks unused — often only ~50% of bandwidth is available. East–west VM traffic may trombone through the core.</p>",
        "<p>CCIE: know STP variants (RSTP/MST) and why routed access or VXLAN fabrics avoid L2 loops entirely. BAU: document which links are blocking per VLAN before any migration.</p>",
    )
    body += row2(
        "<p><strong>Virtualization</strong> increased MAC/IP mobility; VLANs multiplied; firewall rules became IP-centric and brittle.</p>",
        "<p>ACI answer (foreshadowed): endpoint groups and contracts decouple policy from IP. See <a href=\"/zfrontier/3diffsvxlan/\">3DiffsVXLAN</a> for contrast with classic BGP EVPN DC designs.</p>",
    )
    body += row2(
        "<p><strong>Rahul’s wish list</strong>: use all links, automate, stop box-by-box surgery, stop stretching VLANs, centralize policy, integrate firewall/LB without constant reruns.</p>",
        "<p>That list is your discovery script for brownfield workshops. Capture it in NSoT (NaC/Terraform) requirements — <a href=\"/zfrontier/nac-cli/\">NaC CLI</a> validate/plan gates help enforce it.</p>",
    )
    body += adv_table([
        ("vPC (class mentions, then defers)", "Active-active L2 without STP block on peer-link", "Not a routing fabric; peer-link risk; still box-by-box"),
        ("ACI controller model (preview)", "Central policy; fabric automation; spine–leaf", "Operational learning curve; licensing; HA planning for APIC"),
    ])
    body += "</section>"

    body += bau_block(
        [
            "Baseline legacy DC: spanning-tree root placement, HSRP/VRRP groups, VLAN inventory before any ACI POC.",
            "Health: unused uplink capacity (iperf/traffic matrix), change tickets tied to multi-device edits.",
            "Do not stretch VLANs into ACI without an explicit L2 extension design (MSO/BD stretch) — verify on your ACI release guide.",
        ],
        ["show spanning-tree root", "show vpc", "show hsrp brief", "show vlan brief"],
    )
    body += chk_block([
        ("Why does the instructor anchor on 2005–2010 instead of jumping straight to VXLAN?", "Those designs explain STP blocked links, aggregation gateways, and VLAN sprawl that ACI still replaces in live brownfield sites."),
        ("What problem does Rahul’s wish list encode?", "Operations wants ECMP-friendly routing, automation, policy centralization, and integrated L4–7 without per-device CLI sprawl."),
    ])
    return body


def build_class_02() -> str:
    body = '<section class="topic"><h2>From problems to a routed fabric</h2>'
    body += row2(
        "<p>Class 2 recaps legacy limits, then introduces <strong>ECMP</strong>: when the network is routed IP end-to-end, multiple equal-cost paths can be active instead of STP-blocking duplicates.</p>",
        "<p>Design: ECMP needs consistent loopbacks, symmetric hashing awareness, and BFD for fast failure. For AI/ML elephant flows, hashing polarization is a real BAU issue — document flow entropy and link capacity.</p>",
    )
    body += fig(SVG_ECMP, "STP single forward path versus ECMP load sharing", "d2")
    body += row2(
        "<p>The instructor builds a <strong>routed fabric</strong> idea: every leaf/spine runs a routing protocol (later named IS-IS in ACI), VTEPs advertise reachability, and overlays carry tenant traffic.</p>",
        "<p>CCIE distinction: underlay reachability (TEP/IS-IS in overlay-1) vs tenant control plane (COOP). Do not conflate with customer BGP EVPN unless using an external fabric (verify interoperability matrix).</p>",
    )
    body += row2(
        "<p>VLAN stretching across sites is called out as dangerous: flooding domains grow, failure domains merge, and operations complexity explodes.</p>",
        "<p>Architect: prefer L3 everywhere + distributed anycast gateway; use Multi-Pod/Multi-Site or L2 policies only where the app truly requires it — see <a href=\"/zfrontier/arr-largepod/\">ARR Large Pod</a> scaling notes.</p>",
    )
    body += adv_table([
        ("ECMP", "Full bandwidth; fast reconvergence with modern IGP", "Uneven hashing; troubleshooting harder than single-path STP"),
        ("Routed spine–leaf (concept)", "Non-blocking; predictable latency", "More IPs and routing design work upfront"),
        ("COOP (named, not detailed yet)", "Cisco-optimized endpoint sync in ACI", "Not open BGP EVPN; different troubleshooting toolkit"),
    ])
    body += "</section>"
    body += bau_block(
        [
            "Before enabling ECMP: verify MTU end-to-end, consistent metrics, and max-paths settings.",
            "Capture pre-change traceroute/MTR east–west paths; compare after fabric bring-up.",
            "Common mistake: mixing L2 VLAN extension with new routed underlay without migration plan.",
        ],
        ["show ip route", "show ip route summary", "show bfd neighbors", "show interface counters errors"],
    )
    body += chk_block([
        ("Why does STP waste bandwidth in the class example?", "Only one alternate uplink forwards per VLAN; the rest are blocking to prevent loops."),
        ("When the class says ‘break ACI into pieces’, what is the learning goal?", "Understand routed underlay and automation before naming tenants, contracts, and APIC objects."),
    ])
    return body


def build_class_03a() -> str:
    body = '<section class="topic"><h2>Spine–leaf versus three-tier</h2>'
    body += row2(
        "<p>Class 3 part 1 positions the course in four parts; classes 1–2 were motivation. Now: <strong>spine–leaf</strong> replaces access–aggregation–core for the pod.</p>",
        "<p>Rule set for CCIE labs: every leaf connects to every spine; no leaf–leaf transit; no spine–spine; gateways move toward leaves (distributed anycast / pervasive gateway in ACI).</p>",
    )
    body += fig(SVG_SPINE_LEAF, "Spine–leaf rules and APIC attachment to a leaf", "d3a")
    body += row2(
        "<p><strong>HSRP/VRRP</strong> on aggregation switches means one active gateway per VLAN — standby capacity is wasted and traffic may hairpin.</p>",
        "<p>ACI uses fabric-wide gateway learning (COOP + proxy) with anycast MAC/IP on leaves — verify feature/version for your platform (Gen1 vs Gen2+ gateways).</p>",
    )
    body += row2(
        "<p><strong>vPC</strong> solves L2 dual-active attachments but does not fix routing fabric, automation, or policy model by itself.</p>",
        "<p>BAU: vPC failure scenarios (peer-link, keepalive, orphaned ports) remain relevant when connecting legacy compute to ACI in migration.</p>",
    )
    body += adv_table([
        ("HSRP/VRRP", "Simple; well understood", "Active/standby waste; per-VLAN state"),
        ("vPC", "Dual-active L2 to host", "Domain limits; peer-link; not a policy framework"),
        ("Spine–leaf", "Scale-out bandwidth; fixed hop count", "More switches; cabling discipline; controller dependency"),
    ])
    body += "</section>"
    body += bau_block(
        [
            "Validate cabling matrix against approved spine–leaf patterns before discovery.",
            "Firewall/LB on leaf: plan L3Out/service graph early — class defers detail to later lessons.",
            "Use GUI scenarios for fabric overview: <a href=\"/zfrontier/ACI-GUI-Scenarios/fabric/\">ACI GUI · Fabric</a>.",
        ],
        ["show lldp neighbors", "show vpc brief", "show hsrp brief", "show ip interface brief"],
    )
    body += chk_block([
        ("Why must leaf switches not act as transit between other leaves?", "It breaks non-blocking CLOS assumptions and complicates latency, buffer, and policy placement."),
        ("Where does the default gateway live in the new model?", "On the leaf (distributed gateway), not the aggregation pair."),
    ])
    return body


def build_class_03b() -> str:
    body = '<section class="topic"><h2>Why “fabric” and discovery overview</h2>'
    body += row2(
        "<p>The name <strong>fabric</strong> implies woven connectivity — any leaf reachable via uniform rules. APIC attaches to a <strong>leaf</strong>, not spines, in the class design.</p>",
        "<p>Physical: APIC ports are standard 10G/25G; use supported transceiver matrix. OOB management on dedicated mgmt network — separate from TEP — see <a href=\"/aci-gui/static-node-management-addresses/\">static node management</a> GUI guide.</p>",
    )
    body += row2(
        "<p>Rahul’s nightmare list: per-leaf loopbacks, infra IPs, routing protocol, naming — all box-by-box. APIC automation replaces that after discovery.</p>",
        "<p>Day-1 planning: TEP pool, infra VLAN, node IDs, firmware compatibility matrix (APIC ↔ leaf/spine), MTU 9150/9216 jumbo on underlay — document in build book.</p>",
    )
    body += fig(SVG_DISCOVERY, "Discovery chain: LLDP → infra VLAN → DHCP → TEP → register", "d3b")
    body += row2(
        "<p>Discovery steps include <strong>LLDP</strong>, infra VLAN (default <strong>3967</strong> if unchanged), <strong>DHCP</strong> for TEP addresses, and registration with APIC.</p>",
        "<p>Sizing: TEP pool must cover current nodes + expansion + Multi-Pod/site if planned (verify Cisco SRND for your version). Avoid overlapping with campus RFC1918 without route leaking plan.</p>",
    )
    body += row2(
        "<p><strong>MTU</strong> must be jumbo end-to-end for VXLAN encap overhead. Q&A contrasts <strong>COOP</strong> (ACI proprietary endpoint control) vs <strong>BGP EVPN</strong> in open fabrics.</p>",
        "<p>COOP uses IS-IS underlay info but separate endpoint database; troubleshooting uses <code>show coop internal info</code> and MIT. External L3Out may still use MP-BGP — do not confuse planes.</p>",
    )
    body += adv_table([
        ("Fabric discovery", "Zero-touch bring-up; consistent addressing", "DHCP/TEP misconfig = dead on arrival; needs disciplined cabling"),
        ("Infra VLAN 3967 (default)", "Well-documented default", "Must not overlap; change requires fabric policy consistency"),
        ("COOP vs BGP EVPN", "COOP integrated with APIC policy model", "Different from multi-vendor EVPN; skills transfer partially"),
    ])
    body += "</section>"
    body += bau_block(
        [
            "Discovery failures: check LLDP on APIC↔leaf, infra VLAN allowed on trunk, DHCP relay/pool, cable transceiver parity.",
            "Export APIC config / MIT backups before major changes; use audit logs for discovery events.",
            "Upgrade: follow ISSU/matrix; read release notes for COOP/IS-IS changes (verify on your version).",
        ],
        [
            "acidiag fnvread",
            "show lldp neighbors",
            "show system internal dhcp info",
            "show tep pool",
            "show coop internal info global",
        ],
    )
    body += chk_block([
        ("Why is APIC connected only to a leaf?", "Keeps management on the same discovery domain as compute attachment; spines stay focused on forwarding underlay."),
        ("What does the infra VLAN carry?", "In-band fabric infrastructure (TEP DHCP/control) separate from tenant bridge domains."),
        ("Is COOP the same as BGP EVPN?", "No — COOP is Cisco ACI’s endpoint/control distribution; BGP EVPN is the open standard used in other VXLAN fabrics."),
    ])
    return body


def build_class_04() -> str:
    body = '<section class="topic"><h2>14-step discovery recap &amp; IS-IS underlay</h2>'
    body += row2(
        "<p>Class 4 recaps ~14 discovery steps so operators understand what APIC automates: LLDP, policies, certificates, TEP assignment, firmware compatibility checks, node registration.</p>",
        "<p>Do not memorize all 14 for the lab — know enough to triage which phase failed (L2 vs DHCP vs cert vs policy).</p>",
    )
    body += fig(SVG_DISCOVERY, "Discovery timeline (same logical chain as class 3 part 2)", "d4a")
    body += row2(
        "<p>Underlay routing is <strong>IS-IS</strong> running in <strong>overlay-1</strong> VRF (fabric infrastructure). This builds the ‘road’ for TEP/VTEP reachability.</p>",
        "<p>Commands: <code>show isis adjacency vrf overlay-1</code>, <code>show ip route vrf overlay-1</code>. MP-BGP on spines appears in L3Out/EVPN interop contexts — separate from underlay IS-IS.</p>",
    )
    body += fig(SVG_ISIS, "TEP addresses and IS-IS adjacencies in overlay-1", "d4b")
    body += row2(
        "<p><strong>APIC clustering</strong>: sizes 3, 5, or 7 nodes; MIT database sharded (class mentions 32 shards, 3 replicas); quorum for writes.</p>",
        "<p>Split-brain: minority partition read-only; standby APIC in some releases — verify cluster guide. Gen1 vs Gen2 APIC capacity differs; virtual APIC (vAPIC) supported for lab — confirm licensing.</p>",
    )
    body += row2(
        "<p>The recap lists scripted phases: physical attach, LLDP learn, apply policies, trust certs, assign TEPs, register nodes, validate versions — the UI ‘discovery’ wizard hides the sequence.</p>",
        "<p>Architect: keep a written Day-0 checklist (cabling, OOB, TEP, NTP, DNS, firmware bundle) matching <a href=\"/aci-gui/create-pod-policy-group/\">pod policy</a> objects. Firmware compatibility is version-dependent — always check the matrix before mixed clusters.</p>",
    )
    body += "<h3>Discovery phases (class recap)</h3><ol class=\"steps\"><li>Cabling &amp; power</li><li>APIC IP / cluster bootstrap</li><li>LLDP neighbor learn</li><li>Infra VLAN &amp; policies pushed</li><li>DHCP / TEP pool assignment</li><li>Certificate exchange</li><li>Node ID / name registration</li><li>IS-IS overlay-1 adjacency</li><li>Fabric health / version check</li><li>Operational policies (optional)</li><li>Ready for tenant config</li></ol>"
    body += row2(
        "<p>Course defers <strong>multi-pod / multi-site / remote leaf</strong> but names them as scale-out paths once single-pod discovery works.</p>",
        "<p>When Aung hits fabric limits, use <a href=\"/zfrontier/aci-multipod-forms/\">Multi-Pod forms</a>, <a href=\"/zfrontier/aci-multisite-forms/\">Multi-Site</a>, or remote leaf guides — IPN/ISN MTU and TEP planning repeat at larger scale.</p>",
    )
    body += fig(SVG_APIC_CLUSTER, "Three-node APIC quorum and sharding (conceptual)", "d4c")
    body += adv_table([
        ("IS-IS underlay (overlay-1)", "Fast convergence; familiar in DC; fits TEP tracking", "IS-IS skills gap in enterprise teams"),
        ("APIC cluster 3-node", "Minimum production HA; simpler quorum", "Maintenance windows need two-node tolerance planning"),
        ("APIC cluster 5/7", "Higher read scale / larger MIT", "Higher cost; stricter upgrade choreography"),
        ("TEP pool planning", "Enables smooth expansion", "Exhaustion is painful; overlaps break discovery"),
    ])
    body += "</section>"
    body += bau_block(
        [
            "Weekly: APIC cluster health, disk/MEM alerts, cert expiry, backup job success.",
            "RMA: replace node with same node ID; follow Cisco RMA doc; validate MIT sync before decommission.",
            "Health scores in GUI + faults/chassis — tie to ITIL if you use <a href=\"/report17-aoapic-monitoring/\">Report 17 monitoring</a>.",
        ],
        [
            "acidiag avread",
            "show isis adjacency vrf overlay-1",
            "show ip route vrf overlay-1",
            "cat /mit/sys/summary",
            "moquery -c fabricNode",
        ],
    )
    body += chk_block([
        ("Which VRF carries fabric TEP underlay routes?", "overlay-1 (infrastructure VRF), not a user tenant VRF."),
        ("Why odd-numbered APIC clusters?", "Maintains quorum majority for MIT writes during single failure."),
        ("After discovery, what should IS-IS show on a healthy leaf?", "Full adjacency to spines (and expected tier) in overlay-1 with TEP routes installed."),
    ])
    return body


SVG_VXLAN_MTU = textwrap.dedent('''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 340" role="img">
  <text x="320" y="22" text-anchor="middle" font-weight="700" font-size="14">VXLAN encapsulation byte budget (typical tenant frame)</text>
  <rect x="40" y="50" width="560" height="36" rx="4" fill="#fef3c7" stroke="#d97706"/><text x="320" y="72" text-anchor="middle" font-size="11">Outer Eth 14B (+4B dot1q) · Outer IP 20B · UDP 8B · VXLAN 8B</text>
  <rect x="80" y="96" width="480" height="36" rx="4" fill="#dbeafe" stroke="#2563eb"/><text x="320" y="118" text-anchor="middle" font-size="11">Inner Eth 14B · Inner IP 20B · TCP 20B · payload (MSS ≈ 1460B at 1500B IP MTU)</text>
  <rect x="140" y="142" width="360" height="28" rx="4" fill="#bbf7d0" stroke="#16a34a"/><text x="320" y="160" text-anchor="middle" font-size="10">Total overlay on wire ≈ 1500 + 50B (54B with dot1q) → ~1550–1554B</text>
  <rect x="60" y="190" width="520" height="44" rx="6" fill="none" stroke="#7c3aed" stroke-width="2" stroke-dasharray="6 4"/>
  <text x="320" y="210" text-anchor="middle" font-size="11" font-weight="600">ACI fabric jumbo headroom (class + field BAU)</text>
  <text x="320" y="228" text-anchor="middle" font-size="10" fill="#64748b">Host/jumbo payload target ~9000B · underlay often 9150–9216B · compare L2 vs L3Out MTU separately</text>
  <line x1="120" y1="250" x2="520" y2="250" stroke="#94a3b8"/>
  <rect x="120" y="258" width="310" height="22" rx="3" fill="#2563eb" opacity="0.75"/>
  <rect x="430" y="258" width="90" height="22" rx="3" fill="#e2e8f0" stroke="#64748b"/>
  <text x="275" y="273" text-anchor="middle" font-size="9" fill="#fff">1550B encapsulated tenant ping</text>
  <text x="475" y="273" text-anchor="middle" font-size="9">spare</text>
  <text x="320" y="310" text-anchor="middle" font-size="10" class="mut" fill="#64748b">GRE legacy overlay ≈ +24B; Path MTU Discovery / DF avoids silent mid-path fragmentation</text>
</svg>''')

SVG_ARP_FLOOD = textwrap.dedent('''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 400" role="img">
  <text x="360" y="22" text-anchor="middle" font-weight="700" font-size="14">ARP flooding packet walk (L2 VNI, multicast tree — conceptual)</text>
  <rect x="30" y="300" width="70" height="44" rx="6" fill="#fef3c7" stroke="#d97706"/><text x="65" y="328" text-anchor="middle" font-size="10">Host A</text>
  <rect x="130" y="270" width="80" height="50" rx="6" fill="#bbf7d0" stroke="#16a34a"/><text x="170" y="292" text-anchor="middle" font-size="10">Leaf 1</text><text x="170" y="308" text-anchor="middle" font-size="9">VTEP 1.1.1.1</text>
  <rect x="300" y="60" width="80" height="44" rx="6" fill="#dbeafe" stroke="#2563eb"/><text x="340" y="88" text-anchor="middle" font-size="10">Spine 1</text>
  <rect x="420" y="60" width="80" height="44" rx="6" fill="#dbeafe" stroke="#2563eb"/><text x="460" y="88" text-anchor="middle" font-size="10">Spine 2</text>
  <rect x="280" y="270" width="80" height="50" rx="6" fill="#f1f5f9" stroke="#94a3b8" stroke-dasharray="4 3"/><text x="320" y="300" text-anchor="middle" font-size="10">Leaf 2</text><text x="320" y="312" text-anchor="middle" font-size="8">no VLAN/BD</text>
  <rect x="500" y="270" width="80" height="50" rx="6" fill="#bbf7d0" stroke="#16a34a"/><text x="540" y="292" text-anchor="middle" font-size="10">Leaf 3</text><text x="540" y="308" text-anchor="middle" font-size="9">VTEP 3.3.3.3</text>
  <rect x="620" y="300" width="70" height="44" rx="6" fill="#fef3c7" stroke="#d97706"/><text x="655" y="328" text-anchor="middle" font-size="10">Host B</text>
  <path d="M100,322 L130,295" stroke="#d97706" stroke-width="2" marker-end="url(#arp)"/>
  <path d="M210,285 L300,100" stroke="#7c3aed" stroke-width="2" marker-end="url(#arp)"/>
  <text x="240" y="175" font-size="9" fill="#7c3aed">UDP/VNI 5010 · dst 225.x (GIPo)</text>
  <path d="M380,104 L540,285" stroke="#16a34a" stroke-width="2" marker-end="url(#arp)"/>
  <text x="430" y="200" font-size="9" fill="#16a34a">IS-IS FTAG tree → interested leaves only</text>
  <path d="M210,295 L315,295" stroke="#94a3b8" stroke-dasharray="5 4"/>
  <text x="262" y="288" font-size="8" fill="#64748b">local flood if same BD on Leaf 1</text>
  <path d="M580,295 L620,322" stroke="#d97706" stroke-width="2"/>
  <rect x="40" y="355" width="640" height="36" rx="6" fill="#ede9fe" stroke="#7c3aed"/>
  <text x="360" y="372" text-anchor="middle" font-size="10">Multi-Pod: both spines ↔ IPN so BUM/ARP reaches remote pod BD (BIDIR-PIM / underlay multicast per design guide)</text>
  <defs><marker id="arp" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6" fill="#7c3aed"/></marker></defs>
</svg>''')


def build_class_06() -> str:
    body = '<section class="topic"><h2>Part 1 — IP MTU, TCP MSS, GRE &amp; VXLAN overhead</h2>'
    body += row2(
        "<p><strong>IP MTU</strong> (here, Ethernet’s max IP payload) is typically <strong>1500 bytes</strong>. TCP negotiates <strong>MSS</strong> (often ~<strong>1460B</strong> = 1500 − 20B IP − 20B TCP, options aside). Apps send segments that must fit the path MTU.</p>",
        "<p>BAU: black-hole PMTUD (DF set, ICMP filtered) still appears on DC WAN and cloud handoffs. Symptom: TCP works for small payloads, stalls on bulk. Verify with <code>ping -M do -s …</code> from a host <em>and</em> from leaf sourced in the right VRF.</p>",
    )
    body += row2(
        "<p><strong>GRE</strong> adds ~<strong>24 bytes</strong> (outer IP + GRE). If a 1500B IP packet is wrapped, the outer frame exceeds 1500 → <strong>fragmentation</strong> at a smaller-MTU hop or GRE tunnel MTU tuning (e.g. 1476B inner). Alternatives: raise physical MTU or use PMTUD.</p>",
        "<p>Design: document end-to-end MTU on brownfield migrations (firewall, IPS, cloud vNIC). For overlays, increase underlay (jumbo) <em>before</em> turning on large host frames — Cisco ACI commonly targets <strong>~9000B</strong> fabric payload with underlay <strong>9150–9216B</strong> (confirm on your platform/release).</p>",
    )
    body += row2(
        "<p><strong>VXLAN</strong> on ACI adds roughly <strong>50 bytes</strong> (outer Eth 14 + IP 20 + UDP 8 + VXLAN 8; <strong>54B</strong> if dot1q is in the path). Instructor’s classroom math: 1500B tenant + 50B ≈ 1550B on the fabric — well inside a 9K jumbo headroom.</p>",
        "<p><strong>L2 vs L3Out</strong>: jumbo on leaf↔spine links does not automatically fix MTU on an external L3Out. Set <code>l3extOut</code> / interface policy MTU to match the peer. Mismatch shows as intermittent SSH/HTTPS, iSCSI drops, or BGP idle while ICMP small packets work.</p>",
    )
    body += fig(SVG_VXLAN_MTU, "Encapsulation stack: ~1550B overlay frame inside ACI jumbo fabric", "d6a")
    body += adv_table([
        ("Raise interface MTU/jumbo", "Carries larger overlays without fragment", "All hops must agree; forgotten peer breaks PMTUD"),
        ("Lower tunnel/gateway MTU", "Works on 1500 Internet paths", "Caps throughput; easy to misconfigure per-VRF"),
        ("PMTUD + DF", "Avoids fragmentation", "Broken if ICMP ‘unreachable’ filtered"),
        ("ACI auto fabric MTU", "Little Day-0 tuning for VXLAN inside pod", "L3Out / IPN / firewall still manual"),
    ])
    body += "</section>"

    body += '<section class="topic"><h2>Part 2 — First data-plane walk: ARP flooding</h2>'
    body += row2(
        "<p>Host A (10.10) pings Host B (10.20) on the same BD/VLAN. Without B’s MAC, A sends <strong>ARP Request</strong>: sender MAC/IP filled; target IP = 10.20; target MAC = 0. On the wire to the leaf, outer dest MAC = <strong>FF:FF:FF:FF:FF:FF</strong>.</p>",
        "<p>Classic ARP fields remain visible on the server; only the <em>fabric</em> path changes. Teach ops to capture on server <em>and</em> on leaf (ERSPAN) when chasing ‘ARP works on one leaf only’ bugs.</p>",
    )
    body += row2(
        "<p>APIC maps VLAN/BD → <strong>VNI</strong> (e.g. 5010 for VLAN 10) and a <strong>GIPo</strong> multicast address (<strong>225.0.0.0/8</strong> range at fabric setup). Leaves with that BD join the group so the fabric knows who wants BUM for that segment.</p>",
        "<p>Verify mapping: <code>moquery -c fvBD</code> (segment, GIPo), <code>moquery -c overlayEncap</code>. Wrong GIPo pool → ARP never reaches a remote leaf even if ISIS underlay is fine.</p>",
    )
    body += row2(
        "<p>Ingress leaf encapsulates ARP into <strong>VXLAN</strong>: VNI, outer src = leaf VTEP (1.1.1.1), outer dst = <strong>GIPo</strong> (225.x.x.x) with derived multicast MAC. Packet ECMPs to a spine; spine uses ISIS-built <strong>FTAG</strong> multicast tree — only leaves that joined the group receive copies (not head-end replication to every VTEP).</p>",
        "<p>Contrast BGP EVPN head-end replication (N copies to all PEs). ACI’s tree + GIPo is why class calls this the hardest packet walk — later flows reuse learned endpoints and COOP.</p>",
    )
    body += row2(
        "<p><strong>IS-IS does two jobs</strong>: (1) unicast reachability between VTEPs; (2) multicast trees rooted at each spine (multiple trees for ECMP hashing). Leaf 3, not Leaf 2, registered interest for VLAN 10.</p>",
        "<p>CLI: <code>show isis multicast tree …</code> (release-specific), <code>show system internal epm multicast</code>. Spine does not terminate ARP; it replicates down interested branches.</p>",
    )
    body += row2(
        "<p>ARP Reply is <strong>unicast</strong> VXLAN to 1.1.1.1. Leaves learn <strong>AAA ↔ 1.1.1.1</strong> and <strong>BBB ↔ 3.3.3.3</strong>. Subsequent ICMP ping uses unicast VXLAN (VNI 5010, dst VTEP 3.3.3.3). Same-leaf hosts flood locally and may never touch spine.</p>",
        "<p>BD knobs (tenant policy): <strong>ARP Flooding</strong>, <strong>L2 Unknown Unicast</strong> (hardware proxy vs flood), <strong>Unicast Routing</strong>, <strong>Endpoint Learning</strong>. Disabling ARP flood without proxy breaks silent hosts.</p>",
    )
    body += fig(SVG_ARP_FLOOD, "ARP request: access flood → VXLAN/GIPo → spine FTAG tree → interested egress leaves", "d6b")
    body += "</section>"

    body += '<section class="topic"><h2>Part 3 — Multi-Pod IPN &amp; dual-spine ARP</h2>'
    body += row2(
        "<p>Stretched VLAN/BD across pods needs ARP/BUM to reach leaves in <strong>Pod 2</strong>. Class closes with <strong>both spines</strong> connected to the <strong>IPN</strong> so multidestination traffic can enter/leave the pod from either spine — redundancy for ARP, not only unicast.</p>",
        "<p>Architect: IPN is routed multicast-capable fabric (often <strong>BIDIR-PIM</strong> + IGMP/MLD snooping policies per multi-pod guide). MTU on IPN must carry VXLAN + optional header growth; treat IPN like a second underlay validation pass.</p>",
    )
    body += row2(
        "<p>If ECMP sends the encapsulated ARP to Spine 2, Spine 2’s own ISIS tree forwards to interested local leaves; with IPN, copies can also reach the remote pod’s spine/leaf pair. Without dual-spine IPN attachment, remote hosts in the same BD would miss ARP requests.</p>",
        "<p>Deep dive: <a href=\"/aci-multipod/\">Multi-Pod hub</a>, <a href=\"/zfrontier/aci-multipod-forms/\">Multi-Pod forms</a>. COOP + inter-pod control plane are later classes — this page is data-plane BUM only.</p>",
    )
    body += adv_table([
        ("GIPo + FTAG BUM", "Efficient ARP vs head-end replication", "Harder to troubleshoot than unicast show endpoint"),
        ("Per-spine multicast trees", "Load spread across spines", "Rebuild/convergence after spine failure re-floods BUM"),
        ("Dual-spine IPN", "ARP reaches stretched BD in remote pod", "IPN multicast misconfig = asymmetric reachability"),
    ])
    body += "</section>"

    body += bau_block(
        [
            "Symptoms: VM on one leaf resolves ARP, same EPG on another leaf does not — suspect GIPo join, BD flood flags, or missing IPN multicast.",
            "After spine RMA: expect temporary BUM reconvergence; watch fault counts and endpoint learning on both pods.",
            "Jumbo: if only large TCP flows fail, compare server MTU, BD encap, leaf access MTU, and L3Out policy before opening TAC.",
            "Use <code>ftriage</code> / tech-support for ARP–endpoint mismatches in production (per Cisco SR guidance).",
        ],
        [
            "show endpoint ip <addr>",
            "show endpoint mac <mac>",
            "show ip arp vrf <tenant>",
            "show system internal epm",
            "show interface ethernet X/Y mtu",
            "show interface port-channel X mtu",
            "moquery -c fvBD",
            "moquery -c fvAEPg",
            "ping -M do -s 8972 <dst> vrf overlay-1",
            "ftriage",
        ],
    )
    body += chk_block([
        ("Why is MSS ~1460 on a 1500-byte Ethernet?", "1500 IP MTU minus 20B IPv4 and 20B TCP headers (no options)."),
        ("Why does ARP use 225.x.x.x inside the fabric instead of flooding to every VTEP?", "GIPo groups interested leaves per BD/VNI; ISIS FTAG trees replicate only where the BD is present."),
        ("After the first ARP exchange, does ping still use multicast?", "No — unicast VXLAN to the remote VTEP using learned MAC/IP bindings; multicast was control-plane assist for discovery."),
        ("Why connect both spines to the IPN for multi-pod stretched L2?", "So BUM/ARP from either spine path can reach the remote pod; single-spine IPN attach risks one-sided flooding gaps."),
        ("Name two BD settings that change ARP behavior.", "ARP Flooding on/off; L2 Unknown Unicast (hardware proxy vs flood); also Endpoint Learning and Unicast Routing for routed BDs."),
    ])
    return body


PAGES = [
    dict(
        file="index.html",
        title="ACI From Scratch — Vishnu Dutt (zFrontier hub)",
        desc="Six static study pages for ACI Absolutely From Scratch: legacy DC, ECMP, spine-leaf, discovery, IS-IS underlay, APIC cluster, MTU/VXLAN and ARP flooding — with CCIE and BAU depth.",
        h1="ACI Absolutely From Scratch",
        lede="Side-by-side study notes for Vishnu Dutt’s opening ACI course (classes 1–6 on the hub), aimed at network engineers moving toward ACI Architect / CCIE Data Center. Each class page pairs a cleaned summary of the transcript with architect and operations depth, diagrams, pros/cons tables, BAU checks, and interview questions.",
        source="Synthesized from class transcripts 1–6 (auto-transcribed). Not an official Cisco course.",
        body_fn=lambda: hub_body(),
        prev=None, next=("class-01-why-aci.html", "Class 1"),
    ),
    dict(
        file="class-01-why-aci.html",
        title="Class 1: Why ACI & legacy DC — ACI From Scratch",
        desc="Class 1 notes: 2005–2010 three-tier data center, STP and virtualization pain, Rahul’s wish list, and why ACI exists.",
        h1="Class 1 — Why ACI & the legacy data center",
        lede="Understanding the 2005–2010 three-tier bank data center, spanning-tree waste, virtualization sprawl, and the network engineer wish list that ACI is meant to answer.",
        source="Source: class 1 transcript (Vishnu Dutt, ACI Absolutely From Scratch).",
        body_fn=build_class_01,
        prev=("index.html", "Hub"),
        next=("class-02-ecmp-routed-fabric.html", "Class 2"),
    ),
    dict(
        file="class-02-ecmp-routed-fabric.html",
        title="Class 2: ECMP & solving legacy problems — ACI From Scratch",
        desc="Class 2 notes: ECMP versus STP, routed fabric concepts, VLAN stretching risks, and intro to COOP.",
        h1="Class 2 — Solving legacy problems (ECMP & routed fabric)",
        lede="From STP-blocked links to equal-cost multipath routing, VLAN stretch pitfalls, and the high-level building blocks of an automated spine–leaf fabric.",
        source="Source: class 2 transcript.",
        body_fn=build_class_02,
        prev=("class-01-why-aci.html", "Class 1"),
        next=("class-03-spine-leaf.html", "Class 3 part 1"),
    ),
    dict(
        file="class-03-spine-leaf.html",
        title="Class 3 part 1: Spine–leaf vs 3-tier — ACI From Scratch",
        desc="Spine-leaf rules, HSRP/VRRP and vPC limits, gateway on leaf, versus classic three-tier aggregation.",
        h1="Class 3 (part 1) — Spine–leaf vs three-tier",
        lede="Why aggregation layers and first-hop redundancy protocols break down at scale, and the fixed rules of a CLOS spine–leaf pod.",
        source="Source: class 3 part 1 transcript.",
        body_fn=build_class_03a,
        prev=("class-02-ecmp-routed-fabric.html", "Class 2"),
        next=("class-04-fabric-discovery.html", "Class 3 part 2"),
    ),
    dict(
        file="class-04-fabric-discovery.html",
        title="Class 3 part 2: Fabric discovery & underlay — ACI From Scratch",
        desc="APIC on leaf, fabric discovery (LLDP, infra VLAN 3967, DHCP, TEP), MTU, COOP vs BGP EVPN Q&A.",
        h1="Class 3 (part 2) — Fabric discovery & underlay prep",
        lede="What ‘fabric’ means, how APIC discovers leaf and spine nodes, and the infrastructure pieces (TEP pool, MTU, COOP) before tenants appear.",
        source="Source: class 3 part 2 transcript.",
        body_fn=build_class_03b,
        prev=("class-03-spine-leaf.html", "Class 3 part 1"),
        next=("class-05-isis-apic-cluster.html", "Class 4"),
    ),
    dict(
        file="class-05-isis-apic-cluster.html",
        title="Class 4: IS-IS overlay-1 & APIC cluster — ACI From Scratch",
        desc="Discovery recap, IS-IS in overlay-1 VRF, TEP/VTEP view, APIC cluster sizing, shards, replicas, quorum, BAU operations.",
        h1="Class 4 — IS-IS underlay & APIC clustering",
        lede="The underlay ‘road’ (IS-IS in overlay-1), TEP addressing, and keeping the APIC MIT database available across 3/5/7 controllers.",
        source="Source: class 4 transcript.",
        body_fn=build_class_04,
        prev=("class-04-fabric-discovery.html", "Class 3 part 2"),
        next=("class-06-mtu-vxlan-arp-flooding.html", "Class 6"),
    ),
    dict(
        file="class-06-mtu-vxlan-arp-flooding.html",
        title="Class 6: MTU, VXLAN overhead & ARP flooding — ACI From Scratch",
        desc="Class 6 notes: IP MTU/MSS, GRE vs VXLAN overhead, fabric jumbo, first ARP flooding packet walk (GIPo, VNI, FTAG), multi-pod IPN BUM, BAU CLI.",
        h1="Class 6 — MTU, VXLAN overhead & ARP flooding packet walk",
        lede="MTU and MSS before overlays, ~50B VXLAN tax inside a 9K fabric, then the first (and hardest) data-plane walk: ARP request encapsulated to GIPo, replicated on ISIS multicast trees, and stretched BD considerations across IPN.",
        source="Source: class 6 transcript.",
        body_fn=build_class_06,
        prev=("class-05-isis-apic-cluster.html", "Class 4"),
        next=None,
    ),
]


def hub_body() -> str:
    cards = """
<div class="kids">
<a class="pbox" style="--c:#15803d" href="class-01-why-aci.html"><h3>Class 1</h3><p>Why ACI, 2005–2010 legacy DC, Rahul’s wish list</p></a>
<a class="pbox" style="--c:#0d9488" href="class-02-ecmp-routed-fabric.html"><h3>Class 2</h3><p>ECMP, routed fabric, VLAN stretch, COOP intro</p></a>
<a class="pbox" style="--c:#2563eb" href="class-03-spine-leaf.html"><h3>Class 3 · part 1</h3><p>Spine–leaf vs 3-tier, HSRP/VRRP, vPC limits</p></a>
<a class="pbox" style="--c:#7c3aed" href="class-04-fabric-discovery.html"><h3>Class 3 · part 2</h3><p>Discovery, LLDP, VLAN 3967, DHCP, TEP, MTU</p></a>
<a class="pbox" style="--c:#0f766e" href="class-05-isis-apic-cluster.html"><h3>Class 4</h3><p>IS-IS overlay-1, APIC cluster, BAU checklist</p></a>
<a class="pbox" style="--c:#be123c" href="class-06-mtu-vxlan-arp-flooding.html"><h3>Class 6</h3><p>IP MTU/MSS, VXLAN overhead, ARP flooding walk, multi-pod IPN</p></a>
</div>
<h2>How to use these pages</h2>
<ul class="tight">
<li>Each section uses a <strong>two-column row</strong>: left = cleaned class summary; right = architect / CCIE / BAU additions.</li>
<li>Diagrams are inline SVG (offline-friendly). Version-specific numbers are marked — verify on your ACI release notes.</li>
<li>Continue into lab-oriented site material: <a href="/roadmap/bridgewhy/cisco-aci/lesson-02/">BridgeWhy lesson 2</a>, <a href="/zfrontier/aci-tenant-design-patterns/">tenant design patterns</a>, <a href="/aci-gui/create-fabric-policies/">fabric policies GUI</a>.</li>
</ul>
<p class="ver-d">Planned later course topics (not in these transcripts): multi-pod, multi-site, remote leaf, contracts, VMM — see <a href="/aci-multipod/">Multi-Pod hub</a>.</p>
"""
    return cards


def main():
    for p in PAGES:
        prev = p.get("prev")
        nxt = p.get("next")
        prev_h, prev_l = (prev[0], prev[1]) if prev else (None, None)
        next_h, next_l = (nxt[0], nxt[1]) if nxt else (None, None)
        html_out = render_page(
            filename=p["file"],
            title=p["title"],
            desc=p["desc"],
            h1=p["h1"],
            lede=p["lede"],
            source_note=p["source"],
            body=p["body_fn"](),
            prev_href=prev_h,
            prev_label=prev_l,
            next_href=next_h,
            next_label=next_l,
        )
        out = ROOT / p["file"]
        out.write_text(html_out, encoding="utf-8")
        print("wrote", out.relative_to(REPO))


if __name__ == "__main__":
    main()