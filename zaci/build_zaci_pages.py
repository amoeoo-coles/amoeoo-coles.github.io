#!/usr/bin/env python3
"""Generate zACI checklist hub and Management Plane build guide."""
from __future__ import annotations

import html
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent
SCRATCH = ROOT.parent / "zfrontier" / "aci-from-scratch"


def esc(s: str) -> str:
    return html.escape(s, quote=False)


def load_fragments():
    head = (SCRATCH / "_shell_head.fragment").read_text()
    start = (SCRATCH / "_body_start.fragment").read_text()
    end = (SCRATCH / "_body_end.fragment").read_text()
    return head, start, end


def inject_head(head: str, title: str, desc: str, css_href: str) -> str:
    head = re.sub(r"<title>[^<]*</title>", f"<title>{esc(title)}</title>", head, count=1)
    head = re.sub(
        r'<meta name="description" content="[^"]*"',
        f'<meta name="description" content="{html.escape(desc, quote=True)}"',
        head,
        count=1,
    )
    extra = f'<link rel="stylesheet" href="{css_href}">\n<style>.zaci-series .kicker{{background:#15803d}}</style>\n'
    return head.replace("</head>", extra + "</head>", 1)


def render_page(
    *,
    rel_css: str,
    title: str,
    desc: str,
    main_html: str,
    footer_title: str,
) -> str:
    head, start, end = load_fragments()
    head = inject_head(head, title, desc, rel_css)
    main = main_html
    return (
        head
        + start
        + main
        + end.replace("🌠 zFrontier", esc(footer_title)).replace(
            "v9 · 1 Dec 2026, 7:13 PM AEDT", "zaci · Dec 2026"
        )
    )


MASTER_VARS = """# zACI Management Plane — master variables (lab template)
fabric:
  oob_vlan: 3967
  oob_subnet: 10.1.0.0/24
  oob_gw: 10.1.0.1
  inb_vlan: 3987
  inb_subnet: 10.98.0.0/24
  inb_gw: 10.98.0.1
  ext_mgmt_cidr: 10.50.0.0/24

mgmt_tenant:
  name: mgmt
  vrf_oob: oob
  vrf_inb: inb
  bd_inb: BD-inb-mgmt
  ap: AP-Mgmt
  epg_jump: EPG-Jump
  epg_mon: EPG-Monitor
  vmm_domain: vmm-vcenter-dc01
  contracts:
    oob: ctr-OOB-ext
    std: ctr-Mgmt-Std

nodes:
  apic:
    - { id: "1", name: apic1, oob: 10.1.0.11/24, inb: 10.98.0.11/24 }
    - { id: "2", name: apic2, oob: 10.1.0.12/24, inb: 10.98.0.12/24 }
    - { id: "3", name: apic3, oob: 10.1.0.13/24, inb: 10.98.0.13/24 }
  spine:
    - { id: "101", name: spine101, oob: 10.1.0.101/24, inb: 10.98.0.101/24 }
  leaf:
    - { id: "201", name: leaf201, oob: 10.1.0.201/24, inb: 10.98.0.201/24 }
"""


