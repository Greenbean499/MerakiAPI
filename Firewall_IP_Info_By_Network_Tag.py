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


def get_firewall_uplink_statuses(org_id, network_name_mapping):
    """Retrieves the current uplink statuses of the firewalls in the organization."""
    firewall_uplink_statuses = []
    try:
        uplink_statuses = dashboard.appliance.getOrganizationApplianceUplinkStatuses(org_id)
        for device in uplink_statuses:
            network_name = network_name_mapping.get(device.get('networkId'), 'N/A')
            for uplink in device.get('uplinks', []):
                firewall_uplink_statuses.append({
                    "Network Name": network_name,
                    "Status": uplink.get('status', 'N/A'),
                    "Public IP": uplink.get('publicIp', 'N/A'),
                    "IP Address": uplink.get('ip', 'N/A'),
                    "IP Assigned By": uplink.get('ipAssignedBy', 'N/A')
                })
    except meraki.exceptions.APIError as e:
        print(f"Meraki API error: {e}")
    return firewall_uplink_statuses


def main():
    firewall_uplink_statuses = []
    try:
        # Retrieve all organizations
        organizations = dashboard.organizations.getOrganizations()

        for org in organizations:
            org_id = org["id"]
            org_name = org["name"]
            print(f"Fetching networks for organization: {org_name} (ID: {org_id})")

            # Retrieve all networks in the organization
            networks = dashboard.organizations.getOrganizationNetworks(org_id)
            network_name_mapping = {network['id']: network['name'] for network in networks if network_tag in network.get('tags', [])}

            if network_name_mapping:
                firewall_uplink_statuses.extend(get_firewall_uplink_statuses(org_id, network_name_mapping))

    except meraki.exceptions.APIError as e:
        print(f"Meraki API error: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

    # GET DATE FOR FILE NAMING
    dt1 = date.today()
    timestamp = datetime.now().strftime("%H-%M-%S")
    filename = f'Firewall Uplink Status Report {dt1} {timestamp}.csv'

    # WRITE FIREWALL UPLINK STATUS TO CSV
    if firewall_uplink_statuses:
        try:
            with open(filename, 'w', newline='') as config_file:
                writer = csv.DictWriter(config_file, fieldnames=[
                    "Network Name", "Status", "Public IP", "IP Address", "IP Assigned By"
                ])
                writer.writeheader()
                writer.writerows(firewall_uplink_statuses)
            print(f"Firewall Uplink Status Report saved as '{filename}'")
        except PermissionError:
            print("Permission denied: Unable to save the report. Ensure the file is not open and you have write permissions.")
    else:
        print("No firewall uplink statuses found.")


if __name__ == "__main__":
    main()