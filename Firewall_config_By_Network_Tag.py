from datetime import date
import meraki
import credentials
import csv

# SETUP MERAKI API
dashboard = meraki.DashboardAPI(api_key=credentials.meraki_api_key)
organization_id = credentials.Organization_id

# Define the tag to filter networks
network_tag = "<NETWORKTAG>"  # Replace with the tag you want to filter by

# GET ALL NETWORKS WITH SPECIFIC TAG
get_networks = dashboard.organizations.getOrganizationNetworks(organization_id, total_pages='all')
filtered_networks = [network for network in get_networks if network_tag in network.get('tags', [])]

firewall_configs = []

# Retrieve firewall config for each filtered network
for network in filtered_networks:
    try:
        firewall_rules = dashboard.appliance.getNetworkApplianceFirewallInboundFirewallRules(network['id'])
        for rule in firewall_rules['rules']:
            firewall_configs.append({
                "Network Name": network['name'],
                "Policy": rule.get('policy', 'N/A'),
                "Protocol": rule.get('protocol', 'N/A'),
                "Source": rule.get('srcCidr', 'N/A'),
                "Destination": rule.get('destCidr', 'N/A'),
                "Port": rule.get('destPort', 'N/A'),
                "Comment": rule.get('comment', 'N/A')
            })
    except meraki.exceptions.APIError as e:
        firewall_configs.append({
            "Network Name": network['name'],
            "Policy": "Error retrieving config",
            "Protocol": "N/A",
            "Source": "N/A",
            "Destination": "N/A",
            "Port": "N/A",
            "Comment": str(e)
        })

# GET DATE FOR FILE NAMING  
dt1 = date.today()

# WRITE FIREWALL CONFIG TO CSV
with open(f'Firewall Config Report {dt1}.csv', 'w', newline='') as config_file:
    writer = csv.DictWriter(config_file, fieldnames=["Network Name", "Policy", "Protocol", "Source", "Destination", "Port", "Comment"])
    writer.writeheader()
    writer.writerows(firewall_configs)
