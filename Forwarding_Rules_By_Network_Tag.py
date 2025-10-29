import meraki
import csv
from datetime import date, datetime
import credentials
import os

# SETUP MERAKI API
dashboard = meraki.DashboardAPI(api_key=credentials.meraki_api_key)
organization_id = credentials.Organization_id

# Define the tag to filter networks
network_tag = "<NETWORKTAG>"  # Replace with the tag you want to filter by


def get_port_forwarding_rules(network_name, network_id):
    """Retrieves the port forwarding rules for a specific network."""
    port_forwarding_rules = []
    try:
        response = dashboard.appliance.getNetworkApplianceFirewallPortForwardingRules(network_id)
        for rule in response.get('rules', []):
            port_forwarding_rules.append({
                "Network Name": network_name,
                "Name": rule.get('name', 'N/A'),
                "Protocol": rule.get('protocol', 'N/A'),
                "Public Port": rule.get('publicPort', 'N/A'),
                "LAN IP": rule.get('lanIp', 'N/A'),
                "Local Port": rule.get('localPort', 'N/A'),
                "Allowed IPs": ', '.join(rule.get('allowedIps', [])) if rule.get('allowedIps') else 'N/A'
            })
    except meraki.exceptions.APIError as e:
        print(f"Meraki API error: {e}")
    return port_forwarding_rules


def main():
    port_forwarding_rules = []
    try:
        print(f"Fetching networks in organization (ID: {organization_id})")

        # Retrieve all networks in the organization
        networks = dashboard.organizations.getOrganizationNetworks(organization_id)

        # Filter networks that have the desired tag
        filtered_networks = [network for network in networks if 'tags' in network and network_tag in network['tags']]

        if not filtered_networks:
            print(f"No networks found with the tag: {network_tag}")
            return

        # Retrieve port forwarding rules only for the filtered networks
        for network in filtered_networks:
            port_forwarding_rules.extend(get_port_forwarding_rules(network['name'], network['id']))

    except meraki.exceptions.APIError as e:
        print(f"Meraki API error: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

    # GET DATE FOR FILE NAMING
    dt1 = date.today()
    timestamp = datetime.now().strftime("%H-%M-%S")
    filename = f'Port Forwarding Rules Report {dt1} {timestamp}.csv'

    # WRITE PORT FORWARDING RULES TO CSV
    if port_forwarding_rules:
        try:
            with open(filename, 'w', newline='') as config_file:
                writer = csv.DictWriter(config_file, fieldnames=[
                    "Network Name", "Name", "Protocol", "Public Port", "LAN IP", "Local Port", "Allowed IPs"
                ])
                writer.writeheader()
                writer.writerows(port_forwarding_rules)
            print(f"Port Forwarding Rules Report saved as '{filename}'")
        except PermissionError:
            print("Permission denied: Unable to save the report. Ensure the file is not open and you have write permissions.")
    else:
        print("No port forwarding rules found.")


if __name__ == "__main__":
    main()
