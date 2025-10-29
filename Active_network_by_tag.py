import meraki
import credentials
import csv
from datetime import datetime

# SETUP MERAKI API
dashboard = meraki.DashboardAPI(api_key=credentials.meraki_api_key)
organization_id = credentials.Organization_id
# input the network tag below
network_tag = "NETWORKTAGHERE"

# GET ALL NETWORKS FROM MERAKI
get_org_networks = dashboard.organizations.getOrganizationNetworks(organization_id, total_pages='all')
get_device_statuses = dashboard.organizations.getOrganizationDevicesStatuses(organization_id, total_pages='all')

# DEBUGGING: PRINT NETWORK DATA TO VERIFY STRUCTURE
print("Retrieved Networks:")
for network in get_org_networks:
    print(network)

# FILTER NETWORKS WITH TAG 
filtered_networks = {network["id"]: network["name"] for network in get_org_networks if network_tag in network.get("tags", [])}

# IDENTIFY NETWORKS WITH AT LEAST ONE ONLINE DEVICE
online_networks = set()
for device in get_device_statuses:
    if device.get("status") == "online" and device.get("networkId") in filtered_networks:
        online_networks.add(device.get("networkId"))

# LIST ONLINE NETWORK NAMES WITH THE SPECIFIED TAG
online_network_names = [filtered_networks[n_id] for n_id in online_networks]

# GENERATE TIMESTAMPED FILE NAME
timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
file_name = f'Online_Networks_Luxul_Hybrid_{timestamp}.csv'

# WRITE TO CSV
with open(file_name, 'w', newline='') as file:
    writer = csv.writer(file)
    writer.writerow(["Online Networks ({network_tag})"])
    for network in online_network_names:
        writer.writerow([network])

print(f"CSV file '{file_name}' has been created successfully.")