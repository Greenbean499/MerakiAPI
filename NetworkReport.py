from datetime import datetime
from operator import itemgetter
import meraki
import credentials
import csv
from datetime import date

# SETUP MERAKI API
dashboard = meraki.DashboardAPI(api_key=credentials.meraki_api_key)
organization_id = credentials.Organization_id

# GET ALL REQUIRED INFO FROM MERAKI
get_org_networks = dashboard.organizations.getOrganizationNetworks(organization_id, total_pages='all')
Get_device_types = dashboard.organizations.getOrganizationDevicesStatuses(organization_id, total_pages='all')


#GET ALL NETWORK ID'S FOR SELF-INSTALL STUDIOS
id_list = []

for network in get_org_networks:
    item = []
    item.append(network["id"])
    id_list.append(item)

network_list = []
device_to_check = []

for network in get_org_networks:
    item = []
    item.append(network["name"])
    item.append(network["id"])
    network_list.append(item)
device_list = []

for devices in Get_device_types:
    item = []
    item.append(devices["serial"]) 
    item.append(devices["networkId"])
    item.append(devices["status"])
    item.append(devices["productType"])
    item.append(devices["model"])
    device_list.append(item)

        
full_list = []
for item in network_list:
    for item2 in device_list:
        if item2[1] == item[1]:
            full_list.append((item[0], item2[3], item2[2], item2[0], item2[4]))



# CONVERT THE SUPER REFINED LIST TO A DICTIONARY FOR CSV WRITING AND ADD WIRELESS COUNTER FOR STUDIOS WITH 2 APS
dict_list = []
studio_already = []
device_count = []
for item in full_list:
    if item[1] == 'wireless' and item[0] in studio_already:
        dict_list.append({"Studio Id": item[0].split("-")[0], "Device Type": item[1] + " 2", "Status": item[2], "Model": item[4], "Serial": item[3], "Device Make" : "meraki", "Meraki Dashboard" : "Yes" })
        device_count.append(item[0])
    else:
        if item[1] == 'wireless':
            studio_already.append(item[0])
        dict_list.append({"Studio Id": item[0].split("-")[0], "Device Type": item[1], "Status": item[2],"Model": item[4], "Serial": item[3], "Device Make" : "meraki", "Meraki Dashboard" : "Yes"} )
        device_count.append(item[0])
        
#DETERMINE FULL VS HYBRID STACKS AND COMPLIANCE WITH FULL STACKS
wireless_exists = False
switch_exists = False
appliance_exists = False

full_stack_studios = []
# print(full_list)
for item in full_list:
    # studio_device_types = 0
    studio_num = item[0]
    wireless_exists = False
    switch_exists = False
    appliance_exists = False
    for item in full_list:
        if studio_num == item[0]:
            what_device_type = item[1]
            if what_device_type == 'wireless':
                # studio_device_types += 1
                wireless_exists = True
            if what_device_type == 'switch':
                # studio_device_types += 1
                switch_exists = True
            if what_device_type == 'appliance':
                # studio_device_types += 1
                appliance_exists = True
            # print(studio_device_types)
            if wireless_exists and switch_exists and appliance_exists:
                # print("studio is full stack" + studio_num.split("-")[0])
                full_stack_studios.append(studio_num.split("-")[0])
                wireless_exists = False
                switch_exists = False
                appliance_exists = False
                break
# print(full_stack_studios)
full_stack_studios = list(set(full_stack_studios))
# print(full_stack_studios)

full_stack_studios_dict_list = []
for studio in full_stack_studios:
    full_stack_studios_dict_list.append({"Studio Id" : studio, "Stack Type" : "Full Stack", "Compliance" : "Compliant"})

# print(full_stack_studios_dict_list)

hybrid_studios = []
hybrid_stack_studios_dict_list = []
for item in full_list:
    counter = device_count.count(item[0])
    # if counter >= 3:
    #     for studio in dict_list:
    #         if studio["Studio Id"] == item[0].split("-")[0] and studio["Device Type"] == "appliance":
    #             studio.update({"Stack Type" : "Full Stack", "Compliance" : "Compliant"})
    if counter <= 2:
        # print(item[0])
        for studio in dict_list:
            if studio["Studio Id"] == item[0].split("-")[0] and studio["Status"] == "online":
                # studio.update({"Stack Type" : "Hybrid Stack"})
                hybrid_studios.append(studio["Studio Id"])


hybrid_studios = list(set(hybrid_studios))
for studio in hybrid_studios:
    hybrid_stack_studios_dict_list.append({"Studio Id" : studio, "Stack Type" : "Hybrid Stack"})
# print(hybrid_studios)

#GET DATE FOR FILE NAMING  
dt1 = date.today()
#sort dictionaries
dict_list = sorted(dict_list, key=itemgetter("Studio Id"))
full_stack_studios_dict_list = sorted(full_stack_studios_dict_list, key=itemgetter("Studio Id"))
hybrid_stack_studios_dict_list = sorted(hybrid_stack_studios_dict_list, key=itemgetter("Studio Id"))

# WRITE FIREWALL, SWITCH, AND AP CSVS
with open (f'Firewall Report {dt1}.csv', 'w', newline='') as f, open (f'Switch Report {dt1}.csv', 'w', newline='') as s, open (f'Access Point Report {dt1}.csv', 'w', newline='') as a:
    writer_f = csv.writer(f)
    writer_s = csv.writer(s)
    writer_a = csv.writer(a)
    
    writer_f.writerow(['studio ID','firewall','firewall status','firewall model','serial','firewall make','meraki dashboard'])
    writer_s.writerow(['studio ID','switch','switch status','switch model','serial','switch make','meraki dashboard'])
    writer_a.writerow(['studio ID','ap','ap status','ap model','serial','ap make','meraki dashboard'])

    for item in dict_list:
        if item["Device Type"] == "appliance":
            writer_f.writerow(item.values())
        elif item["Device Type"] == "switch": 
            writer_s.writerow(item.values())
        else:
            writer_a.writerow(item.values())


#additional full stack write
with open (f'Fullstack Report {dt1}.csv', 'w', newline='') as fullstack:
    writer = csv.writer(fullstack)
    writer.writerow(['Studio ID','Stack Type', 'Compliant'])

    for studio in full_stack_studios_dict_list:
        writer.writerow(studio.values())


#additional hybrid stack write
with open (f'Hybrid Report {dt1}.csv', 'w', newline='') as hybrid:
    writer = csv.writer(hybrid)
    writer.writerow(['Studio ID','Stack Type'])

    for studio in hybrid_stack_studios_dict_list:
        writer.writerow(studio.values())
