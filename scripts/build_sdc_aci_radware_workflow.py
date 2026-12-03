#!/usr/bin/env python3
"""Generate zfrontier/cisco-sdc-aci-radware-workflow/ from master vars + step defs."""
from __future__ import annotations

import json
import os
import textwrap

ROOT = os.path.join(
    os.path.dirname(__file__), "..", "zfrontier", "cisco-sdc-aci-radware-workflow"
)

MASTER = {
    "meta": {
        "guide_id": "sdc-aci-radware",
        "guide_title": "Secure Data Center – Cisco ACI, Secure Firewall, and Secure ADC (Radware)",
        "guide_date": "2022-01",
        "guide_url": "https://www.cisco.com/c/en/us/solutions/collateral/data-center-virtualization/application-centric-infrastructure/sdc-aci-radware.html",
        "workflow_version": "1",
        "pin": "Secure Data Center",
    },
    "safe": {
        "pin_name": "Secure Data Center",
        "business_flow_focus": "north-south",
        "security_domains": ["Edge", "WAN", "Core", "Software Defined", "Services"],
        "pillars": ["visibility", "segmentation", "threat_protection"],
        "attack_surface_categories": ["rogue", "infection", "network_breach"],
        "use_case_payment_pci": "Clerk WAN → payment application (PCI)",
        "use_case_remote_workorder": "Field engineer VPN → workflow application",
    },
    "fabric": {
        "apic_version": "apic-5.1(3e)",
        "spine_model": "N9K-C9504",
        "spine_sw": "n9000-15.1(3e)",
        "leaf_model": "N9K-C93180YC-FX",
        "leaf_sw": "n9000-15.1(3e)",
        "physical_domain": "phys",
        "mgmt_overlay_note": "secure overlay management network (out of band)",
    },
    "tenant": {
        "name": "TenantB",
        "description": "Secure DC workload tenant (design guide reference)",
    },
    "vrf": {
        "name": "VRF-B",
        "tenant": "{{ tenant.name }}",
        "policy_control_enforcement": "enforced",
    },
    "bridge_domains": {
        "alt_ext": {
            "name": "Alt-Ext",
            "vrf": "{{ vrf.name }}",
            "l3_gateway": "10.16.94.1/24",
            "subnet": "10.16.94.0/24",
        },
        "alt_int": {
            "name": "Alt-Int",
            "vrf": "{{ vrf.name }}",
            "l3_gateway": "10.16.92.1/24",
            "subnet": "10.16.92.0/24",
        },
        "ftd_data": {
            "name": "FTD-Data",
            "vrf": "{{ vrf.name }}",
            "l3_gateway": "10.18.90.1/24",
            "subnet": "10.18.90.0/24",
        },
        "web_srv": {
            "name": "Web-Srv",
            "vrf": "{{ vrf.name }}",
            "l3_gateway": "10.18.201.1/24",
            "subnet": "10.18.201.0/24",
        },
    },
    "application_profile": {
        "name": "Web-Services",
        "tenant": "{{ tenant.name }}",
    },
    "epgs": {
        "alt_ext": {
            "name": "Alt-Ext",
            "bd": "{{ bridge_domains.alt_ext.name }}",
            "ap": "{{ application_profile.name }}",
        },
        "alt_int": {
            "name": "Alt-Int",
            "bd": "{{ bridge_domains.alt_int.name }}",
        },
        "web_srv": {
            "name": "Web-Srv",
            "bd": "{{ bridge_domains.web_srv.name }}",
        },
        "external": {
            "name": "ExternalNet",
            "l3out": "{{ l3out.main.name }}",
            "type": "L3Out-External",
        },
        "dmz_note": "DMZ segmentation via contracts + service graph, not separate EPG in guide",
        "mgmt_note": "Mgmt on fabric overlay — out of scope for service graph steps",
    },
    "l3out": {
        "main": {
            "name": "L3Out-Main",
            "vrf": "{{ vrf.name }}",
            "ospf_area_id": "0",
            "ospf_area_type": "regular",
            "svi_vlan": 1199,
            "ext_epg": "ExternalNet",
            "route_control_import": True,
            "import_route": "0.0.0.0/0",
            "export_vip": "{{ radware.alt_ext.vip }}/32",
        },
        "alteon": {
            "name": "L3Out-Alteon",
            "vrf": "{{ vrf.name }}",
            "ospf_area_id": "1",
            "ospf_area_type": "stub",
            "interface_alt_ext": {"vlan": 1194, "subnet": "10.16.94.0/24"},
            "interface_alt_int": {"vlan": 1192, "subnet": "10.16.92.0/24"},
            "import_alt_ext_vip": "10.22.91.11/32",
            "import_alt_int_vip": "10.22.92.11/32",
            "delete_default": "0.0.0.0/0",
        },
    },
    "pbr": {
        "alt_ext": {
            "name": "Alt-Ext",
            "mac": "2C:B6:93:6E:54:00",
            "ip": "10.16.93.11",
        },
        "alt_int": {
            "name": "Alt-Int",
            "mac": "2C:B6:93:6E:56:00",
            "ip": "10.16.91.11",
        },
        "ftd_cluster": {
            "name": "FTD-Cluster",
            "mac": "00:10:18:00:90:11",
            "ip": "10.18.90.11",
        },
        "symmetric_return": True,
        "route_redirect_all_nodes": True,
    },
    "device_packages": {
        "firewall": {
            "managed": False,
            "name": "Firewall",
            "service_type": "Firewall",
            "device_type": "Physical",
            "function_type": "GoTo",
            "cluster": "FTD-Cluster",
            "interface": "One-Arm",
            "encap_vlan": 1199,
            "mode": "routed",
        },
        "outside_lb": {
            "managed": False,
            "name": "Outside-LB",
            "service_type": "ADC",
            "device_cluster": "Alt-Ext",
            "lb_mode": "two-arm",
            "outside_encap": 1194,
            "inside_encap": 1193,
        },
        "inside_lb": {
            "managed": False,
            "name": "Inside-LB",
            "service_type": "ADC",
            "device_cluster": "Alt-Int",
            "lb_mode": "two-arm",
            "outside_encap": 1192,
            "inside_encap": 1191,
        },
    },
    "service_graph": {
        "template_name": "Services",
        "graph_type": "New Graph",
        "node_order": ["Alt-Ext", "FTD", "Alt-Int"],
        "filter_after_first_node_lab_only": "Allow All",
        "contract_name": "Ext-to-WebSrv",
        "consumer": "{{ l3out.main.ext_epg }}",
        "provider_bd": "{{ bridge_domains.web_srv.name }}",
        "health_check_direct_connect_c4": True,
        "pbr_enabled": True,
    },
    "ftd": {
        "platform": "Firepower 9300",
        "software": "7.0.0.1-15",
        "ha_mode": "cluster",
        "topology": "one-arm",
        "inside_zone": "FTD-Inside",
        "outside_zone": "FTD-Outside",
        "data_interface_vlan": 1199,
        "data_ip": "{{ pbr.ftd_cluster.ip }}",
        "cluster_name": "SDC-FTD-C1",
    },
    "fmc": {
        "version": "7.0.0.1-15",
        "access_policy": "SDC FTD Cluster",
        "intrusion_policy": "SDC_Intrusion_Policy",
        "file_policy": "SDC File Policy",
        "identity_policy": "SDC Identity Policy",
        "realm": "SDC_Realm",
        "network_object_alt_int_vip": "ALT-Int-VIP",
        "network_object_vip_ip": "10.22.91.11",
        "rule_retail_clerk": "Retail Clerk",
        "rule_field_engineer": "Field Engineer",
        "default_action": "Block all traffic",
    },
    "radware": {
        "platform": "Alteon D-7612",
        "software": "32.6.3.0",
        "defensepro_note": "DefensePro DDoS — companion SKU, not chained in this CVD",
        "alt_ext": {
            "hostname": "ALT-Ext",
            "inside_ip": "10.16.93.11",
            "inside_vlan": 1193,
            "outside_ip": "10.16.94.11",
            "outside_vlan": 1194,
            "gateway": "10.16.94.1",
            "vip": "10.22.92.11",
            "ospf_area_stub": "0.0.0.1",
            "server_group": "Inside-Alteon-Grp",
            "cert_id": "ALT-Ext-Cert",
            "waf_app_id": "Payment_ID",
            "waf_mode": "inline",
        },
        "alt_int": {
            "hostname": "ALT-Int",
            "inside_ip": "10.16.91.11",
            "inside_vlan": 1191,
            "outside_ip": "10.16.92.11",
            "outside_vlan": 1192,
            "gateway": "10.16.92.1",
            "vip": "10.22.91.11",
            "server_group": "WebSrv",
            "health_check": "HTTP",
            "appwall_cpu_cores": 2,
        },
        "ssl_offload": True,
        "ssl_reencrypt_internal": True,
        "lacp_admin_key_inside": 7,
        "lacp_admin_key_outside": 9,
    },
    "contracts_filters": {
        "contract": "Ext-to-WebSrv",
        "subject": "default",
        "scope": "tenant",
        "filter_mode": "permit-all-lab",
    },
    "logging_telemetry": {
        "apic_syslog": "{{ logging.apic_syslog_target }}",
        "apic_syslog_target": "syslog-secure-dc",
        "fmc_syslog": "enabled",
        "ftd_eventing": "FMC centralized",
        "radware_monitoring": "HTTP health + OSPF route table",
        "sla_tracking": "PBR redirect policy health via ACI device package",
    },
    "validation": {
        "test_identity": "Test Case 1 – Identity Access Control",
        "test_file_policy": "Test Case 2 - File Policy",
        "test_ips": "Test Case 3 - Intrusion Prevention",
        "test_waf": "Test Case 4 – Web Application Firewall",
    },
}

