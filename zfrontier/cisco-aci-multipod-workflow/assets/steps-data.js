/* Cisco ACI Multi-Pod workflow steps — phases 0–8, c11-737855 */
window.MPWF_STEPS = [
  {
    "id": "p0-prereq",
    "phase": 0,
    "phaseTitle": "Phase 0 \u2014 Pre-req & Master Vars",
    "title": "Validate design prerequisites",
    "guiPath": "\u2014 (design workbook)",
    "apicClass": "\u2014",
    "vars": [
      "fabric.pod_count",
      "pods.pod1.tep_pool",
      "pods.pod2.tep_pool",
      "ipn.mtu_min"
    ],
    "preChecks": [
      "Single APIC cluster model confirmed; Multi-Site not required",
      "TEP pools are non-overlapping /16 per pod"
    ],
    "postChecks": [
      "master-vars.yaml reviewed and signed off",
      "IPN platform supports VLAN 4 subinterfaces and PIM Bidir"
    ],
    "rollback": "No fabric change; revisit {{ rollback.apic_config_export }} baseline only",
    "actions": "Load {{ meta.suite }} master variables; align with c11-737855 sections 1\u20133."
  },
  {
    "id": "p0-master-sync",
    "phase": 0,
    "phaseTitle": "Phase 0 \u2014 Pre-req & Master Vars",
    "title": "Publish master-vars to NetBox / NaC",
    "guiPath": "System \u203a Config \u203a Import/Export",
    "apicClass": "configExportImp",
    "vars": [
      "meta.schema_version",
      "fabric.domain_name",
      "overlay.mpbgp_asn"
    ],
    "preChecks": [
      "Git branch for multipod provision exists"
    ],
    "postChecks": [
      "master-vars.json hash recorded in change ticket"
    ],
    "rollback": "Revert git commit touching master-vars",
    "actions": "Export panel on this page \u2192 copy YAML/JSON for ansible group_vars."
  },
  {
    "id": "p1-ipn-vrf",
    "phase": 1,
    "phaseTitle": "Phase 1 \u2014 IPN Underlay",
    "title": "Create IPN VRF and routed interfaces",
    "guiPath": "\u2014 (Nexus IPN CLI)",
    "apicClass": "\u2014",
    "vars": [
      "ipn.vrf_name",
      "ipn.vlan_spine_uplink",
      "ipn.devices.ipn1.hostname",
      "ipn.mtu_min"
    ],
    "preChecks": [
      "Spine \u2194 IPN physical cabling complete",
      "LLDP shows spine ports up"
    ],
    "postChecks": [
      "show vrf {{ ipn.vrf_name }}",
      "Interface MTU \u2265 {{ ipn.mtu_min }}"
    ],
    "rollback": "Restore {{ rollback.ipn_snapshot_dir }} NX-OS config",
    "actions": "Configure VRF, VLAN {{ ipn.vlan_spine_uplink }} subinterfaces on IPN toward each spine."
  },
  {
    "id": "p1-ospf",
    "phase": 1,
    "phaseTitle": "Phase 1 \u2014 IPN Underlay",
    "title": "Enable OSPF area {{ ipn.ospf_area }} spine\u2194IPN",
    "guiPath": "\u2014 (Nexus IPN CLI)",
    "apicClass": "\u2014",
    "vars": [
      "ipn.ospf_area",
      "pods.pod1.tep_pool",
      "pods.pod2.tep_pool"
    ],
    "preChecks": [
      "Spine TEP pools programmed in APIC boot policy"
    ],
    "postChecks": [
      "show ip ospf neighbor",
      "IPN learns TEP pools via OSPF"
    ],
    "rollback": "Remove OSPF process on IPN uplinks",
    "actions": "Spine redistributes TEP pool; IPN installs ECMP to remote pools."
  },
  {
    "id": "p1-dhcp",
    "phase": 1,
    "phaseTitle": "Phase 1 \u2014 IPN Underlay",
    "title": "DHCP relay across IPN for remote APIC/cIMC",
    "guiPath": "Fabric \u203a Fabric Policies \u203a Policies \u203a Protocol \u203a DHCP",
    "apicClass": "dhcpRelayP",
    "vars": [
      "ipn.dhcp_relay_enabled",
      "apic_cluster.ext_mgmt_l3out"
    ],
    "preChecks": [
      "DHCP server reachable via {{ apic_cluster.ext_mgmt_l3out }}"
    ],
    "postChecks": [
      "New node discovery receives DHCP on remote pod"
    ],
    "rollback": "Disable relay on spine IPN interfaces",
    "actions": "Enable relay when {{ ipn.dhcp_relay_enabled }} is true."
  },
  {
    "id": "p1-pim",
    "phase": 1,
    "phaseTitle": "Phase 1 \u2014 IPN Underlay",
    "title": "PIM Bidir + GIPo range {{ multicast_gipo.range }}",
    "guiPath": "\u2014 (Nexus IPN CLI)",
    "apicClass": "\u2014",
    "vars": [
      "multicast_gipo.range",
      "multicast_gipo.rp_pod1_range",
      "ipn.gipo_rp_primary",
      "ipn.pim_mode"
    ],
    "preChecks": [
      "RP phantom redundancy designed"
    ],
    "postChecks": [
      "show ip pim rp",
      "(*,G) for GIPo exists"
    ],
    "rollback": "Remove PIM configuration from IPN",
    "actions": "Configure BIDIR-PIM RPs per white paper Fig. 13; use {{ ipn.gipo_rp_primary }}."
  },
  {
    "id": "p2-spine-ipn",
    "phase": 2,
    "phaseTitle": "Phase 2 \u2014 Spine-to-IPN & Multi-Pod Wizard",
    "title": "Attach spines to IPN (infra RsVxlanCtx)",
    "guiPath": "System \u203a Multipod / Fabric Setup",
    "apicClass": "fabricExtPol / fabricExtConnP",
    "vars": [
      "spine_ipn_links.pod1_spine1_ipn1",
      "ipn.spine_subinterface_encap_vlan"
    ],
    "preChecks": [
      "No back-to-back spine links between pods"
    ],
    "postChecks": [
      "fabricExtConnP shows connected",
      "CoS\u2192DSCP maps applied"
    ],
    "rollback": "Remove fabric extension policy",
    "actions": "Map spine ports to IPN with VLAN {{ ipn.spine_subinterface_encap_vlan }}."
  },
  {
    "id": "p2-wizard",
    "phase": 2,
    "phaseTitle": "Phase 2 \u2014 Spine-to-IPN & Multi-Pod Wizard",
    "title": "Run Multi-Pod Setup Wizard for Pod 2",
    "guiPath": "System \u203a Setup \u203a Fabric connectivity \u203a Multi-Pod",
    "apicClass": "fabricPod / firmwareGroup",
    "vars": [
      "pods.pod2.pod_id",
      "pods.pod2.tep_pool",
      "fabric.domain_name"
    ],
    "preChecks": [
      "Pod 1 healthy",
      "TEP pool for pod2 unique"
    ],
    "postChecks": [
      "fabricPod:{{ pods.pod2.pod_name }} status OK"
    ],
    "rollback": "{{ rollback.wizard_pod_decommission_order }}",
    "actions": "Register pod {{ pods.pod2.pod_id }} with pool {{ pods.pod2.tep_pool }}."
  },
  {
    "id": "p3-apic",
    "phase": 3,
    "phaseTitle": "Phase 3 \u2014 APIC Cluster & Config Zones",
    "title": "Distribute APIC nodes across pods",
    "guiPath": "System \u203a Controllers",
    "apicClass": "controllerNode / fabricNode",
    "vars": [
      "apic_cluster.node1_pod",
      "apic_cluster.node3_pod",
      "apic_cluster.node5_pod"
    ],
    "preChecks": [
      "APIC L3Out to OOB in each pod"
    ],
    "postChecks": [
      "show cluster status",
      "All nodes visible from GUI"
    ],
    "rollback": "Restore APIC placement from backup",
    "actions": "Place nodes per {{ apic_cluster.node3_pod }} stretch policy."
  },
  {
    "id": "p3-zones",
    "phase": 3,
    "phaseTitle": "Phase 3 \u2014 APIC Cluster & Config Zones",
    "title": "Define configuration zones",
    "guiPath": "Admin \u203a Configuration Zones",
    "apicClass": "configZone",
    "vars": [
      "config_zones.zone_pod1_name",
      "config_zones.zone_pod2_name"
    ],
    "preChecks": [
      "Change window approved"
    ],
    "postChecks": [
      "Misconfig scope limited to zone"
    ],
    "rollback": "Delete config zones",
    "actions": "Scope {{ config_zones.restricted_objects }} to zones."
  },
  {
    "id": "p4-mpbgp",
    "phase": 4,
    "phaseTitle": "Phase 4 \u2014 Overlay Control/Data Plane",
    "title": "MP-BGP EVPN ASN {{ overlay.mpbgp_asn }}",
    "guiPath": "Fabric \u203a Fabric Policies \u203a Policies \u203a Protocol \u203a BGP",
    "apicClass": "bgpInstPol / bgpPeerP",
    "vars": [
      "overlay.mpbgp_asn",
      "overlay.evpn_af",
      "overlay.route_reflector_policy"
    ],
    "preChecks": [
      "IPN OSPF stable",
      "Spine loopbacks reachable"
    ],
    "postChecks": [
      "{{ verification.cli_spine_bgp_evpn }}",
      "EVPN routes on remote spine"
    ],
    "rollback": "Disable inter-pod MP-BGP session",
    "actions": "Enable EVPN AF between spine VTEPs across IPN."
  },
  {
    "id": "p4-coop",
    "phase": 4,
    "phaseTitle": "Phase 4 \u2014 Overlay Control/Data Plane",
    "title": "COOP per-pod + overlay endpoint sync",
    "guiPath": "\u2014 (automatic)",
    "apicClass": "coopPol",
    "vars": [
      "overlay.coop_mode",
      "overlay.control_plane_tep_role"
    ],
    "preChecks": [
      "MP-BGP EVPN established"
    ],
    "postChecks": [
      "{{ verification.cli_coop_db }}",
      "Remote MAC on local spine"
    ],
    "rollback": "Isolate pod COOP (support case)",
    "actions": "Verify separate COOP instance per pod; endpoints via EVPN."
  },
  {
    "id": "p4-gipo",
    "phase": 4,
    "phaseTitle": "Phase 4 \u2014 Overlay Control/Data Plane",
    "title": "BUM / GIPo replication across pods",
    "guiPath": "\u2014",
    "apicClass": "fvBD / mcastAddr",
    "vars": [
      "multicast_gipo.range",
      "ipn.arp_glean_mcast_group",
      "ipn.gipo_multicast_range"
    ],
    "preChecks": [
      "PIM Bidir active",
      "Designated spine elected"
    ],
    "postChecks": [
      "{{ verification.cli_igmp_gipo }}",
      "BUM reaches remote leaf"
    ],
    "rollback": "Disable stretched BD flooding",
    "actions": "IGMP joins for each BD GIPo on designated spine."
  },
  {
    "id": "p4-pgw",
    "phase": 4,
    "phaseTitle": "Phase 4 \u2014 Overlay Control/Data Plane",
    "title": "Pervasive gateway / anycast gateway",
    "guiPath": "Tenant \u203a Networking \u203a Bridge Domains",
    "apicClass": "fvBD / fvSubnet",
    "vars": [
      "overlay.pervasive_gateway_enabled",
      "l3out_external.golf_enabled"
    ],
    "preChecks": [
      "BD subnets defined consistently in all pods"
    ],
    "postChecks": [
      "Same gateway MAC/IP in both pods"
    ],
    "rollback": "Disable pervasive gw flag on BD",
    "actions": "Enable when {{ overlay.pervasive_gateway_enabled }}."
  },
  {
    "id": "p5-vmotion",
    "phase": 5,
    "phaseTitle": "Phase 5 \u2014 Live Workload Migration",
    "title": "Stretched BD for vMotion",
    "guiPath": "VMware \u203a VMM \u203a Attach BD",
    "apicClass": "fvBD / fvAEPg",
    "vars": [
      "vmotion_migration.stretched_bd_enabled",
      "vmotion_migration.l2_stretch_bd_name",
      "vmotion_migration.vmotion_vlan_encap"
    ],
    "preChecks": [
      "VMM domain attached in both pods"
    ],
    "postChecks": [
      "vMotion succeeds across pods",
      "COOP shows VM MAC in both pods"
    ],
    "rollback": "vMotion VMs back; shrink BD to single pod",
    "actions": "Configure {{ vmotion_migration.live_migration_policy }}."
  },
  {
    "id": "p6-l3out",
    "phase": 6,
    "phaseTitle": "Phase 6 \u2014 External L3Out",
    "title": "Transit / optimal ingress-egress L3Outs",
    "guiPath": "Tenant \u203a L3Outs",
    "apicClass": "l3extOut / l3extInstP",
    "vars": [
      "l3out_external.l3out_pod1_name",
      "l3out_external.transit_mode",
      "l3out_external.shadow_l3out_secondary_pod"
    ],
    "preChecks": [
      "External router peers in each pod"
    ],
    "postChecks": [
      "Traffic uses local L3Out when optimal",
      "Shadow L3Out idle"
    ],
    "rollback": "Remove secondary pod L3Out",
    "actions": "Enable {{ l3out_external.golf_enabled }} where required."
  },
  {
    "id": "p7-fw",
    "phase": 7,
    "phaseTitle": "Phase 7 \u2014 Network Services",
    "title": "FW active-standby per pod",
    "guiPath": "Services \u203a L4-L7 \u203a Device Clusters",
    "apicClass": "vnsLDevCtx / vnsLIf",
    "vars": [
      "l4_l7_services.fw_mode_active_standby",
      "l4_l7_services.device_cluster_pod1"
    ],
    "preChecks": [
      "Service graph template imported"
    ],
    "postChecks": [
      "HA failover within pod",
      "Traffic hairpinned correctly"
    ],
    "rollback": "Detach service graph",
    "actions": "Deploy cluster {{ l4_l7_services.device_cluster_pod1 }}."
  },
  {
    "id": "p7-pbr",
    "phase": 7,
    "phaseTitle": "Phase 7 \u2014 Network Services",
    "title": "ADC / PBR active-active stretched pods",
    "guiPath": "Services \u203a Service Graphs",
    "apicClass": "vnsAbsGraph / vnsRsCIf",
    "vars": [
      "l4_l7_services.adc_pbr_stretched_pods",
      "l4_l7_services.service_graph_template"
    ],
    "preChecks": [
      "BDs stretched",
      "PBR redirect filters defined"
    ],
    "postChecks": [
      "Symmetric PBR across pods"
    ],
    "rollback": "Disable PBR contract",
    "actions": "Apply template {{ l4_l7_services.service_graph_template }}."
  },
  {
    "id": "p8-verify",
    "phase": 8,
    "phaseTitle": "Phase 8 \u2014 Migration & Day-2",
    "title": "CLI / REST verification matrix",
    "guiPath": "Operations \u203a Troubleshooting",
    "apicClass": "\u2014",
    "vars": [
      "verification.cli_spine_ipn_ospf",
      "verification.rest_fabric_status",
      "verification.cli_spine_bgp_evpn"
    ],
    "preChecks": [
      "All prior phases marked complete"
    ],
    "postChecks": [
      "Zero critical faults",
      "EPG learns remote endpoints"
    ],
    "rollback": "Execute pod isolation runbook",
    "actions": "Run REST GET {{ verification.rest_fabric_status }}; compare to baseline."
  },
  {
    "id": "p8-migrate",
    "phase": 8,
    "phaseTitle": "Phase 8 \u2014 Migration & Day-2",
    "title": "Migration scenarios (stretched \u2192 Multi-Pod)",
    "guiPath": "\u2014",
    "apicClass": "fvTenant",
    "vars": [
      "fabric.pod_count",
      "rollback.wizard_pod_decommission_order"
    ],
    "preChecks": [
      "Config backup taken"
    ],
    "postChecks": [
      "Tenant policies consistent all pods",
      "Monitoring alerts quiet"
    ],
    "rollback": "{{ rollback.apic_config_export }} restore",
    "actions": "Follow white paper \u00a7 Migration Scenarios (stretched fabric evolution)."
  }
];
window.MPWF_PHASES = [
  {
    "id": 0,
    "title": "Pre-req & Master Vars"
  },
  {
    "id": 1,
    "title": "IPN Underlay"
  },
  {
    "id": 2,
    "title": "Spine-to-IPN & Wizard"
  },
  {
    "id": 3,
    "title": "APIC & Config Zones"
  },
  {
    "id": 4,
    "title": "Overlay Ctrl/Data"
  },
  {
    "id": 5,
    "title": "Live Migration"
  },
  {
    "id": 6,
    "title": "External L3Out"
  },
  {
    "id": 7,
    "title": "L4-L7 Services"
  },
  {
    "id": 8,
    "title": "Day-2 Verification"
  }
];
window.MPWF_FLAT_VARS = {
  "meta.suite": "cisco-aci-multipod-workflow",
  "meta.source_whitepaper": "c11-737855",
  "meta.source_url": "https://www.cisco.com/c/en/us/solutions/collateral/data-center-virtualization/application-centric-infrastructure/white-paper-c11-737855.html",
  "meta.aci_release_min": "2.0",
  "meta.schema_version": 1,
  "fabric.domain_name": "prod-mp",
  "fabric.apic_cluster_name": "apic-cluster-1",
  "fabric.pod_count": 2,
  "pods.pod1.pod_id": 1,
  "pods.pod1.pod_name": "POD1",
  "pods.pod1.tep_pool": "10.1.0.0/16",
  "pods.pod1.tep_vlan": 99,
  "pods.pod1.spine_count": 2,
  "pods.pod1.leaf_count": 4,
  "pods.pod2.pod_id": 2,
  "pods.pod2.pod_name": "POD2",
  "pods.pod2.tep_pool": "10.2.0.0/16",
  "pods.pod2.tep_vlan": 99,
  "pods.pod2.spine_count": 2,
  "pods.pod2.leaf_count": 4,
  "ipn.vrf_name": "aci-ipn-vrf",
  "ipn.vlan_spine_uplink": 4,
  "ipn.ospf_area": "0.0.0.0",
  "ipn.ospf_area_type": "backbone",
  "ipn.mtu_min": 9150,
  "ipn.control_plane_mtu_aci_22plus": 9000,
  "ipn.pim_mode": "bidir",
  "ipn.gipo_multicast_range": "225.0.0.0/15",
  "ipn.gipo_rp_primary": "225.0.0.1",
  "ipn.gipo_rp_phantom_secondary": "225.0.0.2",
  "ipn.arp_glean_mcast_group": "239.255.255.240",
  "ipn.dhcp_relay_enabled": true,
  "ipn.qos_policy_plane_dscp": "EF",
  "ipn.qos_control_plane_dscp": "CS4",
  "ipn.qos_data_plane_dscp": "AF11",
  "ipn.spine_subinterface_encap_vlan": 4,
  "ipn.devices.ipn1.hostname": "IPN1",
  "ipn.devices.ipn1.loopback0": "10.255.1.1/32",
  "ipn.devices.ipn1.pod1_spine_link": "10.240.1.0/30",
  "ipn.devices.ipn1.pod2_spine_link": "10.240.2.0/30",
  "ipn.devices.ipn2.hostname": "IPN2",
  "ipn.devices.ipn2.loopback0": "10.255.1.2/32",
  "ipn.devices.ipn2.pod1_spine_link": "10.240.1.4/30",
  "ipn.devices.ipn2.pod2_spine_link": "10.240.2.4/30",
  "spine_ipn_links.pod1_spine1_ipn1": "{{ ipn.devices.ipn1.pod1_spine_link }}",
  "spine_ipn_links.pod1_spine2_ipn2": "{{ ipn.devices.ipn2.pod1_spine_link }}",
  "spine_ipn_links.pod2_spine1_ipn1": "{{ ipn.devices.ipn1.pod2_spine_link }}",
  "spine_ipn_links.pod2_spine2_ipn2": "{{ ipn.devices.ipn2.pod2_spine_link }}",
  "overlay.mpbgp_asn": 65123,
  "overlay.evpn_af": "l2vpn-evpn",
  "overlay.route_reflector_policy": "spine-per-pod",
  "overlay.coop_mode": "per-pod-instance",
  "overlay.data_plane_tep_role": "leaf-spine-vxlan",
  "overlay.control_plane_tep_role": "spine-loopback-vtep",
  "overlay.pervasive_gateway_enabled": true,
  "overlay.isis_metric_ipn_preference": 10,
  "apic_cluster.node1_pod": 1,
  "apic_cluster.node2_pod": 1,
  "apic_cluster.node3_pod": 2,
  "apic_cluster.node4_pod": 2,
  "apic_cluster.node5_pod": 2,
  "apic_cluster.management_epg": "infra/MgmtEPG",
  "apic_cluster.ext_mgmt_l3out": "infra-mgmt-l3out",
  "config_zones.zone_pod1_name": "zone-pod1",
  "config_zones.zone_pod2_name": "zone-pod2",
  "config_zones.restricted_objects": [
    "fabricNode",
    "eqptFabricPol"
  ],
  "multicast_gipo.range": "225.0.0.0/15",
  "multicast_gipo.rp_pod1_range": "225.0.0.0/17",
  "multicast_gipo.rp_pod2_range": "225.0.128.0/17",
  "multicast_gipo.bidir_rpf_override": true,
  "l3out_external.transit_mode": "optimal-ingress-egress",
  "l3out_external.golf_enabled": true,
  "l3out_external.l3out_pod1_name": "L3OUT-POD1-TRANSIT",
  "l3out_external.l3out_pod2_name": "L3OUT-POD2-TRANSIT",
  "l3out_external.shadow_l3out_secondary_pod": true,
  "l3out_external.vrf_leak_for_shared_services": true,
  "l4_l7_services.fw_mode_active_standby": true,
  "l4_l7_services.fw_mode_active_active_multipod": true,
  "l4_l7_services.adc_pbr_stretched_pods": true,
  "l4_l7_services.service_graph_template": "svc-fw-adc-aapod",
  "l4_l7_services.device_cluster_pod1": "FW-CLUSTER-P1",
  "l4_l7_services.device_cluster_pod2": "FW-CLUSTER-P2",
  "vmotion_migration.stretched_bd_enabled": true,
  "vmotion_migration.l2_stretch_bd_name": "BD-vMotion-Stretch",
  "vmotion_migration.epg_name": "EPG-vMotion",
  "vmotion_migration.vmotion_vlan_encap": "vlan-1500",
  "vmotion_migration.live_migration_policy": "allow-cross-pod",
  "vmotion_migration.proxy_arp_on_stretched_bd": true,
  "verification.cli_spine_ipn_ospf": "show ip ospf neighbor vrf overlay-1",
  "verification.cli_spine_bgp_evpn": "show bgp l2vpn evpn summary",
  "verification.cli_coop_db": "show coop endpoint",
  "verification.cli_igmp_gipo": "show ip igmp groups vrf overlay-1",
  "verification.rest_fabric_status": "/api/node/class/fabricPod.json",
  "rollback.ipn_snapshot_dir": "/var/backup/ipn-pre-multipod",
  "rollback.apic_config_export": "configBackup",
  "rollback.wizard_pod_decommission_order": "reverse-pod-id"
};
