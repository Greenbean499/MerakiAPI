from datetime import date
import meraki
import credentials
import csv

# SETUP MERAKI API
dashboard = meraki.DashboardAPI(api_key=credentials.meraki_api_key)
organization_id = credentials.Organization_id

# GET ALL REQUIRED INFO FROM MERAKI
get_licenses = dashboard.organizations.getOrganizationLicenses(organization_id, total_pages='all')
get_networks = dashboard.organizations.getOrganizationNetworks(organization_id, total_pages='all')

# Filter networks to only those in Tennessee (TN) **** Work if Network and has the State in it ex. Richmond-VA*****
tn_networks = {
    network['id']: network['name']
    for network in get_networks
    if '-TN' in network['name']  # Filtering networks containing '-TN' in their name
}

license_list = []

# Process licenses
for license in get_licenses:
    item = [
        license["licenseType"],
        license["state"],
        license.get("expirationDate", "N/A"),
        license.get("productType", "N/A"),
        license.get("deviceSerial", "N/A"),
    ]

    # Get the network info associated with the device serial
    try:
        device_network = dashboard.devices.getDevice(license["deviceSerial"])
        network_id = device_network.get("networkId")

        # Only include devices in Tennessee networks
        if network_id in tn_networks:
            item.append(tn_networks[network_id])
            license_list.append(item)
    except meraki.exceptions.APIError:
        continue

# Convert the licensed list to a dictionary for CSV writing
dict_list = [
    {
        "License Type": item[0],
        "Status": item[1],
        "Expiration Date": item[2],
        "Product Type": item[3],
        "Device Serial": item[4],
        "Network Name": item[5],
    }
    for item in license_list
]

# GET DATE FOR FILE NAMING  
dt1 = date.today()

# WRITE LICENSING INFO TO CSV
csv_filename = f'Licensing Report TN {dt1}.csv'
with open(csv_filename, 'w', newline='') as lic_file:
    writer = csv.writer(lic_file)
    writer.writerow(['License Type', 'Status', 'Expiration Date', 'Product Type', 'Device Serial', 'Network Name'])

    for item in dict_list:
        writer.writerow(item.values())

print(f"Licensing report for TN networks saved as: {csv_filename}")