PHASES = [
    {
        "id": 0,
        "slug": "phase-0",
        "title": "SAFE Scope, Attack Surface & Master Vars",
        "color": "#475569",
        "intent": "Anchor business flows (north-south), attack surface, and freeze {{ meta.guide_id }} master variables before any fabric change.",
    },
    {
        "id": 1,
        "slug": "phase-1",
        "title": "ACI Fabric, Tenant, VRFs, BDs & EPG Baseline",
        "color": "#15803d",
        "intent": "Stand up {{ tenant.name }}, {{ vrf.name }}, bridge domains, application profile, and baseline EPGs per design guide Steps 1–3.",
    },
    {
        "id": 2,
        "slug": "phase-2",
        "title": "Cisco Secure Firewall (FTD/FMC) Integration",
        "color": "#dc2626",
        "intent": "Insert {{ ftd.platform }} HA cluster as one-arm PBR node; prepare FMC policies referencing {{ fmc.access_policy }}.",
    },
    {
        "id": 3,
        "slug": "phase-3",
        "title": "Radware Alteon ADC / AppWall WAF Integration",
        "color": "#7c3aed",
        "intent": "Configure {{ radware.alt_ext.hostname }} and {{ radware.alt_int.hostname }} two-arm ADC, VIPs, SSLi, and AppWall+ WAF.",
    },
    {
        "id": 4,
        "slug": "phase-4",
        "title": "Chained L4-L7 Service Graph & Symmetric PBR",
        "color": "#0e7490",
        "intent": "Build {{ service_graph.template_name }} unmanaged device packages with PBR: Alt-Ext → FTD → Alt-Int.",
    },
    {
        "id": 5,
        "slug": "phase-5",
        "title": "Business Use Cases & End-to-End Flows",
        "color": "#2563eb",
        "intent": "Validate PCI payment and remote work-order flows through chained inspection path.",
    },
    {
        "id": 6,
        "slug": "phase-6",
        "title": "HA, Failover & Day-2 Verification",
        "color": "#b45309",
        "intent": "Cluster failover, OSPF VIP stability, FMC deploy, and design-guide validation test cases.",
    },
]