SVG_FLOW = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 420" role="img" aria-labelledby="zaci-flow-title">
  <title id="zaci-flow-title">Management plane OOB vs In-Band build order</title>
  <defs>
    <marker id="arr" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill="#64748b"/></marker>
  </defs>
  <text x="460" y="24" text-anchor="middle" font-weight="700" font-size="14">Build order (note steps vs added glue)</text>
  <rect x="20" y="44" width="200" height="56" rx="8" fill="#ffedd5" stroke="#ea580c"/>
  <text x="120" y="68" text-anchor="middle" font-size="11" font-weight="700">① Tenant mgmt + VRFs</text>
  <text x="120" y="84" text-anchor="middle" font-size="10" fill="#9a3412">Added prereq</text>
  <rect x="240" y="44" width="200" height="56" rx="8" fill="#ffedd5" stroke="#ea580c"/>
  <text x="340" y="68" text-anchor="middle" font-size="11" font-weight="700">② Access policies (INB/VMM)</text>
  <text x="340" y="84" text-anchor="middle" font-size="10" fill="#9a3412">Added prereq</text>
  <rect x="460" y="44" width="200" height="56" rx="8" fill="#dbeafe" stroke="#2563eb"/>
  <text x="560" y="68" text-anchor="middle" font-size="11" font-weight="700">21 Mgmt BD</text>
  <text x="560" y="84" text-anchor="middle" font-size="10" fill="#1e40af">From note</text>
  <rect x="680" y="44" width="220" height="56" rx="8" fill="#dbeafe" stroke="#2563eb"/>
  <text x="790" y="68" text-anchor="middle" font-size="11" font-weight="700">5 Mgmt EPG + 6 Static IPs</text>
  <text x="790" y="84" text-anchor="middle" font-size="10" fill="#1e40af">From note</text>
  <line x1="220" y1="72" x2="240" y2="72" stroke="#64748b" marker-end="url(#arr)"/>
  <line x1="440" y1="72" x2="460" y2="72" stroke="#64748b" marker-end="url(#arr)"/>
  <line x1="660" y1="72" x2="680" y2="72" stroke="#64748b" marker-end="url(#arr)"/>
  <rect x="120" y="130" width="220" height="56" rx="8" fill="#dbeafe" stroke="#2563eb"/>
  <text x="230" y="154" text-anchor="middle" font-size="11" font-weight="700">23 Mgmt App Profile</text>
  <text x="230" y="170" text-anchor="middle" font-size="10" fill="#1e40af">From note</text>
  <rect x="360" y="130" width="220" height="56" rx="8" fill="#dbeafe" stroke="#2563eb"/>
  <text x="470" y="154" text-anchor="middle" font-size="11" font-weight="700">24 Mgmt Port Group → VM</text>
  <text x="470" y="170" text-anchor="middle" font-size="10" fill="#1e40af">From note</text>
  <rect x="600" y="130" width="220" height="56" rx="8" fill="#ffedd5" stroke="#ea580c"/>
  <text x="710" y="154" text-anchor="middle" font-size="11" font-weight="700">mgmtExtP + L3Out</text>
  <text x="710" y="170" text-anchor="middle" font-size="10" fill="#9a3412">Glue step</text>
  <rect x="360" y="216" width="220" height="56" rx="8" fill="#dbeafe" stroke="#2563eb"/>
  <text x="470" y="240" text-anchor="middle" font-size="11" font-weight="700">25 Mgmt Contract</text>
  <text x="470" y="256" text-anchor="middle" font-size="10" fill="#1e40af">From note</text>
  <rect x="600" y="216" width="220" height="56" rx="8" fill="#ecfdf5" stroke="#059669"/>
  <text x="710" y="240" text-anchor="middle" font-size="11" font-weight="700">Connectivity prefs + verify</text>
  <text x="710" y="256" text-anchor="middle" font-size="10" fill="#047857">Day-2</text>
  <line x1="790" y1="100" x2="230" y2="130" stroke="#64748b" marker-end="url(#arr)"/>
  <line x1="340" y1="186" x2="470" y2="216" stroke="#64748b" marker-end="url(#arr)"/>
  <line x1="710" y1="186" x2="580" y2="244" stroke="#64748b" marker-end="url(#arr)"/>
  <line x1="580" y1="244" x2="710" y2="244" stroke="#64748b" marker-end="url(#arr)"/>
  <rect x="40" y="300" width="380" height="100" rx="10" fill="#f8fafc" stroke="#94a3b8" stroke-dasharray="6 4"/>
  <text x="230" y="322" text-anchor="middle" font-weight="700" font-size="12">OOB path</text>
  <text x="60" y="344" font-size="11">mgmt0 on nodes → OOB EPG → mgmtExtP contract</text>
  <text x="60" y="362" font-size="11">External jump/NMS on OOB VLAN (or routed mgmt switch)</text>
  <text x="60" y="380" font-size="11">APIC preference: OOB for cluster access</text>
  <rect x="500" y="300" width="380" height="100" rx="10" fill="#f0f9ff" stroke="#38bdf8"/>
  <text x="690" y="322" text-anchor="middle" font-weight="700" font-size="12">In-Band path</text>
  <text x="520" y="344" font-size="11">Encap VLAN on fabric → INB node mgmt EPG</text>
  <text x="520" y="362" font-size="11">Mgmt VM EPG + vCenter port group (step 24)</text>
  <text x="520" y="380" font-size="11">Contracts: SSH/HTTPS/SNMP/NTP to ext mgmt</text>
