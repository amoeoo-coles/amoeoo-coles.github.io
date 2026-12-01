terraform {
  required_providers {
    aci = {
      source  = "CiscoDevNet/aci"
      version = "~> 2.15.0"
    }
  }
}

provider "aci" {
  username = var.apic_username
  password = var.apic_password
  url      = var.apic_url
  insecure = true
}

locals {
  model = yamldecode(file("${path.module}/aci_topology_model.yaml")).apic
}

# 1. Tenant
resource "aci_tenant" "prod" {
  name        = local.model.tenant.name
  description = local.model.tenant.description
}

# 2. VRFs (VRF_1 & VRF_2)
resource "aci_vrf" "vrfs" {
  for_each   = { for v in local.model.tenant.vrfs : v.name => v }
  tenant_dn  = aci_tenant.prod.id
  name       = each.value.name
  pc_enf_pref = each.value.policy_control_enforcement
}

# 3. Bridge Domains (BD_1, BD_2, BD_3)
resource "aci_bridge_domain" "bds" {
  for_each           = { for bd in local.model.tenant.bridge_domains : bd.name => bd }
  tenant_dn          = aci_tenant.prod.id
  name               = each.value.name
  relation_fv_rs_ctx = aci_vrf.vrfs[each.value.vrf].id
  unicast_route      = each.value.unicast_routing ? "yes" : "no"
  arp_flood          = each.value.arp_flooding ? "yes" : "no"
  unk_mac_ucast_act  = each.value.l2_unknown_unicast
}

# 4. Subnets (Including Primary & Secondary on BD_3)
locals {
  subnets_flat = flatten([
    for bd in local.model.tenant.bridge_domains : [
      for sub in bd.subnets : {
        key       = "${bd.name}_${sub.ip}"
        bd_name   = bd.name
        ip        = sub.ip
        scope     = sub.scope
        preferred = sub.preferred ? "yes" : "no"
      }
    ]
  ])
}

resource "aci_subnet" "bd_subnets" {
  for_each  = { for s in local.subnets_flat : s.key => s }
  parent_dn = aci_bridge_domain.bds[each.value.bd_name].id
  ip        = each.value.ip
  scope     = each.value.scope
  preferred = each.value.preferred
}

# 5. Application Profiles
resource "aci_application_profile" "aps" {
  for_each  = { for ap in local.model.tenant.application_profiles : ap.name => ap }
  tenant_dn = aci_tenant.prod.id
  name      = each.value.name
}

# 6. Endpoint Groups (EPG 1 through EPG 5)
locals {
  epgs_flat = flatten([
    for ap in local.model.tenant.application_profiles : [
      for epg in ap.epgs : {
        key           = "${ap.name}_${epg.name}"
        ap_name       = ap.name
        epg_name      = epg.name
        bridge_domain = epg.bridge_domain
        static_paths  = lookup(epg, "static_paths", [])
      }
    ]
  ])
}

resource "aci_application_epg" "epgs" {
  for_each               = { for e in local.epgs_flat : e.key => e }
  application_profile_dn = aci_application_profile.aps[each.value.ap_name].id
  name                   = each.value.epg_name
  relation_fv_rs_bd      = aci_bridge_domain.bds[each.value.bridge_domain].id
}

# 7. Static Path Bindings (Leaf 1 Eth1/1 & Leaf 4 Eth1/2)
locals {
  static_paths_flat = flatten([
    for epg in local.epgs_flat : [
      for sp in epg.static_paths : {
        key      = "${epg.key}_${sp.node_id}_${sp.interface}"
        epg_key  = epg.key
        tdn      = "topology/pod-1/paths-${sp.node_id}/pathep-[${sp.interface}]"
        encap    = sp.encap
        mode     = sp.mode
      }
    ]
  ])
}

resource "aci_epg_to_static_path" "bindings" {
  for_each           = { for sp in local.static_paths_flat : sp.key => sp }
  application_epg_dn = aci_application_epg.epgs[each.value.epg_key].id
  tdn                = each.value.tdn
  encap              = each.value.encap
  mode               = each.value.mode
  instr_imedcy       = "immediate"
}