# (step_id, phase, title, gui_path, vars[], intent, pre, post)
RAW_STEPS: list[tuple] = [
    ("p0-scope", 0, "Confirm SAFE PIN and business flows", "SAFE / CVD scope", ["safe.pin_name", "safe.business_flow_focus", "safe.use_case_payment_pci"], "Map north-south PCI and VPN flows to security capabilities.", "Stakeholders agree on in-scope platforms (ACI, FTD, Radware ADC).", "Business flow diagram signed off."),
    ("p0-attack", 0, "Document attack surface", "SAFE attack surface matrix", ["safe.attack_surface_categories", "safe.pillars"], "Tie rogue/infection/breach threats to firewall, IPS, WAF, TLS offload.", "Threat workshop complete.", "Attack surface table stored with master vars."),
    ("p0-mvars", 0, "Freeze master variables", "zFrontier master-vars.yaml", ["meta.guide_id", "tenant.name", "vrf.name"], "Single source of truth for all workflow steps.", "Lab IP plan reviewed.", "master-vars.yaml/json committed; no ad-hoc literals in runbooks."),
    ("p1-tenant", 1, "Create tenant and VRF", "Tenants > {{ tenant.name }}", ["tenant.name", "vrf.name"], "Logical routing context for all BDs.", "Fabric without faults; DNS/NTP baseline.", "fvTenant + fvCtx present."),
    ("p1-bd", 1, "Create bridge domains", "Tenants > {{ tenant.name }} > L3 Domains", ["bridge_domains.alt_ext.name", "bridge_domains.ftd_data.name", "bridge_domains.web_srv.name"], "L3 gateways on each BD; no L3Out association on internal BDs.", "VRF {{ vrf.name }} exists.", "Alt-Ext, Alt-Int, FTD-Data, Web-Srv BDs with subnets."),
    ("p1-epg", 1, "Application profile & EPGs", "Tenants > {{ tenant.name }} > Application Profiles", ["application_profile.name", "epgs.web_srv.name"], "EPGs map to BDs; FTD uses PBR only (no EPG).", "BDs configured.", "Web-Services AP with Alt-Ext, Alt-Int, Web-Srv EPGs."),
    ("p2-l3out", 2, "L3Out Main and Alteon OSPF", "Tenants > {{ tenant.name }} > L3Outs", ["l3out.main.name", "l3out.alteon.name", "l3out.main.svi_vlan"], "ABR between OSPF area 0 (core) and stub area 1 (ADC).", "Physical SVI VLANs on leaves.", "OSPF neighbors up; route control import/export set."),
    ("p2-routes", 2, "VIP import/export on L3Outs", "L3Out route profiles", ["l3out.main.export_vip", "l3out.alteon.import_alt_ext_vip"], "Advertise VIPs; filter default on Alteon L3Out.", "L3Outs deployed.", "VIP routes in APIC routing table."),
    ("p2-pbr-dev", 2, "PBR redirect destinations", "Policies > L4-L7 > Redirect Health Groups", ["pbr.alt_ext.ip", "pbr.ftd_cluster.ip", "pbr.alt_int.ip"], "MAC+IP targets for symmetric PBR.", "Device L2 connected.", "Alt-Ext, Alt-Int, FTD-Cluster PBR objects created."),
    ("p2-ftd-dp", 2, "Unmanaged FTD device package", "Policies > L4-L7 > Device Cluster", ["device_packages.firewall.name", "device_packages.firewall.encap_vlan"], "Physical one-arm firewall; unmanaged (no device package manager).", "Leaf ports to FTD cabled.", "Firewall device package + cluster interface vlan-{{ ftd.data_interface_vlan }}."),
    ("p2-fmc", 2, "FMC policies (IPS, file, identity, AC)", "FMC > Policies", ["fmc.access_policy", "fmc.intrusion_policy", "fmc.file_policy"], "Default deny; allow rules for clerk and field engineer personas.", "FTD registered to FMC.", "Policies saved; deploy pending until Phase 6."),
    ("p3-alt-ext-l2", 3, "ALT-Ext LACP and VLANs", "Radware > Layer 2", ["radware.alt_ext.outside_vlan", "radware.lacp_admin_key_outside"], "Two-arm ADC facing fabric.", "Ports to ACI leaf up.", "VLANs 1193/1194 on member ports."),
    ("p3-alt-ext-l3", 3, "ALT-Ext VIP, SSL, OSPF", "Radware > Layer 3 / AD", ["radware.alt_ext.vip", "radware.alt_ext.outside_ip"], "Publish VIP {{ radware.alt_ext.vip }}; SSL offload cert.", "BD Alt-Ext gateway reachable.", "OSPF host route for VIP."),
    ("p3-alt-ext-waf", 3, "AppWall+ on ALT-Ext", "Radware > Security > AppWall", ["radware.alt_ext.waf_app_id", "radware.alt_ext.waf_mode"], "Inline WAF on external VIP.", "AppWall licensed; cores allocated.", "Payment_ID bound to virtual service."),
    ("p3-alt-int", 3, "ALT-Int re-encrypt & server pool", "Radware > Server Groups", ["radware.alt_int.vip", "radware.alt_int.server_group"], "HTTPS to Web-Srv EPG; health check HTTP.", "ALT-Int L2/L3 complete.", "WebSrv group monitoring real servers."),
    ("p4-adc-dp", 4, "Outside/Inside ADC device packages", "Policies > L4-L7", ["device_packages.outside_lb.name", "device_packages.inside_lb.name"], "Unmanaged two-arm ADC packages.", "PBR and physical cabling done.", "Outside-LB and Inside-LB packages."),
    ("p4-sgt", 4, "Service graph template Services", "Policies > L4-L7 > Service Graph", ["service_graph.template_name", "service_graph.node_order"], "Alt-Ext → FTD → Alt-Int with route redirect.", "All device packages exist.", "Template Services saved."),
    ("p4-deploy", 4, "Deploy graph on Ext-to-WebSrv", "Tenants > Contracts > Service Graph", ["service_graph.contract_name", "service_graph.consumer", "contracts_filters.contract"], "Consumer ExternalNet; provider Web-Srv BD.", "Contract Ext-to-WebSrv exists.", "Service graph deployed; PBR true on all nodes."),
    ("p4-hc", 4, "Health check direct connect (C4)", "Service graph policy tuning", ["service_graph.health_check_direct_connect_c4"], "Permit Alt-Int → server health checks.", "Graph deployed.", "C4 Direct Connect = True for health path."),
    ("p5-flow-payment", 5, "Use case 1: PCI payment flow", "End-to-end trace", ["safe.use_case_payment_pci", "radware.alt_ext.vip"], "L3Out → ALT-Ext WAF/SSLi → FTD → ALT-Int SSL → HyperFlex.", "All policies deployed.", "Transaction succeeds; hits visible on FMC and AppWall."),
    ("p5-flow-vpn", 5, "Use case 2: VPN work order", "Edge → Core → same service chain", ["safe.use_case_remote_workorder", "fmc.rule_field_engineer"], "Internet VPN lands core; same sandwich path.", "VPN pool and FTD rule present.", "Work order app reachable for engineer group."),
    ("p6-ha", 6, "FTD cluster failover test", "FMC > Devices > HA", ["ftd.cluster_name", "ftd.ha_mode"], "Verify stateful failover without asymmetric PBR.", "Cluster in sync.", "Failover < design RTO; sessions recovered or re-established."),
    ("p6-routes", 6, "OSPF & PBR day-2 check", "APIC CLI / Radware Monitoring", ["pbr.symmetric_return", "logging_telemetry.sla_tracking"], "VIP remains via OSPF; PBR counters increment.", "Production change window.", "show ip route ospf; PBR hit counts balanced."),
    ("p6-fmc-deploy", 6, "FMC deploy & logging", "FMC Deploy + FTD troubleshooting", ["fmc.access_policy", "logging_telemetry.fmc_syslog"], "Push policies; enable syslog to SIEM.", "Pending deploy queue empty.", "Deploy success; events in FMC."),
    ("p6-tests", 6, "Design-guide validation battery", "Validation Testing section", ["validation.test_identity", "validation.test_waf"], "Run four published test cases.", "Test users in AD realm.", "All four test cases pass or documented exceptions."),
]


