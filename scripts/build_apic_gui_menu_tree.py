#!/usr/bin/env python3
"""Generate zfrontier/apic-gui-menu-tree/index.html from site template."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "zfrontier/agenticai/index.html"
OUT_DIR = ROOT / "zfrontier/apic-gui-menu-tree"
OUT = OUT_DIR / "index.html"

MAIN_CSS = """
.menu-tree{margin:0 0 1.2rem}
.menu-tree > li{margin:0 0 1rem;font-weight:650}
.menu-tree ul{margin:.35rem 0 .5rem;padding-left:1.35rem;font-weight:400}
.menu-tree ul ul{margin-top:.2rem}
.menu-tree li{margin:.2rem 0;line-height:1.45}
.menu-tree .subsect{font-size:.98rem;margin:1rem 0 .35rem;font-weight:600}
"""

MAIN = """
<div class="tr17" style="text-align:right;font-size:13px;margin:0 0 10px"><span class="uv" style="background:#198754;color:#fff;border-radius:4px;padding:2px 8px;font-size:13px;white-space:nowrap">Unique visitors (this page): <b class="uvc">…</b></span></div>
<nav class="crumb"><a href="/">Home</a> › <a href="/zfrontier/">zFrontier</a> › APIC GUI Menu Tree</nav>
<div class="stamp">Last updated 1 Dec 2026 12:05 AEDT (Melbourne time) · reference map · no daily refresh</div>

<span class="kicker" style="background:#15803d">zFrontier · ACI</span>
<h1>APIC GUI Menu Tree</h1>
<p class="ver"><a href="/zfrontier/apic-gui-menu-tree/history/">v1 · 1 Dec 2026, 12:05 AM AEDT</a></p>

<p class="lede">A readable outline of the top-level Cisco APIC GUI navigation: System, Tenants, Fabric, Virtual Networking, L4–L7 Services, Admin and Operations. Use it as a map when you are looking for a screen in the GUI or comparing it to the REST/YAML object tree.</p>

<ol class="page-menu" aria-label="On this page">
<li><a href="#system">1. System</a></li>
<li><a href="#tenants">2. Tenants</a></li>
<li><a href="#fabric">3. Fabric</a></li>
<li><a href="#virtual-networking">4. Virtual Networking</a></li>
<li><a href="#l4l7-top">5. L4–L7 Services</a></li>
<li><a href="#admin">6. Admin</a></li>
<li><a href="#operations">7. Operations</a></li>
<li><a href="#related">Related pages</a></li>
<li><a href="#comments">Comments</a></li>
<li><a href="#versions">Versions</a></li>
</ol>

<h2 id="system">1. System</h2>
<ul class="tight">
<li>Dashboard</li>
<li>Health scores</li>
<li>Controller cluster status (view only)</li>
</ul>

<h2 id="tenants">2. Tenants</h2>
<p>Submenu lists all tenants plus <strong>Add Tenant</strong>. Built-in tenants: <code>common</code>, <code>infra</code>, <code>mgmt</code>.</p>
<p>Each tenant’s navigation pane contains the following sections.</p>

<h3 class="subsect" id="tenant-app-profiles">2.1 Application Profiles</h3>
<ul class="tight">
<li>Create Application Profile</li>
<li>Under each AP:
<ul>
<li>Application EPGs — Create EPG with BD association, VMM domain, static port bindings, contracts</li>
<li>uSeg EPGs</li>
<li>External EPGs</li>
</ul>
</li>
</ul>

<h3 class="subsect" id="tenant-networking">2.2 Networking</h3>
<ul class="tight">
<li>VRFs / private networks</li>
<li>Bridge Domains — subnet, L3Out association, DHCP relay, unicast routing, ARP flooding, IGMP snooping</li>
<li>External Routed Networks / L3Out</li>
<li>External Bridged Networks / L2Out</li>
<li>BGP Timers</li>
<li>OSPF</li>
<li>EIGRP</li>
<li>Route Maps</li>
<li>IGMP Snoop Policy</li>
<li>MLD Snoop Policy</li>
</ul>

<h3 class="subsect" id="tenant-l4l7-params">2.3 L4–L7 Service Parameters</h3>

<h3 class="subsect" id="tenant-security">2.4 Security Policies</h3>
<ul class="tight">
<li>Contracts</li>
<li>Filters</li>
<li>Taboo Contracts</li>
<li>vzAny</li>
</ul>

<h3 class="subsect" id="tenant-troubleshooting">2.5 Troubleshooting Policies</h3>
<ul class="tight">
<li>SPAN</li>
<li>TraceRoute</li>
<li>Atomic Counter</li>
</ul>

<h3 class="subsect" id="tenant-monitoring">2.6 Monitoring Policies</h3>
<ul class="tight">
<li>Call Home</li>
<li>SNMP</li>
<li>Syslog</li>
</ul>

<h3 class="subsect" id="tenant-l4l7-services">2.7 L4–L7 Services</h3>
<ul class="tight">
<li>Service Graphs</li>
<li>Device packages</li>
<li>PBR</li>
</ul>