</svg>
"""


def step_block(num: str, title: str, badge: str, badge_class: str, gui: str, mo: str, verify: str, body: str) -> str:
    return f"""
<article class="step-card" id="step-{num.replace('.', '-')}">
  <h3>Step {esc(num)} — {esc(title)} <span class="badge {badge_class}">{esc(badge)}</span></h3>
  <p class="meta"><strong>APIC GUI:</strong> {gui}</p>
  <table class="mini"><thead><tr><th>MO class / DN</th><th>Verification</th></tr></thead>
  <tbody><tr><td><code>{mo}</code></td><td>{verify}</td></tr></tbody></table>
  {body}
</article>
"""


ZACI_INDEX_ROWS = [
    ("1", "Fabric discovery & node registration", "Fabric", "/zfrontier/aci-from-scratch/class-04-fabric-discovery.html", ""),
    ("2", "Fabric policies & pod policy group", "Fabric", "/aci-gui/create-fabric-policies/", ""),
    ("3", "APIC cluster & connectivity bootstrap", "Fabric", "/zfrontier/aci-from-scratch/class-05-isis-apic-cluster.html", ""),
    ("4", "Underlay (IS-IS) & TEP pool", "Fabric", "/aci-lab-guide/aci-basics/", ""),
    ("5", "Management EPG (OOB + In-Band)", "Management", "/aci-gui/create-management-epg/", "note"),
    ("6", "Static node management addresses", "Management", "/aci-gui/static-node-management-addresses/", "note"),
    ("7", "VLAN pools (static INB + dynamic VMM)", "Access", "/aci-gui/create-vlan-pool/", ""),
    ("8", "Physical & VMM domains", "Access", "/aci-gui/create-vmm-domain/", ""),
    ("9", "Attachable entity profiles (AAEP)", "Access", "/aci-gui/create-access-policies/", ""),
    ("10", "Interface policy groups & leaf profiles", "Access", "/aci-gui/create-access-interface-policy-group/", ""),
    ("11", "VMM credential & controller", "VMM", "/aci-lab-guide/vmm/configure-vmm-domain/", ""),
    ("12", "Register vCenter & sync DVS", "VMM", "/aci-gui/vcenter-networking/", ""),
    ("13", "Create production tenant + VRF", "Tenant", "/aci-gui/create-tenant/", ""),
    ("14", "Bridge domains & subnets", "Tenant", "/aci-gui/create-bridge-domain/", ""),
    ("15", "Application profiles & EPGs", "Tenant", "/aci-gui/create-application-profile/", ""),
    ("16", "Filters & contracts", "Policy", "/aci-gui/create-contract/", ""),
    ("17", "L3Out & external EPG", "Tenant", "/aci-gui/create-l3out/", ""),
    ("18", "L3Out contracts", "Policy", "/aci-gui/l3out-contracts/", ""),
    ("19", "Static paths & domains", "Access", "/aci-lab-guide/access-policies/", ""),
    ("20", "Service graph / L4–L7 (optional)", "Policy", "/aci-lab-guide/tenants/", ""),
    ("21", "Management bridge domain", "Management", "/aci-gui/mgmt-bridge-domain/", "note"),
    ("22", "Mgmt EPG ↔ BD binding (VM jump host)", "Management", "/aci-gui/create-management-epg/", "added"),
    ("23", "Management application profile", "Management", "/aci-gui/management-application-profile/", "note"),
    ("24", "Mgmt port group to VM", "Management", "/aci-gui/mgmt-portgroup-to-vm/", "note"),
    ("25", "Management contract (OOB + standard)", "Management", "/aci-gui/create-management-contracts/", "note"),
    ("26", "Connectivity preferences & day-2 verify", "Management", "/zaci/management-plane/#step-10", "added"),
]


def build_zaci_index() -> str:
    rows_html = ""
    for num, title, track, href, kind in ZACI_INDEX_ROWS:
        cls = "highlight" if kind == "note" else ("missing" if kind == "added" else "")
        badge = ""
        if kind == "note":
            badge = '<span class="badge note">Aung\'s note</span>'
        elif kind == "added":
            badge = '<span class="badge added">Added</span>'
        link = (
            f'<a href="/zaci/management-plane/">Full Management Plane guide</a> · '
            if num == "5"
            else ""
        )
        link_href = href
        rows_html += (
            f'<tr class="{cls}"><td><strong>{num}</strong></td>'
            f"<td>{esc(title)} {badge}</td>"
            f'<td>{esc(track)}</td>'
            f'<td>{link}<a href="{link_href}">Open guide</a></td></tr>\n'
        )

    main = f"""<main class="zaci-series aci-series">