def flatten_vars(d: dict, prefix: str = "") -> dict[str, object]:
    out: dict[str, object] = {}
    for k, v in d.items():
        key = f"{prefix}.{k}" if prefix else k
        if isinstance(v, dict) and k not in ("meta",):
            # still flatten nested dicts with dot notation
            if all(isinstance(x, (dict, list, str, int, float, bool)) or x is None for x in v.values()):
                if not any(isinstance(x, dict) for x in v.values()):
                    out[key] = v
                    continue
        if isinstance(v, dict):
            out.update(flatten_vars(v, key))
        else:
            out[key] = v
    return out


def yaml_dump(obj, indent=0) -> str:
    lines = []
    ind = "  " * indent
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, (dict, list)):
                lines.append(f"{ind}{k}:")
                lines.append(yaml_dump(v, indent + 1))
            else:
                if isinstance(v, bool):
                    val = "true" if v else "false"
                elif v is None:
                    val = "null"
                else:
                    val = str(v)
                    if ":" in val or val.startswith("{{"):
                        val = f'"{val}"'
                lines.append(f"{ind}{k}: {val}")
    elif isinstance(obj, list):
        for item in obj:
            if isinstance(item, dict):
                lines.append(f"{ind}-")
                lines.append(yaml_dump(item, indent + 1))
            else:
                lines.append(f"{ind}- {item}")
    return "\n".join(x for x in lines if x != "")


def build_steps_js() -> str:
    steps = []
    for i, row in enumerate(RAW_STEPS):
        sid, ph, title, gui, vars_, intent, pre, post = row
        steps.append(
            {
                "id": sid,
                "phase": ph,
                "order": i + 1,
                "title": title,
                "guiPath": gui,
                "vars": vars_,
                "intent": intent,
                "preChecks": pre,
                "postChecks": post,
            }
        )
    return "window.SDC_STEPS = " + json.dumps(steps, indent=2) + ";\n"


