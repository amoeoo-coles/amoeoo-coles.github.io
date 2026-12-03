#!/usr/bin/env python3
"""One-shot generator for master-vars and steps-data.js (run from this directory)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

MASTER = {
    "meta": {
        "suite": "cisco-aci-multipod-workflow",
        "source_whitepaper": "c11-737855",
        "source_url": "https://www.cisco.com/c/en/us/solutions/collateral/data-center-virtualization/application-centric-infrastructure/white-paper-c11-737855.html",
        "aci_release_min": "2.0",
        "schema_version": 1,
    },
    "fabric": {
        "domain_name": "prod-mp",
        "apic_cluster_name": "apic-cluster-1",
        "pod_count": 2,
    },
    "pods": {
        "pod1": {
            "pod_id": 1,
            "pod_name": "POD1",
            "tep_pool": "10.1.0.0/16",
            "tep_vlan": 99,
            "spine_count": 2,
            "leaf_count": 4,
        },
        "pod2": {
            "pod_id": 2,
            "pod_name": "POD2",
            "tep_pool": "10.2.0.0/16",
            "tep_vlan": 99,
            "spine_count": 2,
            "leaf_count": 4,
        },
    },
    "ipn": {
        "vrf_name": "aci-ipn-vrf",
        "vlan_spine_uplink": 4,
        "ospf_area": "0.0.0.0",
        "ospf_area_type": "backbone",
        "mtu_min": 9150,
        "control_plane_mtu_aci_22plus": 9000,
        "pim_mode": "bidir",
        "gipo_multicast_range": "225.0.0.0/15",
        "gipo_rp_primary": "225.0.0.1",
        "gipo_rp_phantom_secondary": "225.0.0.2",
        "arp_glean_mcast_group": "239.255.255.240",
        "dhcp_relay_enabled": True,
        "qos_policy_plane_dscp": "EF",
        "qos_control_plane_dscp": "CS4",
        "qos_data_plane_dscp": "AF11",
        "spine_subinterface_encap_vlan": 4,
        "devices": {
            "ipn1": {
                "hostname": "IPN1",
                "loopback0": "10.255.1.1/32",
                "pod1_spine_link": "10.240.1.0/30",
                "pod2_spine_link": "10.240.2.0/30",
            },
            "ipn2": {
                "hostname": "IPN2",
                "loopback0": "10.255.1.2/32",
                "pod1_spine_link": "10.240.1.4/30",
                "pod2_spine_link": "10.240.2.4/30",
            },
        },
    },
    "spine_ipn_links": {
        "pod1_spine1_ipn1": "{{ ipn.devices.ipn1.pod1_spine_link }}",
        "pod1_spine2_ipn2": "{{ ipn.devices.ipn2.pod1_spine_link }}",
        "pod2_spine1_ipn1": "{{ ipn.devices.ipn1.pod2_spine_link }}",
        "pod2_spine2_ipn2": "{{ ipn.devices.ipn2.pod2_spine_link }}",
    },
    "overlay": {
        "mpbgp_asn": 65123,
        "evpn_af": "l2vpn-evpn",
        "route_reflector_policy": "spine-per-pod",
        "coop_mode": "per-pod-instance",
        "data_plane_tep_role": "leaf-spine-vxlan",
        "control_plane_tep_role": "spine-loopback-vtep",
        "pervasive_gateway_enabled": True,
        "isis_metric_ipn_preference": 10,
    },
    "apic_cluster": {
        "node1_pod": 1,
        "node2_pod": 1,
        "node3_pod": 2,
        "node4_pod": 2,
        "node5_pod": 2,
        "management_epg": "infra/MgmtEPG",
        "ext_mgmt_l3out": "infra-mgmt-l3out",
    },
    "config_zones": {
        "zone_pod1_name": "zone-pod1",
        "zone_pod2_name": "zone-pod2",
        "restricted_objects": ["fabricNode", "eqptFabricPol"],
    },
    "multicast_gipo": {
        "range": "225.0.0.0/15",
        "rp_pod1_range": "225.0.0.0/17",
        "rp_pod2_range": "225.0.128.0/17",
        "bidir_rpf_override": True,
    },
    "l3out_external": {
        "transit_mode": "optimal-ingress-egress",
        "golf_enabled": True,
        "l3out_pod1_name": "L3OUT-POD1-TRANSIT",
        "l3out_pod2_name": "L3OUT-POD2-TRANSIT",
        "shadow_l3out_secondary_pod": True,
        "vrf_leak_for_shared_services": True,
    },
    "l4_l7_services": {
        "fw_mode_active_standby": True,
        "fw_mode_active_active_multipod": True,
        "adc_pbr_stretched_pods": True,
        "service_graph_template": "svc-fw-adc-aapod",
        "device_cluster_pod1": "FW-CLUSTER-P1",
        "device_cluster_pod2": "FW-CLUSTER-P2",
    },
    "vmotion_migration": {
        "stretched_bd_enabled": True,
        "l2_stretch_bd_name": "BD-vMotion-Stretch",
        "epg_name": "EPG-vMotion",
        "vmotion_vlan_encap": "vlan-1500",
        "live_migration_policy": "allow-cross-pod",
        "proxy_arp_on_stretched_bd": True,
    },
    "verification": {
        "cli_spine_ipn_ospf": "show ip ospf neighbor vrf overlay-1",
        "cli_spine_bgp_evpn": "show bgp l2vpn evpn summary",
        "cli_coop_db": "show coop endpoint",
        "cli_igmp_gipo": "show ip igmp groups vrf overlay-1",
        "rest_fabric_status": "/api/node/class/fabricPod.json",
    },
    "rollback": {
        "ipn_snapshot_dir": "/var/backup/ipn-pre-multipod",
        "apic_config_export": "configBackup",
        "wizard_pod_decommission_order": "reverse-pod-id",
    },
}


def yaml_dump(obj, indent=0):
    lines = []
    pad = "  " * indent
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, (dict, list)):
                lines.append(f"{pad}{k}:")
                lines.extend(yaml_dump(v, indent + 1))
            else:
                sv = json.dumps(v) if isinstance(v, str) else (
                    "true" if v is True else "false" if v is False else str(v)
                )
                if isinstance(v, str) and not sv.startswith('"'):
                    sv = json.dumps(v)
                lines.append(f"{pad}{k}: {sv}")
    elif isinstance(obj, list):
        for item in obj:
            if isinstance(item, (dict, list)):
                lines.append(f"{pad}-")
                lines.extend(yaml_dump(item, indent + 1))
            else:
                lines.append(f"{pad}- {json.dumps(item) if isinstance(item, str) else item}")
    return lines


def flatten(d, prefix=""):
    out = {}
    for k, v in d.items():
        key = f"{prefix}.{k}" if prefix else k
        if isinstance(v, dict):
            out.update(flatten(v, key))
        else:
            out[key] = v
    return out


STEPS = [
    {
        "id": "p0-prereq",
        "phase": 0,
        "phaseTitle": "Phase 0 — Pre-req & Master Vars",
        "title": "Validate design prerequisites",
        "guiPath": "— (design workbook)",
        "apicClass": "—",
        "vars": ["fabric.pod_count", "pods.pod1.tep_pool", "pods.pod2.tep_pool", "ipn.mtu_min"],
        "preChecks": ["Single APIC cluster model confirmed; Multi-Site not required", "TEP pools are non-overlapping /16 per pod"],
        "postChecks": ["master-vars.yaml reviewed and signed off", "IPN platform supports VLAN 4 subinterfaces and PIM Bidir"],
        "rollback": "No fabric change; revisit {{ rollback.apic_config_export }} baseline only",
        "actions": "Load {{ meta.suite }} master variables; align with c11-737855 sections 1–3.",
    },
    {
        "id": "p0-master-sync",
        "phase": 0,
        "phaseTitle": "Phase 0 — Pre-req & Master Vars",
        "title": "Publish master-vars to NetBox / NaC",
        "guiPath": "System › Config › Import/Export",
        "apicClass": "configExportImp",
        "vars": ["meta.schema_version", "fabric.domain_name", "overlay.mpbgp_asn"],
        "preChecks": ["Git branch for multipod provision exists"],
        "postChecks": ["master-vars.json hash recorded in change ticket"],
        "rollback": "Revert git commit touching master-vars",
        "actions": "Export panel on this page → copy YAML/JSON for ansible group_vars.",
    },
    {
        "id": "p1-ipn-vrf",
        "phase": 1,
        "phaseTitle": "Phase 1 — IPN Underlay",
        "title": "Create IPN VRF and routed interfaces",
        "guiPath": "— (Nexus IPN CLI)",
        "apicClass": "—",
        "vars": ["ipn.vrf_name", "ipn.vlan_spine_uplink", "ipn.devices.ipn1.hostname", "ipn.mtu_min"],
        "preChecks": ["Spine ↔ IPN physical cabling complete", "LLDP shows spine ports up"],
        "postChecks": ["show vrf {{ ipn.vrf_name }}", "Interface MTU ≥ {{ ipn.mtu_min }}"],
        "rollback": "Restore {{ rollback.ipn_snapshot_dir }} NX-OS config",
        "actions": "Configure VRF, VLAN {{ ipn.vlan_spine_uplink }} subinterfaces on IPN toward each spine.",
    },
    {
        "id": "p1-ospf",
        "phase": 1,
        "phaseTitle": "Phase 1 — IPN Underlay",
        "title": "Enable OSPF area {{ ipn.ospf_area }} spine↔IPN",
        "guiPath": "— (Nexus IPN CLI)",
        "apicClass": "—",
        "vars": ["ipn.ospf_area", "pods.pod1.tep_pool", "pods.pod2.tep_pool"],
        "preChecks": ["Spine TEP pools programmed in APIC boot policy"],
        "postChecks": ["show ip ospf neighbor", "IPN learns TEP pools via OSPF"],
        "rollback": "Remove OSPF process on IPN uplinks",
        "actions": "Spine redistributes TEP pool; IPN installs ECMP to remote pools.",
    },
    {
        "id": "p1-dhcp",
        "phase": 1,
        "phaseTitle": "Phase 1 — IPN Underlay",
        "title": "DHCP relay across IPN for remote APIC/cIMC",
        "guiPath": "Fabric › Fabric Policies › Policies › Protocol › DHCP",
        "apicClass": "dhcpRelayP",
        "vars": ["ipn.dhcp_relay_enabled", "apic_cluster.ext_mgmt_l3out"],
        "preChecks": ["DHCP server reachable via {{ apic_cluster.ext_mgmt_l3out }}"],
        "postChecks": ["New node discovery receives DHCP on remote pod"],
        "rollback": "Disable relay on spine IPN interfaces",
        "actions": "Enable relay when {{ ipn.dhcp_relay_enabled }} is true.",
    },
    {
        "id": "p1-pim",
        "phase": 1,
        "phaseTitle": "Phase 1 — IPN Underlay",
        "title": "PIM Bidir + GIPo range {{ multicast_gipo.range }}",
        "guiPath": "— (Nexus IPN CLI)",
        "apicClass": "—",
        "vars": [
            "multicast_gipo.range",
            "multicast_gipo.rp_pod1_range",
            "gipo_rp_primary",
            "ipn.pim_mode",
        ],
        "preChecks": ["RP phantom redundancy designed"],
        "postChecks": ["show ip pim rp", "(*,G) for GIPo exists"],
        "rollback": "Remove PIM configuration from IPN",
        "actions": "Configure BIDIR-PIM RPs per white paper Fig. 13; use {{ ipn.gipo_rp_primary }}.",
    },
    {
        "id": "p2-spine-ipn",
        "phase": 2,
        "phaseTitle": "Phase 2 — Spine-to-IPN & Multi-Pod Wizard",
        "title": "Attach spines to IPN (infra RsVxlanCtx)",
        "guiPath": "System › Multipod / Fabric Setup",
        "apicClass": "fabricExtPol / fabricExtConnP",
        "vars": ["spine_ipn_links.pod1_spine1_ipn1", "ipn.spine_subinterface_encap_vlan"],
        "preChecks": ["No back-to-back spine links between pods"],
        "postChecks": ["fabricExtConnP shows connected", "CoS→DSCP maps applied"],
        "rollback": "Remove fabric extension policy",
        "actions": "Map spine ports to IPN with VLAN {{ ipn.spine_subinterface_encap_vlan }}.",
    },
    {
        "id": "p2-wizard",
        "phase": 2,
        "phaseTitle": "Phase 2 — Spine-to-IPN & Multi-Pod Wizard",
        "title": "Run Multi-Pod Setup Wizard for Pod 2",
        "guiPath": "System › Setup › Fabric connectivity › Multi-Pod",
        "apicClass": "fabricPod / firmwareGroup",
        "vars": ["pods.pod2.pod_id", "pods.pod2.tep_pool", "fabric.domain_name"],
        "preChecks": ["Pod 1 healthy", "TEP pool for pod2 unique"],
        "postChecks": ["fabricPod:{{ pods.pod2.pod_name }} status OK"],
        "rollback": "{{ rollback.wizard_pod_decommission_order }}",
        "actions": "Register pod {{ pods.pod2.pod_id }} with pool {{ pods.pod2.tep_pool }}.",
    },
    {
        "id": "p3-apic",
        "phase": 3,
        "phaseTitle": "Phase 3 — APIC Cluster & Config Zones",
        "title": "Distribute APIC nodes across pods",
        "guiPath": "System › Controllers",
        "apicClass": "controllerNode / fabricNode",
        "vars": [
            "apic_cluster.node1_pod",
            "apic_cluster.node3_pod",
            "apic_cluster.node5_pod",
        ],
        "preChecks": ["APIC L3Out to OOB in each pod"],
        "postChecks": ["show cluster status", "All nodes visible from GUI"],
        "rollback": "Restore APIC placement from backup",
        "actions": "Place nodes per {{ apic_cluster.node3_pod }} stretch policy.",
    },
    {
        "id": "p3-zones",
        "phase": 3,
        "phaseTitle": "Phase 3 — APIC Cluster & Config Zones",
        "title": "Define configuration zones",
        "guiPath": "Admin › Configuration Zones",
        "apicClass": "configZone",
        "vars": ["config_zones.zone_pod1_name", "config_zones.zone_pod2_name"],
        "preChecks": ["Change window approved"],
        "postChecks": ["Misconfig scope limited to zone"],
        "rollback": "Delete config zones",
        "actions": "Scope {{ config_zones.restricted_objects }} to zones.",
    },
    {
        "id": "p4-mpbgp",
        "phase": 4,
        "phaseTitle": "Phase 4 — Overlay Control/Data Plane",
        "title": "MP-BGP EVPN ASN {{ overlay.mpbgp_asn }}",
        "guiPath": "Fabric › Fabric Policies › Policies › Protocol › BGP",
        "apicClass": "bgpInstPol / bgpPeerP",
        "vars": ["overlay.mpbgp_asn", "overlay.evpn_af", "overlay.route_reflector_policy"],
        "preChecks": ["IPN OSPF stable", "Spine loopbacks reachable"],
        "postChecks": ["{{ verification.cli_spine_bgp_evpn }}", "EVPN routes on remote spine"],
        "rollback": "Disable inter-pod MP-BGP session",
        "actions": "Enable EVPN AF between spine VTEPs across IPN.",
    },
    {
        "id": "p4-coop",
        "phase": 4,
        "phaseTitle": "Phase 4 — Overlay Control/Data Plane",
        "title": "COOP per-pod + overlay endpoint sync",
        "guiPath": "— (automatic)",
        "apicClass": "coopPol",
        "vars": ["overlay.coop_mode", "overlay.control_plane_tep_role"],
        "preChecks": ["MP-BGP EVPN established"],
        "postChecks": ["{{ verification.cli_coop_db }}", "Remote MAC on local spine"],
        "rollback": "Isolate pod COOP (support case)",
        "actions": "Verify separate COOP instance per pod; endpoints via EVPN.",
    },
    {
        "id": "p4-gipo",
        "phase": 4,
        "phaseTitle": "Phase 4 — Overlay Control/Data Plane",
        "title": "BUM / GIPo replication across pods",
        "guiPath": "—",
        "apicClass": "fvBD / mcastAddr",
        "vars": ["multicast_gipo.range", "ipn.arp_glean_mcast_group", "ipn.gipo_multicast_range"],
        "preChecks": ["PIM Bidir active", "Designated spine elected"],
        "postChecks": ["{{ verification.cli_igmp_gipo }}", "BUM reaches remote leaf"],
        "rollback": "Disable stretched BD flooding",
        "actions": "IGMP joins for each BD GIPo on designated spine.",
    },
    {
        "id": "p4-pgw",
        "phase": 4,
        "phaseTitle": "Phase 4 — Overlay Control/Data Plane",
        "title": "Pervasive gateway / anycast gateway",
        "guiPath": "Tenant › Networking › Bridge Domains",
        "apicClass": "fvBD / fvSubnet",
        "vars": ["overlay.pervasive_gateway_enabled", "l3out_external.golf_enabled"],
        "preChecks": ["BD subnets defined consistently in all pods"],
        "postChecks": ["Same gateway MAC/IP in both pods"],
        "rollback": "Disable pervasive gw flag on BD",
        "actions": "Enable when {{ overlay.pervasive_gateway_enabled }}.",
    },
    {
        "id": "p5-vmotion",
        "phase": 5,
        "phaseTitle": "Phase 5 — Live Workload Migration",
        "title": "Stretched BD for vMotion",
        "guiPath": "VMware › VMM › Attach BD",
        "apicClass": "fvBD / fvAEPg",
        "vars": [
            "vmotion_migration.stretched_bd_enabled",
            "vmotion_migration.l2_stretch_bd_name",
            "vmotion_migration.vmotion_vlan_encap",
        ],
        "preChecks": ["VMM domain attached in both pods"],
        "postChecks": ["vMotion succeeds across pods", "COOP shows VM MAC in both pods"],
        "rollback": "vMotion VMs back; shrink BD to single pod",
        "actions": "Configure {{ vmotion_migration.live_migration_policy }}.",
    },
    {
        "id": "p6-l3out",
        "phase": 6,
        "phaseTitle": "Phase 6 — External L3Out",
        "title": "Transit / optimal ingress-egress L3Outs",
        "guiPath": "Tenant › L3Outs",
        "apicClass": "l3extOut / l3extInstP",
        "vars": [
            "l3out_external.l3out_pod1_name",
            "l3out_external.transit_mode",
            "l3out_external.shadow_l3out_secondary_pod",
        ],
        "preChecks": ["External router peers in each pod"],
        "postChecks": ["Traffic uses local L3Out when optimal", "Shadow L3Out idle"],
        "rollback": "Remove secondary pod L3Out",
        "actions": "Enable {{ l3out_external.golf_enabled }} where required.",
    },
    {
        "id": "p7-fw",
        "phase": 7,
        "phaseTitle": "Phase 7 — Network Services",
        "title": "FW active-standby per pod",
        "guiPath": "Services › L4-L7 › Device Clusters",
        "apicClass": "vnsLDevCtx / vnsLIf",
        "vars": ["l4_l7_services.fw_mode_active_standby", "l4_l7_services.device_cluster_pod1"],
        "preChecks": ["Service graph template imported"],
        "postChecks": ["HA failover within pod", "Traffic hairpinned correctly"],
        "rollback": "Detach service graph",
        "actions": "Deploy cluster {{ l4_l7_services.device_cluster_pod1 }}.",
    },
    {
        "id": "p7-pbr",
        "phase": 7,
        "phaseTitle": "Phase 7 — Network Services",
        "title": "ADC / PBR active-active stretched pods",
        "guiPath": "Services › Service Graphs",
        "apicClass": "vnsAbsGraph / vnsRsCIf",
        "vars": ["l4_l7_services.adc_pbr_stretched_pods", "l4_l7_services.service_graph_template"],
        "preChecks": ["BDs stretched", "PBR redirect filters defined"],
        "postChecks": ["Symmetric PBR across pods"],
        "rollback": "Disable PBR contract",
        "actions": "Apply template {{ l4_l7_services.service_graph_template }}.",
    },
    {
        "id": "p8-verify",
        "phase": 8,
        "phaseTitle": "Phase 8 — Migration & Day-2",
        "title": "CLI / REST verification matrix",
        "guiPath": "Operations › Troubleshooting",
        "apicClass": "—",
        "vars": [
            "verification.cli_spine_ipn_ospf",
            "verification.rest_fabric_status",
            "verification.cli_spine_bgp_evpn",
        ],
        "preChecks": ["All prior phases marked complete"],
        "postChecks": ["Zero critical faults", "EPG learns remote endpoints"],
        "rollback": "Execute pod isolation runbook",
        "actions": "Run REST GET {{ verification.rest_fabric_status }}; compare to baseline.",
    },
    {
        "id": "p8-migrate",
        "phase": 8,
        "phaseTitle": "Phase 8 — Migration & Day-2",
        "title": "Migration scenarios (stretched → Multi-Pod)",
        "guiPath": "—",
        "apicClass": "fvTenant",
        "vars": ["fabric.pod_count", "rollback.wizard_pod_decommission_order"],
        "preChecks": ["Config backup taken"],
        "postChecks": ["Tenant policies consistent all pods", "Monitoring alerts quiet"],
        "rollback": "{{ rollback.apic_config_export }} restore",
        "actions": "Follow white paper § Migration Scenarios (stretched fabric evolution).",
    },
]


def main():
    yaml_lines = [
        "# Cisco ACI Multi-Pod — standard master variables",
        "# White paper c11-737855 (May 2022). Use {{ dotted.key }} in workflow steps.",
        "",
    ] + yaml_dump(MASTER)
    (ROOT / "master-vars.yaml").write_text("\n".join(yaml_lines) + "\n", encoding="utf-8")
    (ROOT / "master-vars.json").write_text(
        json.dumps(MASTER, indent=2, sort_keys=False) + "\n", encoding="utf-8"
    )

    # Fix var references in steps - map friendly names to paths
    var_aliases = {
        "gipo_rp_primary": "ipn.gipo_rp_primary",
    }
    for step in STEPS:
        step["vars"] = [var_aliases.get(v, v) for v in step["vars"]]

    js = (
        "/* Cisco ACI Multi-Pod workflow steps — phases 0–8, c11-737855 */\n"
        "window.MPWF_STEPS = "
        + json.dumps(STEPS, indent=2)
        + ";\n"
        "window.MPWF_PHASES = "
        + json.dumps(
            [
                {"id": i, "title": t}
                for i, t in enumerate(
                    [
                        "Pre-req & Master Vars",
                        "IPN Underlay",
                        "Spine-to-IPN & Wizard",
                        "APIC & Config Zones",
                        "Overlay Ctrl/Data",
                        "Live Migration",
                        "External L3Out",
                        "L4-L7 Services",
                        "Day-2 Verification",
                    ]
                )
            ],
            indent=2,
        )
        + ";\n"
        "window.MPWF_FLAT_VARS = "
        + json.dumps(flatten(MASTER), indent=2)
        + ";\n"
    )
    (ROOT / "assets" / "steps-data.js").write_text(js, encoding="utf-8")
    print("Wrote master-vars.yaml, master-vars.json, assets/steps-data.js")


if __name__ == "__main__":
    main()