from datetime import datetime, timedelta
from operator import itemgetter
import meraki
import credentials
import csv
from datetime import date


# SETUP MERAKI API
dashboard = meraki.DashboardAPI(api_key=credentials.meraki_api_key)
organization_id = credentials.Organization_id

# GET ALL REQUIRED INFO FROM MERAKI
get_licenses = dashboard.organizations.getOrganizationLicenses(organization_id, total_pages='all')
get_devices = dashboard.organizations.getOrganizationDevices(organization_id, total_pages='all')
get_networks = dashboard.organizations.getOrganizationNetworks(organization_id, total_pages='all')

# Calculate the date 90 days from now
date_threshold = datetime.now() + timedelta(days=90)

# Create a mapping of network ID to network name
network_id_to_name = {network["id"]: network["name"] for network in get_networks}

license_list = []
unlicensed_devices = []

# Process licenses
for license in get_licenses:
    # Skip licenses without a valid expiration date
    if not license["expirationDate"]:
        continue
    
    # Convert expiration date to a datetime object for comparison
    expiration_date = datetime.strptime(license["expirationDate"], '%Y-%m-%dT%H:%M:%SZ')
    
    # Check if the license is expired or expiring within 90 days
    if expiration_date <= date_threshold:
        item = []
        item.append(license["licenseType"])
        item.append(license["state"])
        item.append(license["expirationDate"])
        item.append(license.get("productType", "N/A"))  # Check if 'productType' key exists
        item.append(license["deviceSerial"])
        
        # Get the network info associated with the device serial
        try:
            device_network = dashboard.devices.getDevice(license["deviceSerial"])
            network_name = network_id_to_name.get(device_network["networkId"], "N/A")
            item.append(network_name)
        except meraki.exceptions.APIError as e:
            item.append("N/A")  # If network info is not available

        license_list.append(item)

# Process devices to find unlicensed ones
licensed_device_serials = {license["deviceSerial"] for license in get_licenses}
for device in get_devices:
    # Exclude dormant devices (e.g., status is 'offline' or 'dormant')
    if device["serial"] not in licensed_device_serials:
        network_name = network_id_to_name.get(device.get("networkId"), "N/A")
        unlicensed_devices.append({
            "License Type": "Unlicensed",
            "Status": device.get("status", "Unknown"),
            "Expiration Date": "N/A",
            "Product Type": device.get("model", "N/A"),
            "Device Serial": device["serial"],
            "Network Name": network_name
        })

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

# Add unlicensed devices to the dictionary list
dict_list.extend(unlicensed_devices)

# GET DATE FOR FILE NAMING  
dt1 = date.today()

# WRITE LICENSING INFO TO CSV
with open(f'Licensing Report {dt1}.csv', 'w', newline='') as lic_file:
    writer = csv.writer(lic_file)
    writer.writerow(['License Type', 'Status', 'Expiration Date', 'Product Type', 'Device Serial', 'Network Name'])

    for item in dict_list:
        writer.writerow(item.values())