<div class="tr17" style="text-align:right;font-size:13px;margin:0 0 10px"><span class="uv" style="background:#198754;color:#fff;border-radius:4px;padding:2px 8px;font-size:13px;white-space:nowrap">Unique visitors (this page): <b class="uvc">…</b></span></div>
<nav class="crumb"><a href="/">Home</a> › <a href="/zfrontier/">zFrontier</a> › zACI</nav>
<span class="kicker">zACI · ACI build checklist</span>
<h1>zACI — numbered greenfield build order</h1>
<p class="lede">Master checklist for standing up a Cisco ACI pod: fabric, access policies, tenant, and <strong>management plane</strong> (OOB + In-Band + management VMs). Steps <strong>5, 6, 21, 23, 24, 25</strong> come from Aung&apos;s handwritten management-plane note; glue steps were added so the note items deploy in the right order.</p>
<div class="rel">
<a href="/zaci/management-plane/">Management Plane build guide (complete)</a>
<a href="/TestWorkFlow/">Pod-1 dependency workflow</a>
<a href="/zfrontier/aci-from-scratch/">ACI From Scratch classes</a>
<a href="/aci-gui/">ACI GUI walkthroughs</a>
</div>
<div class="callout">
<strong>Management plane (steps 5–6, 21–26):</strong> use the dedicated
<a href="/zaci/management-plane/">Management Plane guide</a> for OOB vs In-Band paths, <code>mgmtExtP</code>, contracts, master YAML variables, architecture SVG, and APIC/<code>moquery</code> checks.
</div>
<h2 id="checklist">Full checklist (steps 1–26)</h2>
<table class="checklist">
<thead><tr><th>#</th><th>Step</th><th>Track</th><th>Link</th></tr></thead>
<tbody>
{rows_html}
</tbody>
</table>
<nav class="pn" aria-label="zACI navigation"><span></span><a href="/zfrontier/">zFrontier</a><a rel="next" href="/zaci/management-plane/">Management Plane guide →</a></nav>
</main>
"""
    return render_page(
        rel_css="zaci.css",
        title="zACI — ACI greenfield build checklist — amoeoo-coles.github.io",
        desc="Numbered Cisco ACI build checklist: fabric, access, tenant, and management plane (OOB, In-Band, mgmt VMs).",
        main_html=main,
        footer_title="zACI checklist",
    )


def build_mgmt_plane() -> str:
    steps = ""
    steps += step_block(
        "1",
        "Tenant mgmt & VRFs (oob / inb)",
        "Missing prereq",
        "added",
        "Tenants › infra › mgmt (built-in) — review OOB and In-Band VRFs",
        "mgmtInst / fvTenant:uni/tn-mgmt · vrf:mgmt/oob · vrf:mgmt/inb",
        "<code>moquery -c fvTenant -d uni/tn-mgmt</code> shows <code>oob</code> and <code>inb</code> VRFs. OOB VRF carries out-of-band node reachability; In-Band VRF carries encap VLAN mgmt and mgmt VM traffic.",
        "<p>Separate <strong>OOB</strong> (dedicated mgmt0/L3 switch) from <strong>In-Band</strong> (BD + encap VLAN on fabric). Production pods often use OOB for APIC/SSH and INB for monitoring tools on a shared BD.</p>",
    )
    steps += step_block(
        "2",
        "Fabric access policies for In-Band & mgmt VMs",
        "Missing prereq",
        "added",
        "Fabric › Access Policies — VLAN pool, domains, AAEP, interface policy group, leaf interface & switch profiles",
        "fvnsVlanInstP, vmmDomP, infraAttEntityP, infraAccPortGrp, infraAccBndlGrp, infraRsVlanNs",
        "Encap block for <code>vlan-3987</code> (INB) exists; VMM domain uses dynamic VLAN pool for mgmt VM port groups.",
        """<p><strong>In-Band:</strong> static VLAN pool + physical domain (or INB encap on node mgmt EPG).</p>
