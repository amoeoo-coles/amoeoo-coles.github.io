/* Pod 1 (LTRDCN-2143) workflow steps — bottom-up, aligned with /aci-gui/ and demo-guide NaC. */
window.TW_STEPS = [
  /* —— Access policies (physical), bottom-up —— */
  {
    id: "vlan-static",
    track: "access",
    layer: "① VLAN Pools",
    order: 1,
    title: "aci_p01_static_vlanpool",
    dialog: "Create VLAN Pool",
    guiPath: "Fabric › Access Policies › Pools › VLAN › Create VLAN Pool",
    apicClass: "fvnsVlanInstP / fvnsEncapBlk",
    guiRef: "/aci-gui/create-vlan-pool/",
    template: "vlanPool",
    fields: [
      { id: "name", label: "Name", type: "text", required: true, preset: "aci_p01_static_vlanpool" },
      { id: "allocation", label: "Allocation Mode", type: "segment", required: true, preset: "static", options: [{ v: "static", l: "Static Allocation" }, { v: "dynamic", l: "Dynamic Allocation" }] },
      { id: "from", label: "Range from", type: "number", required: true, preset: "100", min: 1, max: 4094 },
      { id: "to", label: "Range to", type: "number", required: true, preset: "149", min: 1, max: 4094 },
      { id: "role", label: "Range role", type: "select", preset: "external", options: ["external", "internal"] }
    ]
  },
  {
    id: "vlan-dynamic",
    track: "access",
    layer: "① VLAN Pools",
    order: 2,
    title: "aci_p01_dynamic_vlanpool",
    dialog: "Create VLAN Pool",
    guiPath: "Fabric › Access Policies › Pools › VLAN › Create VLAN Pool",
    apicClass: "fvnsVlanInstP / fvnsEncapBlk",
    guiRef: "/aci-gui/create-vlan-pool/",
    template: "vlanPool",
    fields: [
      { id: "name", label: "Name", type: "text", required: true, preset: "aci_p01_dynamic_vlanpool" },
      { id: "allocation", label: "Allocation Mode", type: "segment", required: true, preset: "dynamic", options: [{ v: "dynamic", l: "Dynamic Allocation" }, { v: "static", l: "Static Allocation" }] },
      { id: "from", label: "Range from", type: "number", required: true, preset: "150", min: 1, max: 4094 },
      { id: "to", label: "Range to", type: "number", required: true, preset: "199", min: 1, max: 4094 },
      { id: "role", label: "Range role", type: "select", preset: "external", options: ["external", "internal"] }
    ]
  },
  {
    id: "physdom",
    track: "access",
    layer: "② Domains",
    order: 3,
    title: "aci_p01_physdom",
    dialog: "Create Physical Domain",
    guiPath: "Fabric › Access Policies › Physical and External Domains › Physical Domains",
    apicClass: "physDomP / infraRsVlanNs",
    guiRef: "/aci-gui/create-physical-domain/",
    template: "physDom",
    fields: [
      { id: "name", label: "Name", type: "text", required: true, preset: "aci_p01_physdom" },
      { id: "vlan_pool", label: "VLAN Pool", type: "select", required: true, preset: "aci_p01_static_vlanpool", options: ["aci_p01_static_vlanpool"] }
    ]
  },
  {
    id: "extrtdom",
    track: "access",
    layer: "② Domains",
    order: 4,
    title: "aci_p01_extrtdom (L3)",
    dialog: "Create External Routed Domain",
    guiPath: "Fabric › Access Policies › Physical and External Domains › External Routed Domains",
    apicClass: "l3extDomP",
    guiRef: "/aci-gui/create-physical-domain/",
    note: "Routed (L3) domain for L3Out attachment. VLAN pool is not used on this path (L2Out not in this module).",
    template: "l3Dom",
    fields: [
      { id: "name", label: "Name", type: "text", required: true, preset: "aci_p01_extrtdom" }
    ]
  },
  {
    id: "vmm-dom",
    track: "access",
    layer: "② Domains",
    order: 5,
    title: "aci_p01_dc3_vds (VMM)",
    dialog: "Create VMM Domain",
    guiPath: "Fabric › Access Policies › Virtual Networking › VMware › Create VMM Domain",
    apicClass: "vmmDomP",
    guiRef: "/aci-gui/create-vmm-domain/",
    template: "vmmDom",
    fields: [
      { id: "name", label: "Name", type: "text", required: true, preset: "aci_p01_dc3_vds" },
      { id: "vlan_pool", label: "VLAN Pool", type: "select", required: true, preset: "aci_p01_dynamic_vlanpool", options: ["aci_p01_dynamic_vlanpool"] },
      { id: "aaep", label: "Attachable Entity Profile", type: "select", required: true, preset: "aci_p01_vmm_aep", options: ["aci_p01_vmm_aep"] },
      { id: "datacenter", label: "vCenter datacenter", type: "text", preset: "dc_pod01" }
    ]
  },
  {
    id: "aaep-l2",
    track: "access",
    layer: "③ AAEPs",
    order: 6,
    title: "aci_p01_l2_aep",
    dialog: "Create Attachable Access Entity Profile",
    guiPath: "Fabric › Access Policies › Policies › Attachable Access Entity Profiles",
    apicClass: "infraAttEntityP / infraRsDomP",
    guiRef: "/aci-gui/create-access-policies/",
    template: "aaep",
    fields: [
      { id: "name", label: "Name", type: "text", required: true, preset: "aci_p01_l2_aep" },
      { id: "domains", label: "Physical domains", type: "text", required: true, preset: "aci_p01_physdom", hint: "Comma-separated" }
    ]
  },
  {
    id: "aaep-l3",
    track: "access",
    layer: "③ AAEPs",
    order: 7,
    title: "aci_p01_l3_aep",
    dialog: "Create Attachable Access Entity Profile",
    guiPath: "Fabric › Access Policies › Policies › Attachable Access Entity Profiles",
    apicClass: "infraAttEntityP / infraRsDomP",
    guiRef: "/aci-gui/create-access-policies/",
    template: "aaepL3",
    fields: [
      { id: "name", label: "Name", type: "text", required: true, preset: "aci_p01_l3_aep" },
      { id: "domains", label: "Routed domains", type: "text", required: true, preset: "aci_p01_extrtdom", hint: "Comma-separated" }
    ]
  },
  {
    id: "aaep-vmm",
    track: "access",
    layer: "③ AAEPs",
    order: 8,
    title: "aci_p01_vmm_aep",
    dialog: "Create Attachable Access Entity Profile",
    guiPath: "Fabric › Access Policies › Policies › Attachable Access Entity Profiles",
    apicClass: "infraAttEntityP / infraRsDomP",
    guiRef: "/aci-gui/create-access-policies/",
    template: "aaepVmm",
    fields: [
      { id: "name", label: "Name", type: "text", required: true, preset: "aci_p01_vmm_aep" },
      { id: "vmm", label: "VMM domain", type: "text", required: true, preset: "aci_p01_dc3_vds" }
    ]
  },
  {
    id: "ipg-access",
    track: "access",
    layer: "④ Interface policy groups",
    order: 9,
    title: "aci_p01_intpolg_access",
    dialog: "Create Leaf Access Port Policy Group",
    guiPath: "Fabric › Access Policies › Interfaces › Leaf Interfaces › Policy Groups › Leaf Access Port",
    apicClass: "infraAccPortGrp",
    guiRef: "/aci-gui/create-access-interface-policy-group/",
    template: "ipgAccess",
    fields: [
      { id: "name", label: "Name", type: "text", required: true, preset: "aci_p01_intpolg_access" },
      { id: "aaep", label: "Attached Entity Profile", type: "select", required: true, preset: "aci_p01_l3_aep", options: ["aci_p01_l3_aep", "aci_p01_l2_aep", "aci_p01_vmm_aep"] },
      { id: "link", label: "Link Level Policy", type: "select", preset: "aci_lab_10G", options: ["aci_lab_10G"] },
      { id: "cdp", label: "CDP Policy", type: "select", preset: "aci_lab_cdp", options: ["aci_lab_cdp"] },
      { id: "lldp", label: "LLDP Policy", type: "select", preset: "aci_lab_lldp", options: ["aci_lab_lldp"] },
      { id: "mcp", label: "MCP Policy", type: "select", preset: "aci_lab_mcp", options: ["aci_lab_mcp"] },
      { id: "l2", label: "L2 Interface Policy", type: "select", preset: "aci_lab_l2global", options: ["aci_lab_l2global"] }
    ]
  },
  {
    id: "ipg-pc",
    track: "access",
    layer: "④ Interface policy groups",
    order: 10,
    title: "aci_p01_intpolg_pc",
    dialog: "Create PC Interface Policy Group",
    guiPath: "Fabric › Access Policies › Interfaces › Leaf Interfaces › Policy Groups › PC Interface",
    apicClass: "infraAccBndlGrp",
    guiRef: "/aci-gui/create-pc-interface-policy-group/",
    template: "ipgPc",
    fields: [
      { id: "name", label: "Name", type: "text", required: true, preset: "aci_p01_intpolg_pc" },
      { id: "aaep", label: "Attached Entity Profile", type: "select", required: true, preset: "aci_p01_l2_aep", options: ["aci_p01_l2_aep"] },
      { id: "lacp", label: "Port Channel (LACP)", type: "select", preset: "aci_lab_lacp", options: ["aci_lab_lacp"] },
      { id: "link", label: "Link Level Policy", type: "select", preset: "aci_lab_10G", options: ["aci_lab_10G"] },
      { id: "cdp", label: "CDP Policy", type: "select", preset: "aci_lab_cdp", options: ["aci_lab_cdp"] },
      { id: "lldp", label: "LLDP Policy", type: "select", preset: "aci_lab_lldp", options: ["aci_lab_lldp"] },
      { id: "l2", label: "L2 Interface Policy", type: "select", preset: "aci_lab_l2global", options: ["aci_lab_l2global"] }
    ]
  },
  {
    id: "ipg-vpc",
    track: "access",
    layer: "④ Interface policy groups",
    order: 11,
    title: "aci_p01_intpolg_vpc",
    dialog: "Create vPC Interface Policy Group",
    guiPath: "Fabric › Access Policies › Interfaces › Leaf Interfaces › Policy Groups › vPC",
    apicClass: "infraAccBndlGrp (lagT=node)",
    guiRef: "/aci-gui/interface-wizard-vpc/",
    template: "ipgVpc",
    fields: [
      { id: "name", label: "Name", type: "text", required: true, preset: "aci_p01_intpolg_vpc" },
      { id: "aaep", label: "Attached Entity Profile", type: "select", required: true, preset: "aci_p01_vmm_aep", options: ["aci_p01_vmm_aep"] },
      { id: "lacp", label: "Port Channel (LACP)", type: "select", preset: "aci_lab_lacp", options: ["aci_lab_lacp"] }
    ]
  },
  {
    id: "intf-policies-ref",
    track: "access",
    layer: "④ Pre-existing policies",
    order: 12,
    title: "Interface policies (pre-built)",
    dialog: "Reference — Fabric policies",
    guiPath: "Fabric › Access Policies › Policies",
    apicClass: "infraHIfPol / infraCdpIfPol / …",
    guiRef: "/aci-gui/interface-policies/",
    readOnly: true,
    note: "STP is not in this module. Pod 1 reuses aci_lab_10G, aci_lab_cdp, aci_lab_lldp, aci_lab_lacp, aci_lab_mcp, aci_lab_l2global.",
    template: "readonly",
    fields: [
      { id: "policies", label: "Policies in use", type: "textarea", preset: "aci_lab_10G, aci_lab_cdp, aci_lab_lldp, aci_lab_lacp, aci_lab_mcp, aci_lab_l2global", readonly: true }
    ]
  },
  {
    id: "wiz-leaf203",
    track: "access",
    layer: "⑤ Interface + switch profiles",
    order: 13,
    title: "leaf203 eth1/1",
    dialog: "Interface Wizard — Access",
    guiPath: "Fabric › Access Policies › Interface Configuration",
    apicClass: "infraNodeP / infraAccPortP",
    guiRef: "/aci-gui/create-access-interface-policy-group/",
    template: "intfWizard",
    fields: [
      { id: "switch", label: "Leaf ID", type: "text", required: true, preset: "203" },
      { id: "ports", label: "Ports", type: "text", required: true, preset: "1/1" },
      { id: "policy_group", label: "Policy group", type: "select", required: true, preset: "aci_p01_intpolg_access", options: ["aci_p01_intpolg_access"] },
      { id: "intprof", label: "Interface profile", type: "text", preset: "leaf203_access_intprof" }
    ]
  },
  {
    id: "wiz-leaf205",
    track: "access",
    layer: "⑤ Interface + switch profiles",
    order: 14,
    title: "leaf205 eth1/1–2",
    dialog: "Interface Wizard — PC",
    guiPath: "Fabric › Access Policies › Interface Configuration",
    apicClass: "infraNodeP / infraAccPortP",
    guiRef: "/aci-gui/create-pc-interface-policy-group/",
    template: "intfWizard",
    fields: [
      { id: "switch", label: "Leaf ID", type: "text", required: true, preset: "205" },
      { id: "ports", label: "Ports", type: "text", required: true, preset: "1/1-2" },
      { id: "policy_group", label: "Policy group", type: "select", required: true, preset: "aci_p01_intpolg_pc", options: ["aci_p01_intpolg_pc"] },
      { id: "intprof", label: "Interface profile", type: "text", preset: "leaf205_pc_intprof" }
    ]
  },
  {
    id: "wiz-vpc207",
    track: "access",
    layer: "⑤ Interface + switch profiles",
    order: 15,
    title: "VPC leaves 207–208 eth1/1",
    dialog: "Interface Wizard for vPC",
    guiPath: "Fabric › Access Policies › Interface Configuration",
    apicClass: "infraNodeP / infraAccPortP",
    guiRef: "/aci-gui/interface-wizard-vpc/",
    template: "intfWizard",
    fields: [
      { id: "switch", label: "Leaf IDs", type: "text", required: true, preset: "207-208" },
      { id: "ports", label: "Ports", type: "text", required: true, preset: "1/1" },
      { id: "policy_group", label: "Policy group", type: "select", required: true, preset: "aci_p01_intpolg_vpc", options: ["aci_p01_intpolg_vpc"] },
      { id: "intprof", label: "Interface profile", type: "text", preset: "vpc_207_208_intprof" }
    ]
  },
  /* —— Tenant policies (logical), bottom-up —— */
  {
    id: "tenant-p01",
    track: "tenant",
    layer: "① Tenant + VRF",
    order: 16,
    title: "aci_p01_tenant + aci_p01_vrf",
    dialog: "Create Tenant",
    guiPath: "Tenants › Add Tenant",
    apicClass: "fvTenant / fvCtx",
    guiRef: "/aci-gui/create-tenant/",
    template: "tenant",
    fields: [
      { id: "tenant", label: "Name", type: "text", required: true, preset: "aci_p01_tenant" },
      { id: "vrf", label: "VRF Name", type: "text", required: true, preset: "aci_p01_vrf" },
      { id: "goto", label: "Take me to tenant on finish", type: "checkbox", preset: true }
    ]
  },
  {
    id: "tenant-k8s-vrf",
    track: "tenant",
    layer: "① Tenant + VRF",
    order: 17,
    title: "Shared k8s_vrf (mgmt)",
    dialog: "Reference",
    guiPath: "Tenants › mgmt / shared VRF",
    apicClass: "fvCtx",
    guiRef: "/aci-gui/create-vrf/",
    readOnly: true,
    note: "Mgmt BD uses shared k8s_vrf — pre-provisioned; not recreated in Pod 1 lab steps.",
    template: "readonly",
    fields: [{ id: "vrf", label: "VRF for mgmt BD", type: "text", preset: "k8s_vrf", readonly: true }]
  },
  {
    id: "tenant-msite",
    track: "tenant",
    layer: "① Tenant + VRF",
    order: 18,
    title: "msite_p01_tenant (NDO)",
    dialog: "Create Tenant",
    guiPath: "Tenants › Multi-Site",
    apicClass: "fvTenant / fvCtx",
    guiRef: "/aci-gui/create-tenant/",
    note: "NDO tenant spanning DC1 + DC3.",
    template: "tenant",
    fields: [
      { id: "tenant", label: "Name", type: "text", required: true, preset: "msite_p01_tenant" },
      { id: "vrf", label: "VRF Name", type: "text", required: true, preset: "msite_p01_vrf" }
    ]
  },
  {
    id: "filter",
    track: "tenant",
    layer: "② Filters / contracts",
    order: 19,
    title: "aci_p01_fil",
    dialog: "Create Filter",
    guiPath: "Tenants › aci_p01_tenant › Security Policies › Filters",
    apicClass: "vzFilter / vzEntry",
    guiRef: "/aci-gui/create-filter/",
    template: "filter",
    fields: [
      { id: "name", label: "Filter name", type: "text", required: true, preset: "aci_p01_fil" },
      { id: "entries", label: "Entries", type: "text", preset: "icmp, ssh (tcp/22)" }
    ]
  },
  {
    id: "contract",
    track: "tenant",
    layer: "② Filters / contracts",
    order: 20,
    title: "aci_p01_sub → aci_p01_con",
    dialog: "Create Contract",
    guiPath: "Tenants › aci_p01_tenant › Security Policies › Contracts",
    apicClass: "vzBrCP / vzSubj",
    guiRef: "/aci-gui/create-contract/",
    template: "contract",
    fields: [
      { id: "contract", label: "Contract", type: "text", required: true, preset: "aci_p01_con" },
      { id: "subject", label: "Subject", type: "text", required: true, preset: "aci_p01_sub" },
      { id: "filter", label: "Filter", type: "text", required: true, preset: "aci_p01_fil" }
    ]
  },
  {
    id: "contracts-common",
    track: "tenant",
    layer: "② Pre-existing",
    order: 21,
    title: "common contracts",
    dialog: "Reference",
    guiPath: "Tenants › common",
    apicClass: "vzBrCP",
    guiRef: "/aci-gui/contracts-between-tenants/",
    readOnly: true,
    template: "readonly",
    fields: [
      { id: "c1", label: "Web contract", type: "text", preset: "common/web-ltraci-2143", readonly: true },
      { id: "c2", label: "Mgmt contract", type: "text", preset: "common/mgmt-ltraci-2143", readonly: true }
    ]
  },
  {
    id: "l3out",
    track: "tenant",
    layer: "② L3Out",
    order: 22,
    title: "aci_p01_L3out (OSPF)",
    dialog: "Create L3Out",
    guiPath: "Tenants › aci_p01_tenant › Networking › L3Outs",
    apicClass: "l3extOut / ospfIfPol",
    guiRef: "/aci-gui/create-l3out/",
    note: "OSPF area 0.0.0.1 on leaf 203 eth1/1. BGP not in this module.",
    template: "l3out",
    fields: [
      { id: "name", label: "Name", type: "text", required: true, preset: "aci_p01_L3out" },
      { id: "vrf", label: "VRF", type: "text", required: true, preset: "aci_p01_vrf" },
      { id: "l3dom", label: "L3 Domain", type: "text", required: true, preset: "aci_p01_extrtdom" },
      { id: "ospf_area", label: "OSPF Area ID", type: "text", preset: "0.0.0.1" },
      { id: "node", label: "Leaf / interface", type: "text", preset: "203 eth1/1" }
    ]
  },
  {
    id: "bd-web",
    track: "tenant",
    layer: "③ Bridge domains",
    order: 23,
    title: "Web BD + subnet",
    dialog: "Create Bridge Domain",
    guiPath: "Tenants › aci_p01_tenant › Networking › Bridge Domains",
    apicClass: "fvBD / fvSubnet",
    guiRef: "/aci-gui/create-bridge-domain/",
    template: "bd",
    fields: [
      { id: "name", label: "BD name", type: "text", required: true, preset: "aci_p01_bd_web" },
      { id: "vrf", label: "VRF", type: "text", preset: "aci_p01_vrf" },
      { id: "subnet", label: "Subnet", type: "text", preset: "198.51.100.1/29" },
      { id: "l3out", label: "Associated L3Out", type: "text", preset: "aci_p01_L3out" }
    ]
  },
  {
    id: "bd-app",
    track: "tenant",
    layer: "③ Bridge domains",
    order: 24,
    title: "App BD + subnet",
    dialog: "Create Bridge Domain",
    guiPath: "Tenants › aci_p01_tenant › Networking › Bridge Domains",
    apicClass: "fvBD / fvSubnet",
    guiRef: "/aci-gui/create-bridge-domain/",
    template: "bd",
    fields: [
      { id: "name", label: "BD name", type: "text", required: true, preset: "aci_p01_bd_app" },
      { id: "vrf", label: "VRF", type: "text", preset: "aci_p01_vrf" },
      { id: "subnet", label: "Subnet", type: "text", preset: "203.0.113.1/24" }
    ]
  },
  {
    id: "bd-mgmt",
    track: "tenant",
    layer: "③ Bridge domains",
    order: 25,
    title: "Mgmt BD + subnet",
    dialog: "Create Bridge Domain",
    guiPath: "Tenants › aci_p01_tenant › Networking › Bridge Domains",
    apicClass: "fvBD / fvSubnet",
    guiRef: "/aci-gui/create-mgmt-bridge-domain/",
    template: "bd",
    fields: [
      { id: "name", label: "BD name", type: "text", required: true, preset: "aci_p01_bd_mgmt" },
      { id: "vrf", label: "VRF", type: "text", preset: "k8s_vrf" },
      { id: "subnet", label: "Subnet", type: "text", preset: "198.51.100.1/29" }
    ]
  },
  {
    id: "bd-l2",
    track: "tenant",
    layer: "③ Bridge domains",
    order: 26,
    title: "L2 BD (no subnet)",
    dialog: "Create Bridge Domain",
    guiPath: "Tenants › aci_p01_tenant › Networking › Bridge Domains",
    apicClass: "fvBD",
    guiRef: "/aci-gui/create-bridge-domain/",
    template: "bdL2",
    fields: [
      { id: "name", label: "BD name", type: "text", required: true, preset: "aci_p01_bd_l2" },
      { id: "vrf", label: "VRF", type: "text", preset: "aci_p01_vrf" },
      { id: "l2_mode", label: "L2 only", type: "checkbox", preset: true }
    ]
  },
  {
    id: "bd-msite",
    track: "tenant",
    layer: "③ Bridge domains",
    order: 27,
    title: "msite_p01_bd",
    dialog: "Create Bridge Domain",
    guiPath: "Tenants › msite_p01_tenant › Networking › Bridge Domains",
    apicClass: "fvBD / fvSubnet",
    guiRef: "/aci-gui/create-bridge-domain/",
    template: "bd",
    fields: [
      { id: "name", label: "BD name", type: "text", required: true, preset: "msite_p01_bd" },
      { id: "vrf", label: "VRF", type: "text", preset: "msite_p01_vrf" },
      { id: "subnet", label: "Subnet", type: "text", preset: "192.0.2.1/24" }
    ]
  },
  {
    id: "ap-web-app",
    track: "tenant",
    layer: "④ Application / EPG",
    order: 28,
    title: "aci_p01_ap — web + app EPGs",
    dialog: "Create Application Profile / EPG",
    guiPath: "Tenants › aci_p01_tenant › Application Profiles",
    apicClass: "fvAp / fvAEPg / fvRsDomAtt",
    guiRef: "/aci-gui/create-application-profile/",
    join: true,
    template: "epgVmm",
    fields: [
      { id: "ap", label: "Application profile", type: "text", required: true, preset: "aci_p01_ap" },
      { id: "epg_web", label: "EPG (web)", type: "text", required: true, preset: "aci_p01_epg_web" },
      { id: "epg_app", label: "EPG (app)", type: "text", required: true, preset: "aci_p01_epg_app" },
      { id: "bd_web", label: "BD (web)", type: "text", preset: "aci_p01_bd_web" },
      { id: "bd_app", label: "BD (app)", type: "text", preset: "aci_p01_bd_app" },
      { id: "domain", label: "Domain attachment (VMM)", type: "select", required: true, preset: "aci_p01_dc3_vds", options: ["aci_p01_dc3_vds", "aci_p01_physdom"] }
    ]
  },
  {
    id: "ap-mgmt",
    track: "tenant",
    layer: "④ Application / EPG",
    order: 29,
    title: "aci_p01_ap_mgmt — mgmt EPG",
    dialog: "Create Management EPG",
    guiPath: "Tenants › aci_p01_tenant › Application Profiles",
    apicClass: "fvAp / fvAEPg",
    guiRef: "/aci-gui/create-management-epg/",
    join: true,
    template: "epgVmm",
    fields: [
      { id: "ap", label: "Application profile", type: "text", required: true, preset: "aci_p01_ap_mgmt" },
      { id: "epg_web", label: "EPG name", type: "text", required: true, preset: "aci_p01_epg_mgmt" },
      { id: "bd_web", label: "Bridge domain", type: "text", preset: "aci_p01_bd_mgmt" },
      { id: "domain", label: "VMM domain", type: "select", preset: "aci_p01_dc3_vds", options: ["aci_p01_dc3_vds"] }
    ]
  },
  {
    id: "ap-l2",
    track: "tenant",
    layer: "④ Application / EPG",
    order: 30,
    title: "aci_p01_ap_L2 — static PC",
    dialog: "Create Application Profile / EPG",
    guiPath: "Tenants › aci_p01_tenant › Application Profiles",
    apicClass: "fvAEPg / fvRsPathAtt",
    guiRef: "/aci-gui/application-profile/",
    join: true,
    template: "epgStatic",
    fields: [
      { id: "ap", label: "Application profile", type: "text", required: true, preset: "aci_p01_ap_L2" },
      { id: "epg_web", label: "EPG", type: "text", required: true, preset: "aci_p01_epg_L2" },
      { id: "bd_web", label: "Bridge domain", type: "text", preset: "aci_p01_bd_l2" },
      { id: "domain", label: "Physical domain", type: "select", preset: "aci_p01_physdom", options: ["aci_p01_physdom"] },
      { id: "static_path", label: "Static path (PC)", type: "text", preset: "aci_p01_intpolg_pc" },
      { id: "vlan", label: "Encap", type: "text", preset: "vlan-100" }
    ]
  },
  {
    id: "esg",
    track: "tenant",
    layer: "④ ESG",
    order: 31,
    title: "aci_p01_esg",
    dialog: "Configure ESG",
    guiPath: "Tenants › aci_p01_tenant › Application Profiles › aci_p01_ap",
    apicClass: "fvESg",
    guiRef: "/aci-lab-guide/esg/configure-esg/",
    template: "esg",
    fields: [
      { id: "name", label: "ESG name", type: "text", required: true, preset: "aci_p01_esg" },
      { id: "vrf", label: "VRF", type: "text", preset: "aci_p01_vrf" }
    ]
  },
  {
    id: "useg",
    track: "tenant",
    layer: "④ uSeg",
    order: 32,
    title: "aci_p01_useg_web",
    dialog: "Micro-segmentation EPG",
    guiPath: "Tenants › aci_p01_tenant › Microsegmentation",
    apicClass: "fvUSEg",
    guiRef: "/aci-lab-guide/segmentation/microsegmentation/",
    join: true,
    template: "useg",
    fields: [
      { id: "name", label: "uSeg name", type: "text", required: true, preset: "aci_p01_useg_web" },
      { id: "match", label: "VM Name contains", type: "text", preset: "02" },
      { id: "domain", label: "VMM domain", type: "text", preset: "aci_p01_dc3_vds" }
    ]
  },
  {
    id: "msite-epg",
    track: "tenant",
    layer: "④ Multi-Site EPG",
    order: 33,
    title: "msite_p01_ap / msite_p01_epg",
    dialog: "Create EPG (Multi-Site)",
    guiPath: "Tenants › msite_p01_tenant",
    apicClass: "fvAEPg",
    guiRef: "/aci-gui/create-endpoint-group/",
    join: true,
    note: "Sites: clemea-rsite-dc1 and aci_p01_dc3_vds attachment.",
    template: "epgMsite",
    fields: [
      { id: "ap", label: "Application profile", type: "text", preset: "msite_p01_ap" },
      { id: "epg_web", label: "EPG", type: "text", preset: "msite_p01_epg" },
      { id: "bd_web", label: "Bridge domain", type: "text", preset: "msite_p01_bd" },
      { id: "sites", label: "Sites / domains", type: "text", preset: "clemea-rsite-dc1, aci_p01_dc3_vds" }
    ]
  }
];