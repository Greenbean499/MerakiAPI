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


def get_switch_port_configs(network_name_mapping):
    """Retrieves the switch port configurations for each switch in an organization."""
    switch_port_configs = []
    try:
        # Retrieve all devices in the organization
        devices = dashboard.organizations.getOrganizationDevices(organization_id)

        # Filter devices to only include switches
        switches = [device for device in devices if device.get('model', '').startswith('MS')]

        for switch in switches:
            network_name = network_name_mapping.get(switch.get('networkId'), 'N/A')
            switch_ports = dashboard.switch.getDeviceSwitchPorts(switch['serial'])

            for port in switch_ports:
                switch_port_configs.append({
                    "Network Name": network_name,
                    "Switch Name": switch.get('name', 'N/A'),
                    "Port Number": port.get('portId', 'N/A'),
                    "Enabled": port.get('enabled', 'N/A'),
                    "Type": port.get('type', 'N/A'),
                    "VLAN": port.get('vlan', 'N/A'),
                    "Voice VLAN": port.get('voiceVlan', 'N/A'),
                    "PoE Enabled": port.get('poeEnabled', 'N/A'),
                    "Link Negotiation": port.get('linkNegotiation', 'N/A'),
                    "STP Guard": port.get('stpGuard', 'N/A')
                })

    except meraki.exceptions.APIError as e:
        print(f"Meraki API error: {e}")
    return switch_port_configs


def main():
    switch_port_configs = []
    try:
        print(f"Fetching networks for organization (ID: {organization_id})")

        # Retrieve all networks in the organization
        networks = dashboard.organizations.getOrganizationNetworks(organization_id)
        network_name_mapping = {network['id']: network['name'] for network in networks if network_tag in network.get('tags', [])}

        if network_name_mapping:
            switch_port_configs.extend(get_switch_port_configs(network_name_mapping))

    except meraki.exceptions.APIError as e:
        print(f"Meraki API error: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

    # GET DATE FOR FILE NAMING
    dt1 = date.today()
    timestamp = datetime.now().strftime("%H-%M-%S")
    filename = f'Switch Port Config Report {dt1} {timestamp}.csv'

    # WRITE SWITCH PORT CONFIG TO CSV
    if switch_port_configs:
        try:
            with open(filename, 'w', newline='') as config_file:
                writer = csv.DictWriter(config_file, fieldnames=[
                    "Network Name", "Switch Name", "Port Number", "Enabled", "Type", "VLAN", "Voice VLAN",
                    "PoE Enabled", "Link Negotiation", "STP Guard"
                ])
                writer.writeheader()
                writer.writerows(switch_port_configs)
            print(f"Switch Port Config Report saved as '{filename}'")
        except PermissionError:
            print("Permission denied: Unable to save the report. Ensure the file is not open and you have write permissions.")
    else:
        print("No switch port configurations found.")


if __name__ == "__main__":
    main()