<p><strong>Mgmt VMs:</strong> dynamic VLAN pool, VMM domain, AAEP to domain, leaf access ports / port-channel to hypervisors.</p>""",
    )
    steps += step_block(
        "3",
        "Management bridge domain (#21)",
        "From your note (#21)",
        "note",
        "Tenants › mgmt › Networking › Bridge Domains",
        "fvBD:uni/tn-mgmt/BD-{name} · fvSubnet · mgmtRsOoBProv (OOB BD if used)",
        "BD subnet matches <code>inb_subnet</code>; enable ARP flooding if L2 mgmt tools need broadcast ARP.",
        """<p>Create <code>BD-inb-mgmt</code> in VRF <code>inb</code> with gateway <code>10.98.0.1/24</code>. For mgmt VMs, associate the BD with the management application profile EPGs (step 23).</p>
<p>GUI reference: <a href="/aci-gui/mgmt-bridge-domain/">Mgmt Bridge Domain</a> · Demo guide: <a href="/aci-lab-guide/tenants/create-mgmt-bridge-domain/">Create Mgmt Bridge Domain</a>.</p>""",
    )
    steps += step_block(
        "4",
        "Management EPG (#5)",
        "From your note (#5)",
        "note",
        "Tenants › mgmt › Node Management EPGs",
        "mgmtMgmtEPg:uni/tn-mgmt/mgmtnode-[default|inband] · mgmtRsOoBProv / encap vlan-{id}",
        "OOB: default node mgmt EPG + OOB contract provider. INB: encap VLAN + BD association.",
        """<p><strong>Out-of-Band:</strong> use built-in <code>default</code> node management EPG for mgmt0.</p>
<p><strong>In-Band:</strong> create/configure In-Band node management EPG with encap VLAN <code>vlan-3987</code> and bridge domain from step 21.</p>
<p>See <a href="/aci-gui/create-management-epg/">Create Management EPG</a>.</p>""",
    )
    steps += step_block(
        "5",
        "Static node mgmt address (#6)",
        "From your note (#6)",
        "note",
        "Tenants › mgmt › Node Management Addresses › Static Node Management Addresses",
        "mgmtRsOoBStNode / mgmtRsInBStNode under uni/tn-mgmt",
        "Each APIC/spine/leaf has OOB and/or INB IP; <code>show interface mgmt0</code> on leaf matches OOB assignment.",
        """<p>Assign static OOB and In-Band IPs from the master variables block for APICs, spines, and leaves.</p>
<p>Walkthrough: <a href="/aci-gui/static-node-management-addresses/">Static Node Management Addresses</a>.</p>""",
    )
    steps += step_block(
        "6",
        "Management application profile (#23)",
        "From your note (#23)",
        "note",
        "Tenants › mgmt › Application Profiles",
        "fvAp:uni/tn-mgmt/ap-{AP-Mgmt} · fvAEPg for Jump/Monitor/vCenter",
        "EPGs exist under <code>AP-Mgmt</code> with correct BD and domain associations.",
        """<p>Example: <code>AP-Mgmt</code> with EPGs for jump host, bastion, monitoring, and vCenter integration.</p>