<h2 id="fabric">3. Fabric</h2>
<ul class="tight">
<li><strong>Inventory</strong> — controllers, switches, pods, topology</li>
<li><strong>Fabric Policies</strong>
<ul>
<li>Pod Policies: NTP, SNMP, MP-BGP, ISIS, COOP, DHCP relay</li>
<li>Monitoring</li>
<li>Troubleshoot: SPAN, diagnostics</li>
</ul>
</li>
<li><strong>Access Policies</strong>
<ul>
<li>Quick Start wizards</li>
<li>Switch Policies — Switch Profiles, Leaf Profiles, VPC</li>
<li>Interface Policies — Interface Profiles, Link Level, CDP, LLDP, LACP, Port Channel, STP, MCP, QoS, Storm Control</li>
<li>Policies &gt; Global — AAEP, DHCP Relay, QoS</li>
<li>Physical and External Domains — Physical, L2Out, L3Out, Fibre Channel, VMM</li>
<li>Pools — VLAN, Multicast</li>
<li>Monitoring and Troubleshooting</li>
</ul>
</li>
</ul>

<h2 id="virtual-networking">4. Virtual Networking</h2>
<ul class="tight">
<li>VMM Domains for VMware vCenter / vSphere, Microsoft SCVMM, OpenStack</li>
</ul>

<h2 id="l4l7-top">5. L4–L7 Services</h2>
<ul class="tight">
<li>Device Packages</li>
<li>Devices</li>
<li>Service Graphs</li>
<li>Function Profiles</li>
</ul>

<h2 id="admin">6. Admin</h2>
<ul class="tight">
<li>Authentication — RADIUS, TACACS, LDAP, local users, roles, security domains</li>
<li>Backup and Restore</li>
<li>Firmware Management</li>
<li>Scheduling</li>
<li>System Settings</li>
<li>Smart Licensing</li>
<li>Active Sessions</li>
<li>Integrations</li>
<li>Tech Support</li>
</ul>

<h2 id="operations">7. Operations</h2>
<ul class="tight">
<li>Visibility &amp; Troubleshooting</li>
<li>Capacity Dashboard</li>
<li>Health Scores</li>
<li>Atomic Counters</li>
<li>SPAN</li>
</ul>

<h2 id="related">Related pages</h2>
<div class="related">
<a href="/zfrontier/">🌠 zFrontier</a>
<a href="/ACI-GUI-Forms/">📝 ACI GUI Forms</a>
<a href="/zfrontier/AOAPIC-3Builtin/">🔎 AOAPIC — 3 built-in tenants</a>
<a href="/zfrontier/aci-tenant-design-patterns/">🏛️ ACI tenant design patterns</a>
<a href="/zfrontier/apic-object-model/">📦 APIC object model index</a>
</div>

<section id="comments" aria-labelledby="comments-h">
<h2 id="comments-h">Comments</h2>
<p>Sign in with GitHub to comment. Comments are stored as GitHub Discussions in this site’s repository, one thread per page (mapped by pathname). Do not post credentials, addresses or other personal details.</p>
<div id="comments-mount"></div>
<script>
(function(){
  var b=String.fromCharCode(99,111,108,101,115);
  var repo='amoeoo-'+b+'/amoeoo-'+b+'.github.io';
  var s=document.createElement('script');
  s.src='https://giscus.app/client.js';
  s.setAttribute('data-repo',repo);
  s.setAttribute('data-repo-id','R_kgDOVM0-Fw');
  s.setAttribute('data-category','Announcements');
  s.setAttribute('data-category-id','DIC_kwDOVM0-F84DLoq4');
  s.setAttribute('data-mapping','pathname');
  s.setAttribute('data-strict','1');
  s.setAttribute('data-reactions-enabled','1');
  s.setAttribute('data-input-position','top');
  s.setAttribute('data-theme','preferred_color_scheme');
  s.setAttribute('data-lang','en');
  s.setAttribute('data-loading','lazy');
  s.crossOrigin='anonymous';
  s.async=true;
  var m=document.getElementById('comments-mount');
  if(m) m.appendChild(s);
})();
</script>
</section>
<section id="versions">
<h2>Versions</h2>
<p>This is <strong>v1 · 1 Dec 2026, 12:05 AM AEDT</strong>. Snapshots are under <a href="/zfrontier/apic-gui-menu-tree/history/">history/</a>.</p>
<ul>
<li><b>v1 (current)</b> · 1 Dec 2026, 12:05 AM AEDT (Melbourne time) · initial APIC GUI Menu Tree reference page. · <a href="/zfrontier/apic-gui-menu-tree/">this page</a></li>
</ul>
</section>
"""


def build():
    tpl = TEMPLATE.read_text(encoding="utf-8")
    tpl = re.sub(
        r"<title>[^<]*</title>",
        "<title>APIC GUI Menu Tree — zFrontier — amoeoo-coles</title>",
        tpl,
        count=1,
    )
    if MAIN_CSS.strip() not in tpl:
        tpl = tpl.replace("</style>", MAIN_CSS + "\n</style>", 1)
    tpl = re.sub(r"(<main>)\s*.*?\s*(</main>)", r"\1\n" + MAIN + r"\n\2", tpl, flags=re.S)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT.write_text(tpl, encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    build()