WORKFLOW_CSS = """
:root,html[data-theme="light"]{--bg:#f8fafc;--ink:#0f172a;--muted:#475569;--line:#e2e8f0;--card:#fff;--chip:#e2e8f0;--code:#0b1220;--code-fg:#e2e8f0;--link:#1d4ed8;--btn-bg:#fff;--btn-fg:#0f172a;--btn-bd:#94a3b8}
html[data-theme="dark"]{--bg:#0f172a;--ink:#e2e8f0;--muted:#94a3b8;--line:#334155;--card:#1e293b;--chip:#334155;--code:#020617;--code-fg:#e2e8f0;--link:#93c5fd;--btn-bg:#1e293b;--btn-fg:#e2e8f0;--btn-bd:#475569}
.sdc-shell{display:grid;grid-template-columns:minmax(0,300px) minmax(0,1fr);gap:20px;margin:20px 0 32px}
@media(max-width:920px){.sdc-shell{grid-template-columns:1fr}}
.sdc-rail{position:sticky;top:12px;max-height:calc(100vh - 24px);overflow-y:auto;border:1px solid var(--line);border-radius:12px;background:var(--card);padding:12px}
.sdc-phase-h{font:700 11px/1.2 system-ui;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin:12px 0 6px}
.sdc-step-btn{display:block;width:100%;text-align:left;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink);padding:8px 10px;margin:0 0 6px;cursor:pointer;font:600 12.5px/1.35 system-ui}
.sdc-step-btn.on{border-color:#1e4b8f;background:color-mix(in srgb,#1e4b8f 14%,var(--card))}
.sdc-main{border:1px solid var(--line);border-radius:12px;background:var(--card);padding:16px 18px;min-width:0}
.sdc-meta{font-size:13px;color:var(--muted);margin:0 0 12px}
.sdc-vars-chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 12px}
.sdc-vars-chips code{font-size:11px;padding:3px 8px;border-radius:999px;background:var(--chip)}
.sdc-checks{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:12px 0}
@media(max-width:640px){.sdc-checks{grid-template-columns:1fr}}
.sdc-checks .box{border:1px solid var(--line);border-radius:10px;padding:10px;font-size:13px}
.sdc-checks h4{margin:0 0 6px;font-size:12px;text-transform:uppercase;color:var(--muted)}
.mvar-panel{border:1px solid var(--line);border-radius:12px;background:var(--card);padding:14px;margin:16px 0}
.mvar-toolbar{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 10px}
.mvar-toolbar button,.mvar-toolbar a{font:600 12px system-ui;padding:6px 12px;border-radius:999px;border:1px solid var(--btn-bd);background:var(--btn-bg);color:var(--btn-fg);cursor:pointer;text-decoration:none}
#mvar-view{font:12px/1.45 ui-monospace,monospace;max-height:360px;overflow:auto;border:1px solid var(--line);border-radius:8px;padding:10px;background:var(--code);color:var(--code-fg);white-space:pre-wrap}
.phase-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px;margin:16px 0}
.phase-card{display:block;text-decoration:none;color:inherit;border:1px solid var(--line);border-radius:12px;padding:12px 14px;border-top:4px solid var(--c,#2563eb);background:var(--card)}
.phase-card h3{margin:0 0 6px;font-size:1rem}
.phase-card p{margin:0;font-size:13px;color:var(--muted)}
.diag-scroll{overflow-x:auto;border:1px solid var(--line);border-radius:12px;padding:8px;background:var(--card);margin:12px 0}
.diag-scroll svg{display:block;max-width:100%;height:auto}
.step-card{border:1px solid var(--line);border-radius:10px;padding:12px;margin:10px 0;background:var(--card)}
.step-card h3{margin:0 0 8px;font-size:1.05rem}
"""


WORKFLOW_JS = r"""
(function () {
  "use strict";
  var KEY = "sdcAciRadwareWorkflow_v1";
  var steps = window.SDC_STEPS || [];
  var state = { index: 0, done: {} };

  function load() {
    try {
      var raw = localStorage.getItem(KEY);
      if (raw) state = Object.assign(state, JSON.parse(raw));
    } catch (e) {}
  }
  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {}
  }
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;");
  }
  function stepAt(i) { return steps[i] || null; }

  function renderRail() {
    var rail = document.getElementById("sdc-rail");
    if (!rail) return;
    rail.innerHTML = "";
    var curPh = -1;
    steps.forEach(function (st, i) {
      if (st.phase !== curPh) {
        curPh = st.phase;
        var h = document.createElement("div");
        h.className = "sdc-phase-h";
        h.textContent = "Phase " + curPh;
        rail.appendChild(h);
      }
      var b = document.createElement("button");
      b.type = "button";
      b.className = "sdc-step-btn" + (i === state.index ? " on" : "") + (state.done[st.id] ? " done" : "");
      b.textContent = st.order + ". " + st.title;
      b.onclick = function () { state.index = i; save(); renderAll(); };
      rail.appendChild(b);
    });
  }

  function renderMain() {
    var st = stepAt(state.index);
    if (!st) return;
    var title = document.getElementById("sdc-title");
    var meta = document.getElementById("sdc-meta");
    var chips = document.getElementById("sdc-var-chips");
    var intent = document.getElementById("sdc-intent");
    var pre = document.getElementById("sdc-pre");
    var post = document.getElementById("sdc-post");
    if (title) title.textContent = st.title;
    if (meta) meta.innerHTML = "<span>GUI: <code>" + esc(st.guiPath) + "</code></span> · <span>Phase " + st.phase + "</span>";
    if (chips) {
      chips.innerHTML = st.vars.map(function (v) {
        return "<code>{{ " + esc(v) + " }}</code>";
      }).join("");
    }
    if (intent) intent.textContent = st.intent;
    if (pre) pre.textContent = st.preChecks;
    if (post) post.textContent = st.postChecks;
  }

  function renderAll() {
    renderRail();
    renderMain();
  }

  function wireNav() {
    var prev = document.getElementById("sdc-prev");
    var next = document.getElementById("sdc-next");
    var done = document.getElementById("sdc-mark-done");
    if (prev) prev.onclick = function () {
      state.index = Math.max(0, state.index - 1);
      save(); renderAll();
    };
    if (next) next.onclick = function () {
      state.index = Math.min(steps.length - 1, state.index + 1);
      save(); renderAll();
    };
    if (done) done.onclick = function () {
      var st = stepAt(state.index);
      if (st) state.done[st.id] = true;
      state.index = Math.min(steps.length - 1, state.index + 1);
      save(); renderAll();
    };
  }

  load();
  renderAll();
  wireNav();
})();
"""