<p><a href="/aci-gui/management-application-profile/">Management Application Profile</a> · <a href="/aci-lab-guide/tenants/create-mgmt-application-profile/">Demo guide step</a>.</p>""",
    )
    steps += step_block(
        "7",
        "Mgmt port group to VM (#24)",
        "From your note (#24)",
        "note",
        "Tenants › mgmt › Application Profiles › EPG — Domains (VMM) + vCenter port group sync",
        "fvRsDomAtt · vmmDomain · vmmEpP (port group pushed to vCenter)",
        "Port group appears in vCenter on the ACI DVS; VM NIC attached to that port group gets EPG membership.",
        """<p>Associate the VMM domain to the mgmt EPG. ACI creates/updates the DVS port group; attach management VMs (jump, monitoring).</p>
<p><a href="/aci-gui/mgmt-portgroup-to-vm/">Mgmt PortGroup to VM</a> · <a href="/aci-lab-guide/tenants/add-mgmt-portgroup/">Demo guide</a>.</p>""",
    )
    steps += step_block(
        "8",
        "External management instance profile (mgmtExtP) & L3Out",
        "Missing glue",
        "glue",
        "Tenants › mgmt › External Management Instance Profiles + optional L3Out for routed INB",
        "mgmtExtP:uni/tn-mgmt/extmgmt-{name} · l3extOut (if INB routed externally)",
        "<code>mgmtExtP</code> lists allowed external mgmt subnets; OOB contract consumer scope includes jump/NMS CIDRs.",
        """<p>Define <code>mgmtExtP</code> with <code>ext_mgmt_cidr</code> (and any NMS/jump subnets). Without this, OOB contracts have no external consumer endpoint.</p>
<p>For In-Band routed to external mgmt, attach L3Out in VRF <code>inb</code> and import/export contracts as needed.</p>""",
    )
    steps += step_block(
        "9",
        "Mgmt contract (#25)",
        "From your note (#25)",
        "note",
        "Tenants › mgmt › Contracts + OOB contract on node mgmt EPG",
        "vzBrCP · mgmtRsOoBCons / mgmtRsOoBProv · vzFilter (ssh, https, icmp, snmp, ntp, dns, syslog)",
        "Contract provided by OOB node mgmt EPG, consumed by <code>mgmtExtP</code>; standard contract between mgmt VM EPG and external mgmt.",
        """<p><strong>OOB:</strong> node mgmt EPG provides OOB contract; <code>mgmtExtP</code> consumes it for external SSH/HTTPS/SNMP/NTP.</p>
<p><strong>In-Band:</strong> standard contract between mgmt VM EPG, INB node mgmt EPG, and external management EPG.</p>
<p><a href="/aci-gui/create-management-contracts/">Create Management Contracts</a>.</p>""",
    )
    steps += step_block(
        "10",
        "Connectivity preferences & day-2 verification",
        "Missing post-step",
        "verify",
        "System › System Settings › APIC Connectivity Preferences",
        "apicConnPref · mgmtRsOoBStNode / mgmtRsInBStNode in resolved state",
        "<code>ping</code> APIC from jump host on both paths; <code>moquery -c mgmtRsOoBStNode</code> / <code>mgmtRsInBStNode</code>.",
        """<div class="bau"><h2>BAU checks</h2>
<ul>
<li>APIC GUI: prefer OOB vs In-Band for cluster GUI/API access.</li>
<li>Leaf: <code>show interface mgmt0</code> · <code>show ip interface brief</code> (INB SVI if used).</li>
<li>APIC: <code>acidiag fnvread</code> node addresses match static assignments.</li>
<li>Contract: simulate TCP/22 or HTTPS from jump EPG to fabric node mgmt.</li>
</ul></div>""",
    )

    vars_escaped = esc(MASTER_VARS)
    main = f"""<main class="zaci-series aci-series">
