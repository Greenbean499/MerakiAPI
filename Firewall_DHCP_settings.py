from datetime import date
import meraki
import credentials
import csv

# SETUP MERAKI API
dashboard = meraki.DashboardAPI(api_key=credentials.meraki_api_key)
organization_id = credentials.Organization_id

# GET ALL NETWORKS
get_networks = dashboard.organizations.getOrganizationNetworks(organization_id, total_pages='all')

firewall_configs = []

# Retrieve firewall config, VLAN 1 fixed IP assignments, and DHCP settings
for network in get_networks:
    try:
        # Retrieve firewall rules
        firewall_rules = dashboard.appliance.getNetworkApplianceFirewallInboundFirewallRules(network['id'])
        
        # Retrieve VLAN 1 information
        vlan1_fixed_ips = "N/A"
        vlan1_dhcp_settings = "N/A"
        
        try:
            vlan1_info = dashboard.appliance.getNetworkApplianceVlan(network['id'], vlanId=1)
            vlan1_fixed_ips = vlan1_info.get('fixedIpAssignments', {})
            vlan1_dhcp_settings = vlan1_info.get('dhcpHandling', 'N/A')
        except meraki.exceptions.APIError:
            vlan1_fixed_ips = "Error retrieving fixed IP assignments"
            vlan1_dhcp_settings = "Error"

        # Convert fixed IP assignments to a readable string
        if isinstance(vlan1_fixed_ips, dict):
            fixed_ip_list = []
            for mac, details in vlan1_fixed_ips.items():
                fixed_ip_list.append(f"{details.get('name', 'Unknown')} ({mac} - {details.get('ip', 'N/A')})")
            vlan1_fixed_ips = "; ".join(fixed_ip_list) if fixed_ip_list else "N/A"

        for rule in firewall_rules['rules']:
            firewall_configs.append({
                "Network Name": network['name'],
                "Policy": rule.get('policy', 'N/A'),
                "Protocol": rule.get('protocol', 'N/A'),
                "Source": rule.get('srcCidr', 'N/A'),
                "Destination": rule.get('destCidr', 'N/A'),
                "Port": rule.get('destPort', 'N/A'),
                "Comment": rule.get('comment', 'N/A'),
                "VLAN 1 Fixed IP Assignments": vlan1_fixed_ips,
                "VLAN 1 DHCP Settings": vlan1_dhcp_settings
            })
    except meraki.exceptions.APIError as e:
        firewall_configs.append({
            "Network Name": network['name'],
            "Policy": "Error retrieving config",
            "Protocol": "N/A",
            "Source": "N/A",
            "Destination": "N/A",
            "Port": "N/A",
            "Comment": str(e),
            "VLAN 1 Fixed IP Assignments": "Error",
            "VLAN 1 DHCP Settings": "Error"
        })

# GET DATE FOR FILE NAMING  
dt1 = date.today()

# WRITE FIREWALL CONFIG TO CSV
with open(f'Firewall_Config_Report_{dt1}.csv', 'w', newline='') as config_file:
    writer = csv.DictWriter(config_file, fieldnames=["Network Name", "Policy", "Protocol", "Source", "Destination", "Port", "Comment", "VLAN 1 Fixed IP Assignments", "VLAN 1 DHCP Settings"])
    writer.writeheader()
    writer.writerows(firewall_configs)