def pipeline_svg() -> str:
    colors = [p["color"] for p in PHASES]
    titles = [f"Ph{p['id']}" for p in PHASES]
    w, h = 1100, 220
    parts = [
        f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="Workflow build order Phase 0 through 6">',
        f'<text x="20" y="28" font-size="16" font-weight="700" fill="currentColor">Master-vars dependency pipeline</text>',
    ]
    x = 30
    for i, ph in enumerate(PHASES):
        bw = 130
        parts.append(
            f'<rect x="{x}" y="50" width="{bw}" height="72" rx="10" fill="{ph["color"]}" opacity="0.2" stroke="{ph["color"]}" stroke-width="2"/>'
        )
        parts.append(
            f'<text x="{x + bw/2}" y="78" text-anchor="middle" font-size="13" font-weight="700" fill="currentColor">{titles[i]}</text>'
        )
        parts.append(
            f'<text x="{x + bw/2}" y="98" text-anchor="middle" font-size="10" fill="currentColor" opacity="0.85">{esc_short(ph["title"], 22)}</text>'
        )
        if i < len(PHASES) - 1:
            parts.append(
                f'<path d="M{x+bw+4} 86 H{x+bw+34}" stroke="currentColor" stroke-width="2" marker-end="url(#arr)"/>'
            )
        x += bw + 38
    parts.append(
        '<defs><marker id="arr" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill="currentColor"/></marker></defs>'
    )
    parts.append(
        '<text x="30" y="155" font-size="12" fill="currentColor">Every step binds {{ master-var }} keys — edit master-vars.yaml once, then re-run phases 1–6.</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts)


def esc_short(s: str, n: int) -> str:
    return s if len(s) <= n else s[: n - 1] + "…"


def traffic_svg() -> str:
    return textwrap.dedent(
        """
    <svg viewBox="0 0 1120 420" role="img" aria-label="Chained PBR traffic flow">
      <text x="20" y="30" font-size="16" font-weight="700" fill="currentColor">North-south chained PBR (symmetric return)</text>
      <rect x="20" y="60" width="100" height="50" rx="8" fill="#2563eb" opacity="0.25" stroke="#2563eb"/>
      <text x="70" y="90" text-anchor="middle" font-size="11" fill="currentColor">Client</text>
      <path d="M120 85 H170" stroke="currentColor" stroke-width="2" marker-end="url(#a2)"/>
      <rect x="170" y="55" width="110" height="60" rx="8" fill="#0e7490" opacity="0.2" stroke="#0e7490"/>
      <text x="225" y="82" text-anchor="middle" font-size="10" fill="currentColor">L3Out-Main</text>
      <text x="225" y="98" text-anchor="middle" font-size="9" fill="currentColor">{{ l3out.main.ext_epg }}</text>
      <path d="M280 85 H330" stroke="currentColor" stroke-width="2" marker-end="url(#a2)"/>
      <rect x="330" y="45" width="120" height="80" rx="8" fill="#7c3aed" opacity="0.2" stroke="#7c3aed"/>
      <text x="390" y="78" text-anchor="middle" font-size="10" fill="currentColor">ALT-Ext ADC</text>
      <text x="390" y="94" text-anchor="middle" font-size="9" fill="currentColor">SSLi + AppWall WAF</text>
      <text x="390" y="110" text-anchor="middle" font-size="9" fill="currentColor">VIP {{ radware.alt_ext.vip }}</text>
      <path d="M450 85 H500" stroke="currentColor" stroke-width="2" marker-end="url(#a2)"/>
      <rect x="500" y="50" width="120" height="70" rx="8" fill="#dc2626" opacity="0.2" stroke="#dc2626"/>
      <text x="560" y="80" text-anchor="middle" font-size="10" fill="currentColor">FTD Cluster</text>
      <text x="560" y="98" text-anchor="middle" font-size="9" fill="currentColor">PBR {{ pbr.ftd_cluster.ip }}</text>
      <path d="M620 85 H670" stroke="currentColor" stroke-width="2" marker-end="url(#a2)"/>
      <rect x="670" y="45" width="120" height="80" rx="8" fill="#7c3aed" opacity="0.2" stroke="#7c3aed"/>
      <text x="730" y="78" text-anchor="middle" font-size="10" fill="currentColor">ALT-Int ADC</text>
      <text x="730" y="94" text-anchor="middle" font-size="9" fill="currentColor">Re-encrypt TLS</text>
      <text x="730" y="110" text-anchor="middle" font-size="9" fill="currentColor">VIP {{ radware.alt_int.vip }}</text>
      <path d="M790 85 H840" stroke="currentColor" stroke-width="2" marker-end="url(#a2)"/>
      <rect x="840" y="55" width="130" height="60" rx="8" fill="#15803d" opacity="0.2" stroke="#15803d"/>
      <text x="905" y="82" text-anchor="middle" font-size="10" fill="currentColor">Web/App EPGs</text>
      <text x="905" y="98" text-anchor="middle" font-size="9" fill="currentColor">{{ bridge_domains.web_srv.name }}</text>
      <path d="M970 85 H1020" stroke="currentColor" stroke-width="2" marker-end="url(#a2)"/>
      <rect x="1020" y="60" width="80" height="50" rx="8" fill="#475569" opacity="0.25" stroke="#475569"/>
      <text x="1060" y="90" text-anchor="middle" font-size="11" fill="currentColor">DB / App</text>
      <path d="M1060 110 V360 H90 V120" fill="none" stroke="#f59e0b" stroke-width="2" stroke-dasharray="6 4" marker-end="url(#a2)"/>
      <text x="540" y="380" text-anchor="middle" font-size="12" fill="#f59e0b">Return path — symmetric PBR via same service graph nodes</text>
      <defs><marker id="a2" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill="currentColor"/></marker></defs>
    </svg>
    """
    ).strip()


def mvar_panel_js() -> str:
    return r"""
(function(){
  var pre=document.getElementById('mvar-view');
  var data=null;
  function load(cb){
    fetch('master-vars.json').then(function(r){return r.json();}).then(function(j){data=j;cb(j);}).catch(function(){
      if(pre) pre.textContent='Could not load master-vars.json';
    });
  }
  function render(obj){
    if(pre) pre.textContent=JSON.stringify(obj,null,2);
  }
  var bY=document.getElementById('mvar-copy-yaml');
  var bJ=document.getElementById('mvar-copy-json');
  var bD=document.getElementById('mvar-dl-json');
  if(bJ) bJ.onclick=function(){navigator.clipboard.writeText(JSON.stringify(data,null,2));};
  if(bY) bY.onclick=function(){fetch('master-vars.yaml').then(function(r){return r.text();}).then(function(t){navigator.clipboard.writeText(t);});};
  if(bD){bD.href='master-vars.json';bD.download='master-vars.json';}
  load(render);
})();
"""


def phase_page(ph: dict) -> str:
    phase_steps = [s for s in RAW_STEPS if s[1] == ph["id"]]
    cards = []
    for row in phase_steps:
        sid, _, title, gui, vars_, intent, pre, post = row
        vchips = " ".join(f"<code>{{{{ {v} }}}}</code>" for v in vars_)
        cards.append(
            f"""<article class="step-card" id="{sid}">
<h3>{title}</h3>
<p class="sdc-meta">GUI/MO path: <code>{gui}</code></p>
<div class="sdc-vars-chips">{vchips}</div>
<p><strong>Security intent:</strong> {intent}</p>
<div class="sdc-checks">
<div class="box"><h4>Pre-checks</h4><p>{pre}</p></div>
<div class="box"><h4>Post-checks</h4><p>{post}</p></div>
</div>
</article>"""
        )
    body = "\n".join(cards)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{ph['title']} · SDC ACI + FTD + Radware</title>
<script id="tt-boot">(function(){{var t;try{{t=localStorage.getItem('siteTheme')}}catch(e){{t=null}};if(t!=='light'&&t!=='dark'){{t=(window.matchMedia&&window.matchMedia('(prefers-color-scheme: dark)').matches)?'dark':'light'}};document.documentElement.setAttribute('data-theme',t);document.documentElement.style.colorScheme=t;}})();</script>
<link rel="stylesheet" href="/zfrontier/cisco-sdc-aci-radware-workflow/assets/workflow.css">
<link rel="stylesheet" href="/TestWorkFlow/assets/workflow.css">
<style id="tt-theme-min">body{{max-width:1200px;margin:0 auto;padding:20px;background:var(--bg,#0f172a);color:var(--ink,#e2e8f0)}} a{{color:var(--link,#93c5fd)}} .kicker{{display:inline-block;padding:3px 10px;border-radius:6px;font:700 11px system-ui;color:#fff;background:{ph['color']}}}</style>
</head>
<body>
<script src="/zfrontier/cisco-sdc-aci-radware-workflow/assets/theme-toggle.js"></script>
<nav class="crumb" style="font-size:13px;margin:8px 0"><a href="/">Home</a> › <a href="/zfrontier/">zFrontier</a> › <a href="/zfrontier/cisco-sdc-aci-radware-workflow/">SDC ACI + Radware</a> › Phase {ph['id']}</nav>
<span class="kicker">Phase {ph['id']}</span>
<h1>{ph['title']}</h1>
<p class="lede" style="color:var(--muted)">{ph['intent']}</p>
<p><a href="/zfrontier/cisco-sdc-aci-radware-workflow/">← Workflow hub</a> · <a href="/zfrontier/cisco-sdc-aci-radware-workflow/#workflow">Interactive steps</a></p>
{body}
</body>
</html>"""


def hub_index() -> str:
    phase_links = "\n".join(
        f'<a class="phase-card" style="--c:{p["color"]}" href="phases/{p["slug"]}.html"><h3>Phase {p["id"]}</h3><p>{p["title"]}</p></a>'
        for p in PHASES
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SDC ACI + Secure Firewall + Radware ADC Workflow</title>
<meta name="description" content="Cisco sdc-aci-radware (Jan 2022) master variables, phased workflow, and chained PBR diagrams for Secure Data Center on ACI.">
<script id="tt-boot">(function(){{var t;try{{t=localStorage.getItem('siteTheme')}}catch(e){{t=null}};if(t!=='light'&&t!=='dark'){{t=(window.matchMedia&&window.matchMedia('(prefers-color-scheme: dark)').matches)?'dark':'light'}};document.documentElement.setAttribute('data-theme',t);document.documentElement.style.colorScheme=t;}})();</script>
<link rel="stylesheet" href="assets/workflow.css">
<link rel="stylesheet" href="/TestWorkFlow/assets/workflow.css">
<style id="tt-theme-min">body{{max-width:1200px;margin:0 auto;padding:20px;background:var(--bg,#0f172a);color:var(--ink,#e2e8f0)}} a{{color:var(--link,#93c5fd)}} .kicker{{display:inline-block;padding:3px 10px;border-radius:6px;font:700 11px system-ui;color:#fff;background:#dc2626}} .lede{{color:var(--muted)}} h1{{margin-top:8px}}</style>
</head>
<body>
<script src="assets/theme-toggle.js"></script>
<nav class="crumb" style="font-size:13px;margin:8px 0"><a href="/">Home</a> › <a href="/zfrontier/">zFrontier</a> › SDC ACI + Radware workflow</nav>
<span class="kicker">zFrontier workflow</span>
<h1>Cisco Secure Data Center — ACI, FTD/FMC &amp; Radware Alteon</h1>
<p class="lede">Derived from Cisco CVD <em>sdc-aci-radware</em> (January 2022). One <code>master-vars</code> file drives every step: SAFE scope → ACI tenant/L3Out/PBR → FTD sandwich → Radware SSLi/WAF → chained service graph → validation. Plain HTML; no build step.</p>
<p>Official guide: <a href="{MASTER['meta']['guide_url']}" rel="noopener">Cisco sdc-aci-radware design guide</a></p>

<h2 id="diagrams">Visual flows</h2>
<div class="diag-scroll">{pipeline_svg()}</div>
<div class="diag-scroll">{traffic_svg()}</div>

<h2 id="master-vars">Standard master variables</h2>
<div class="mvar-panel">
  <div class="mvar-toolbar">
    <button type="button" id="mvar-copy-yaml">Copy YAML</button>
    <button type="button" id="mvar-copy-json">Copy JSON</button>
    <a id="mvar-dl-json" href="master-vars.json" download>Download JSON</a>
    <a href="master-vars.yaml" download>Download YAML</a>
  </div>
  <div id="mvar-view" aria-label="Master variables JSON">Loading…</div>
</div>

<h2 id="phases">Workflow phases</h2>
<div class="phase-grid">{phase_links}</div>

<h2 id="workflow">Interactive step workflow</h2>
<div class="sdc-shell">
  <aside class="sdc-rail" id="sdc-rail" aria-label="Workflow steps"></aside>
  <section class="sdc-main">
    <h3 id="sdc-title" style="margin-top:0">—</h3>
    <div class="sdc-meta" id="sdc-meta"></div>
    <p id="sdc-intent"></p>
    <div class="sdc-vars-chips" id="sdc-var-chips"></div>
    <div class="sdc-checks">
      <div class="box"><h4>Pre-checks</h4><p id="sdc-pre"></p></div>
      <div class="box"><h4>Post-checks</h4><p id="sdc-post"></p></div>
    </div>
    <h4>MO / GUI path</h4>
    <p class="sdc-meta" id="sdc-gui-hint">See meta line above for APIC/FMC/Radware navigation.</p>
    <p style="margin-top:16px">
      <button type="button" id="sdc-prev">← Previous</button>
      <button type="button" id="sdc-mark-done">Mark done &amp; next</button>
      <button type="button" id="sdc-next">Next →</button>
    </p>
  </section>
</div>

<script src="assets/steps-data.js"></script>
<script src="assets/workflow-app.js"></script>
<script>{mvar_panel_js()}</script>
</body>
</html>"""


THEME_TOGGLE_JS = r"""
(function(){
function preferred(){try{var t=localStorage.getItem('siteTheme');if(t==='light'||t==='dark')return t}catch(e){}return (window.matchMedia&&window.matchMedia('(prefers-color-scheme: dark)').matches)?'dark':'light';}
function apply(m){document.documentElement.setAttribute('data-theme',m);document.documentElement.style.colorScheme=m;var b=document.getElementById('tt-btn');if(b){b.textContent=m==='dark'?'Light':'Dark';}}
var w=document.createElement('div');w.id='tt-wrap';w.style.cssText='display:flex;justify-content:flex-end;gap:8px;margin-bottom:8px';
var btn=document.createElement('button');btn.id='tt-btn';btn.type='button';btn.style.cssText='font:600 12px system-ui;padding:6px 12px;border-radius:999px;border:1px solid var(--line,#334155);background:var(--card);color:var(--ink);cursor:pointer';
btn.onclick=function(){var m=preferred()==='dark'?'light':'dark';try{localStorage.setItem('siteTheme',m)}catch(e){}apply(m);};
w.appendChild(btn);document.body.insertBefore(w,document.body.firstChild);apply(preferred());
})();
"""


def main():
    os.makedirs(os.path.join(ROOT, "assets"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "phases"), exist_ok=True)

    # YAML via json is ugly; use simple dump
    try:
        import yaml  # type: ignore

        with open(os.path.join(ROOT, "master-vars.yaml"), "w") as f:
            yaml.safe_dump(MASTER, f, sort_keys=False, default_flow_style=False, allow_unicode=True)
    except ImportError:
        with open(os.path.join(ROOT, "master-vars.yaml"), "w") as f:
            f.write(yaml_dump(MASTER))

    with open(os.path.join(ROOT, "master-vars.json"), "w") as f:
        json.dump(MASTER, f, indent=2)
        f.write("\n")

    with open(os.path.join(ROOT, "assets", "steps-data.js"), "w") as f:
        f.write(build_steps_js())

    with open(os.path.join(ROOT, "assets", "workflow-app.js"), "w") as f:
        f.write(WORKFLOW_JS)

    with open(os.path.join(ROOT, "assets", "workflow.css"), "w") as f:
        f.write(WORKFLOW_CSS)

    with open(os.path.join(ROOT, "assets", "theme-toggle.js"), "w") as f:
        f.write(THEME_TOGGLE_JS)

    with open(os.path.join(ROOT, "index.html"), "w") as f:
        f.write(hub_index())

    for ph in PHASES:
        path = os.path.join(ROOT, "phases", ph["slug"] + ".html")
        with open(path, "w") as f:
            f.write(phase_page(ph))

    print("Wrote", ROOT)


if __name__ == "__main__":
    main()