<div class="tr17" style="text-align:right;font-size:13px;margin:0 0 10px"><span class="uv" style="background:#198754;color:#fff;border-radius:4px;padding:2px 8px;font-size:13px;white-space:nowrap">Unique visitors (this page): <b class="uvc">…</b></span></div>
<nav class="crumb"><a href="/">Home</a> › <a href="/zfrontier/">zFrontier</a> › <a href="/zaci/">zACI</a> › Management Plane</nav>
<span class="kicker">zACI · Management Plane</span>
<h1>ACI Management Plane build guide</h1>
<p class="lede">Complete OOB + In-Band + management VM connectivity, expanding Aung&apos;s handwritten steps (<strong>5, 6, 21, 23, 24, 25</strong>) with prerequisites, <code>mgmtExtP</code> glue, and day-2 verification. Badges mark <span class="badge note">From note</span> vs <span class="badge added">Added</span> vs <span class="badge glue">Glue</span>.</p>
<div class="rel">
<a href="/zaci/">← zACI checklist</a>
<a href="/aci-gui/create-management-epg/">ACI GUI: Mgmt EPG</a>
<a href="/TestWorkFlow/">TestWorkFlow Pod-1</a>
</div>
<div class="ref-split">
<div>
<h2 id="variables">Master variables</h2>
<div class="vars-block" id="master-vars"><button type="button" class="copy" id="copy-vars" title="Copy YAML">Copy</button><pre>{vars_escaped}</pre></div>
<p class="source">Edit names/subnets for your pod; keep OOB and INB VRF separation consistent with static node addresses.</p>
</div>
<aside class="ref-note">
<details open>
<summary>Aung&apos;s original handwritten note (photo)</summary>
<div class="ref-body">
<figure><img src="assets/13-mgmt-plane-notes.jpg" width="800" height="600" alt="Handwritten list: 5 Management EPG, 6 Static Node Mgmt Address, 21 Management Bridge Domain, 23 Management Application Profile, 24 Mgmt Port Group to VM, 25 Mgmt Contract" loading="lazy"/></figure>
<ol class="tight">
<li>5. Management EPG</li>
<li>6. Static Node Mgmt Address</li>
<li>21. Management Bridge Domain</li>
<li>23. Management Application Profile</li>
<li>24. Mgmt Port Group to VM</li>
<li>25. Mgmt Contract</li>
</ol>
</div>
</details>
</aside>
</div>
<h2 id="architecture">Architecture &amp; build-order flow</h2>
<div class="diag-flow">{SVG_FLOW}</div>
<h2 id="steps">Step-by-step build</h2>
{steps}
<nav class="pn" aria-label="Management plane navigation"><a rel="prev" href="/zaci/">← zACI checklist</a><a href="/zaci/">Hub</a><span></span></nav>
</main>
<script id="zaci-copy">(function(){{
  var b=document.getElementById('copy-vars');
  var pre=document.querySelector('#master-vars pre');
  if(!b||!pre)return;
  b.onclick=function(){{
    var t=pre.textContent;
    if(navigator.clipboard)navigator.clipboard.writeText(t);
    else{{var ta=document.createElement('textarea');ta.value=t;document.body.appendChild(ta);ta.select();document.execCommand('copy');ta.remove();}}
    b.textContent='Copied';
    setTimeout(function(){{b.textContent='Copy';}},1500);
  }};
}})();</script>
"""
    return render_page(
        rel_css="../zaci.css",
        title="ACI Management Plane build guide (OOB + In-Band) — zACI",
        desc="Step-by-step Cisco ACI management plane: OOB, In-Band, mgmt VMs, contracts, mgmtExtP, with GUI paths and moquery checks.",
        main_html=main,
        footer_title="Management Plane guide",
    )


def main():
    (ROOT / "index.html").write_text(build_zaci_index())
    mp = ROOT / "management-plane"
    mp.mkdir(parents=True, exist_ok=True)
    (mp / "index.html").write_text(build_mgmt_plane())
    print("Wrote", ROOT / "index.html")
    print("Wrote", mp / "index.html")


if __name__ == "__main__":
    main()