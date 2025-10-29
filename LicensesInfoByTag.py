from datetime import datetime, timedelta
from operator import itemgetter
import meraki
import credentials
import csv
from datetime import date


# SETUP MERAKI API
dashboard = meraki.DashboardAPI(api_key=credentials.meraki_api_key)
organization_id = credentials.Organization_id

#Input The Network Tag Below

network_tag='<NETWORKTAGHERE>'

# GET ALL REQUIRED INFO FROM MERAKI
get_licenses = dashboard.organizations.getOrganizationLicenses(organization_id, total_pages='all')
get_devices = dashboard.organizations.getOrganizationDevices(organization_id, total_pages='all')
get_networks = dashboard.organizations.getOrganizationNetworks(organization_id, total_pages='all')

# Filter networks to only those with the tag
otf_networks = {network['id']: network['name'] for network in get_networks if 'tags' in network and isinstance(network['tags'], list) and '{network_tag}' in network['tags']}

license_list = []

# Process licenses
for license in get_licenses:
    item = []
    item.append(license["licenseType"])
    item.append(license["state"])
    item.append(license.get("expirationDate", "N/A"))  # Include expiration date if available
    item.append(license.get("productType", "N/A"))  # Check if 'productType' key exists
    item.append(license.get("deviceSerial", "N/A"))
    
    # Get the network info associated with the device serial
    try:
        device_network = dashboard.devices.getDevice(license["deviceSerial"])
        network_id = device_network.get("networkId")
        
        # Only include devices in networks with the tag
        if network_id in otf_networks:
            item.append(otf_networks[network_id])
            license_list.append(item)
    except meraki.exceptions.APIError:
        continue

# Convert the licensed list to a dictionary for CSV writing
dict_list = []
for item in license_list:
    dict_list.append({
        "License Type": item[0],
        "Status": item[1],
        "Expiration Date": item[2],
        "Product Type": item[3],
        "Device Serial": item[4],
        "Network Name": item[5]
    })

# GET DATE FOR FILE NAMING  
dt1 = date.today()

# WRITE LICENSING INFO TO CSV
with open(f'Licensing Report {dt1}.csv', 'w', newline='') as lic_file:
    writer = csv.writer(lic_file)
    writer.writerow(['License Type', 'Status', 'Expiration Date', 'Product Type', 'Device Serial', 'Network Name'])

    for item in dict_list:
        writer.writerow(item.values())
