module "aci" {
  source  = "netascode/nac-aci/aci"
  version = ">= 0.9.0"

  yaml_directories = ["data/"]
  manage_tenants   = ["Tenant_Prod"]
}

