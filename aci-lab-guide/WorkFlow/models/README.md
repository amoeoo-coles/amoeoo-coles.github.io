# ACI Demo Guide WorkFlow models

Illustrative Network-as-Code models for the public Cisco Live ACI demo guide
(demo code LTRDCN-2143, pod1). Every value is taken from the published pages
under [aci-lab-guide](https://amoeoo-coles.github.io/aci-lab-guide/).

v1 · 1 Dec 2026, 7:30 PM AEDT

These files are documentation only. Do not push them to a fabric from this page.
Credentials are placeholders such as `{{ vcenter_username }}` and
`{{ vcenter_password }}`.

## Layout

- `dependency_manifest.yaml` - index of every walked page, its objects, and attachment chains
- `overall/access_policies.yaml` - combined Access Policies (Physical) model
- `overall/tenant_policies.yaml` - combined Tenant Policies (Logical) model
- `preexisting.yaml` - lab baseline / shared objects referenced but not created in the modules
- `modules/<id>/access_policies.yaml` and `tenant_policies.yaml` - one pair per walked page
- `validate_models.py` - parser / safety checks

## APIC create order

Access Policies (Physical), bottom first:

1. VLAN Pools
2. Domains (Physical, External Routed / L3Out, VMM; External Bridged / L2Out is not in this lab)
3. AAEPs
4. Interface Policies (Link Level, CDP, LLDP, LACP, MCP, L2)
5. Access / PC / vPC Interface Policy Groups
6. Leaf Interface Profiles (Port Selectors)
7. Leaf Switch Profiles (Switch Selectors and Interface Profile associations)

Tenant Policies (Logical), bottom first (this lab creates the L3Out before bridge domains):

1. Tenant
2. VRF
3. L3Out (OSPF in this lab, not BGP), then Filters and Contracts
4. Bridge Domains and Subnets
5. Application Profiles and EPGs
6. DHCP Relay, ESG, uSeg (later modules)

## Validate

```bash
python3 validate_models.py --models .
```

## Live page

https://amoeoo-coles.github.io/aci-lab-guide/WorkFlow/
