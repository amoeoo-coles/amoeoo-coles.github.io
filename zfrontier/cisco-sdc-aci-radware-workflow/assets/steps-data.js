window.SDC_STEPS = [
  {
    "id": "p0-scope",
    "phase": 0,
    "order": 1,
    "title": "Confirm SAFE PIN and business flows",
    "guiPath": "SAFE / CVD scope",
    "vars": [
      "safe.pin_name",
      "safe.business_flow_focus",
      "safe.use_case_payment_pci"
    ],
    "intent": "Map north-south PCI and VPN flows to security capabilities.",
    "preChecks": "Stakeholders agree on in-scope platforms (ACI, FTD, Radware ADC).",
    "postChecks": "Business flow diagram signed off."
  },
  {
    "id": "p0-attack",
    "phase": 0,
    "order": 2,
    "title": "Document attack surface",
    "guiPath": "SAFE attack surface matrix",
    "vars": [
      "safe.attack_surface_categories",
      "safe.pillars"
    ],
    "intent": "Tie rogue/infection/breach threats to firewall, IPS, WAF, TLS offload.",
    "preChecks": "Threat workshop complete.",
    "postChecks": "Attack surface table stored with master vars."
  },
  {
    "id": "p0-mvars",
    "phase": 0,
    "order": 3,
    "title": "Freeze master variables",
    "guiPath": "zFrontier master-vars.yaml",
    "vars": [
      "meta.guide_id",
      "tenant.name",
      "vrf.name"
    ],
    "intent": "Single source of truth for all workflow steps.",
    "preChecks": "Lab IP plan reviewed.",
    "postChecks": "master-vars.yaml/json committed; no ad-hoc literals in runbooks."
  },
  {
    "id": "p1-tenant",
    "phase": 1,
    "order": 4,
    "title": "Create tenant and VRF",
    "guiPath": "Tenants > {{ tenant.name }}",
    "vars": [
      "tenant.name",
      "vrf.name"
    ],
    "intent": "Logical routing context for all BDs.",
    "preChecks": "Fabric without faults; DNS/NTP baseline.",
    "postChecks": "fvTenant + fvCtx present."
  },
  {
    "id": "p1-bd",
    "phase": 1,
    "order": 5,
    "title": "Create bridge domains",
    "guiPath": "Tenants > {{ tenant.name }} > L3 Domains",
    "vars": [
      "bridge_domains.alt_ext.name",
      "bridge_domains.ftd_data.name",
      "bridge_domains.web_srv.name"
    ],
    "intent": "L3 gateways on each BD; no L3Out association on internal BDs.",
    "preChecks": "VRF {{ vrf.name }} exists.",
    "postChecks": "Alt-Ext, Alt-Int, FTD-Data, Web-Srv BDs with subnets."
  },
  {
    "id": "p1-epg",
    "phase": 1,
    "order": 6,
    "title": "Application profile & EPGs",
    "guiPath": "Tenants > {{ tenant.name }} > Application Profiles",
    "vars": [
      "application_profile.name",
      "epgs.web_srv.name"
    ],
    "intent": "EPGs map to BDs; FTD uses PBR only (no EPG).",
    "preChecks": "BDs configured.",
    "postChecks": "Web-Services AP with Alt-Ext, Alt-Int, Web-Srv EPGs."
  },
  {
    "id": "p2-l3out",
    "phase": 2,
    "order": 7,
    "title": "L3Out Main and Alteon OSPF",
    "guiPath": "Tenants > {{ tenant.name }} > L3Outs",
    "vars": [
      "l3out.main.name",
      "l3out.alteon.name",
      "l3out.main.svi_vlan"
    ],
    "intent": "ABR between OSPF area 0 (core) and stub area 1 (ADC).",
    "preChecks": "Physical SVI VLANs on leaves.",
    "postChecks": "OSPF neighbors up; route control import/export set."
  },
  {
    "id": "p2-routes",
    "phase": 2,
    "order": 8,
    "title": "VIP import/export on L3Outs",
    "guiPath": "L3Out route profiles",
    "vars": [
      "l3out.main.export_vip",
      "l3out.alteon.import_alt_ext_vip"
    ],
    "intent": "Advertise VIPs; filter default on Alteon L3Out.",
    "preChecks": "L3Outs deployed.",
    "postChecks": "VIP routes in APIC routing table."
  },
  {
    "id": "p2-pbr-dev",
    "phase": 2,
    "order": 9,
    "title": "PBR redirect destinations",
    "guiPath": "Policies > L4-L7 > Redirect Health Groups",
    "vars": [
      "pbr.alt_ext.ip",
      "pbr.ftd_cluster.ip",
      "pbr.alt_int.ip"
    ],
    "intent": "MAC+IP targets for symmetric PBR.",
    "preChecks": "Device L2 connected.",
    "postChecks": "Alt-Ext, Alt-Int, FTD-Cluster PBR objects created."
  },
  {
    "id": "p2-ftd-dp",
    "phase": 2,
    "order": 10,
    "title": "Unmanaged FTD device package",
    "guiPath": "Policies > L4-L7 > Device Cluster",
    "vars": [
      "device_packages.firewall.name",
      "device_packages.firewall.encap_vlan"
    ],
    "intent": "Physical one-arm firewall; unmanaged (no device package manager).",
    "preChecks": "Leaf ports to FTD cabled.",
    "postChecks": "Firewall device package + cluster interface vlan-{{ ftd.data_interface_vlan }}."
  },
  {
    "id": "p2-fmc",
    "phase": 2,
    "order": 11,
    "title": "FMC policies (IPS, file, identity, AC)",
    "guiPath": "FMC > Policies",
    "vars": [
      "fmc.access_policy",
      "fmc.intrusion_policy",
      "fmc.file_policy"
    ],
    "intent": "Default deny; allow rules for clerk and field engineer personas.",
    "preChecks": "FTD registered to FMC.",
    "postChecks": "Policies saved; deploy pending until Phase 6."
  },
  {
    "id": "p3-alt-ext-l2",
    "phase": 3,
    "order": 12,
    "title": "ALT-Ext LACP and VLANs",
    "guiPath": "Radware > Layer 2",
    "vars": [
      "radware.alt_ext.outside_vlan",
      "radware.lacp_admin_key_outside"
    ],
    "intent": "Two-arm ADC facing fabric.",
    "preChecks": "Ports to ACI leaf up.",
    "postChecks": "VLANs 1193/1194 on member ports."
  },
  {
    "id": "p3-alt-ext-l3",
    "phase": 3,
    "order": 13,
    "title": "ALT-Ext VIP, SSL, OSPF",
    "guiPath": "Radware > Layer 3 / AD",
    "vars": [
      "radware.alt_ext.vip",
      "radware.alt_ext.outside_ip"
    ],
    "intent": "Publish VIP {{ radware.alt_ext.vip }}; SSL offload cert.",
    "preChecks": "BD Alt-Ext gateway reachable.",
    "postChecks": "OSPF host route for VIP."
  },
  {
    "id": "p3-alt-ext-waf",
    "phase": 3,
    "order": 14,
    "title": "AppWall+ on ALT-Ext",
    "guiPath": "Radware > Security > AppWall",
    "vars": [
      "radware.alt_ext.waf_app_id",
      "radware.alt_ext.waf_mode"
    ],
    "intent": "Inline WAF on external VIP.",
    "preChecks": "AppWall licensed; cores allocated.",
    "postChecks": "Payment_ID bound to virtual service."
  },
  {
    "id": "p3-alt-int",
    "phase": 3,
    "order": 15,
    "title": "ALT-Int re-encrypt & server pool",
    "guiPath": "Radware > Server Groups",
    "vars": [
      "radware.alt_int.vip",
      "radware.alt_int.server_group"
    ],
    "intent": "HTTPS to Web-Srv EPG; health check HTTP.",
    "preChecks": "ALT-Int L2/L3 complete.",
    "postChecks": "WebSrv group monitoring real servers."
  },
  {
    "id": "p4-adc-dp",
    "phase": 4,
    "order": 16,
    "title": "Outside/Inside ADC device packages",
    "guiPath": "Policies > L4-L7",
    "vars": [
      "device_packages.outside_lb.name",
      "device_packages.inside_lb.name"
    ],
    "intent": "Unmanaged two-arm ADC packages.",
    "preChecks": "PBR and physical cabling done.",
    "postChecks": "Outside-LB and Inside-LB packages."
  },
  {
    "id": "p4-sgt",
    "phase": 4,
    "order": 17,
    "title": "Service graph template Services",
    "guiPath": "Policies > L4-L7 > Service Graph",
    "vars": [
      "service_graph.template_name",
      "service_graph.node_order"
    ],
    "intent": "Alt-Ext \u2192 FTD \u2192 Alt-Int with route redirect.",
    "preChecks": "All device packages exist.",
    "postChecks": "Template Services saved."
  },
  {
    "id": "p4-deploy",
    "phase": 4,
    "order": 18,
    "title": "Deploy graph on Ext-to-WebSrv",
    "guiPath": "Tenants > Contracts > Service Graph",
    "vars": [
      "service_graph.contract_name",
      "service_graph.consumer",
      "contracts_filters.contract"
    ],
    "intent": "Consumer ExternalNet; provider Web-Srv BD.",
    "preChecks": "Contract Ext-to-WebSrv exists.",
    "postChecks": "Service graph deployed; PBR true on all nodes."
  },
  {
    "id": "p4-hc",
    "phase": 4,
    "order": 19,
    "title": "Health check direct connect (C4)",
    "guiPath": "Service graph policy tuning",
    "vars": [
      "service_graph.health_check_direct_connect_c4"
    ],
    "intent": "Permit Alt-Int \u2192 server health checks.",
    "preChecks": "Graph deployed.",
    "postChecks": "C4 Direct Connect = True for health path."
  },
  {
    "id": "p5-flow-payment",
    "phase": 5,
    "order": 20,
    "title": "Use case 1: PCI payment flow",
    "guiPath": "End-to-end trace",
    "vars": [
      "safe.use_case_payment_pci",
      "radware.alt_ext.vip"
    ],
    "intent": "L3Out \u2192 ALT-Ext WAF/SSLi \u2192 FTD \u2192 ALT-Int SSL \u2192 HyperFlex.",
    "preChecks": "All policies deployed.",
    "postChecks": "Transaction succeeds; hits visible on FMC and AppWall."
  },
  {
    "id": "p5-flow-vpn",
    "phase": 5,
    "order": 21,
    "title": "Use case 2: VPN work order",
    "guiPath": "Edge \u2192 Core \u2192 same service chain",
    "vars": [
      "safe.use_case_remote_workorder",
      "fmc.rule_field_engineer"
    ],
    "intent": "Internet VPN lands core; same sandwich path.",
    "preChecks": "VPN pool and FTD rule present.",
    "postChecks": "Work order app reachable for engineer group."
  },
  {
    "id": "p6-ha",
    "phase": 6,
    "order": 22,
    "title": "FTD cluster failover test",
    "guiPath": "FMC > Devices > HA",
    "vars": [
      "ftd.cluster_name",
      "ftd.ha_mode"
    ],
    "intent": "Verify stateful failover without asymmetric PBR.",
    "preChecks": "Cluster in sync.",
    "postChecks": "Failover < design RTO; sessions recovered or re-established."
  },
  {
    "id": "p6-routes",
    "phase": 6,
    "order": 23,
    "title": "OSPF & PBR day-2 check",
    "guiPath": "APIC CLI / Radware Monitoring",
    "vars": [
      "pbr.symmetric_return",
      "logging_telemetry.sla_tracking"
    ],
    "intent": "VIP remains via OSPF; PBR counters increment.",
    "preChecks": "Production change window.",
    "postChecks": "show ip route ospf; PBR hit counts balanced."
  },
  {
    "id": "p6-fmc-deploy",
    "phase": 6,
    "order": 24,
    "title": "FMC deploy & logging",
    "guiPath": "FMC Deploy + FTD troubleshooting",
    "vars": [
      "fmc.access_policy",
      "logging_telemetry.fmc_syslog"
    ],
    "intent": "Push policies; enable syslog to SIEM.",
    "preChecks": "Pending deploy queue empty.",
    "postChecks": "Deploy success; events in FMC."
  },
  {
    "id": "p6-tests",
    "phase": 6,
    "order": 25,
    "title": "Design-guide validation battery",
    "guiPath": "Validation Testing section",
    "vars": [
      "validation.test_identity",
      "validation.test_waf"
    ],
    "intent": "Run four published test cases.",
    "preChecks": "Test users in AD realm.",
    "postChecks": "All four test cases pass or documented exceptions."
  }
];
