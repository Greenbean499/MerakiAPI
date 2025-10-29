# MerakiAPI
MERAKI AUTOMATION TOOLKIT
A collection of Python scripts for Cisco Meraki automation, reporting, and compliance tracking. Designed for large-scale network management.

SETUP INSTRUCTIONS
1.    REQUIREMENTS
     o    Python 3.10 or newer
     o    Meraki Dashboard API key
     xo    Meraki Python SDK (pip install meraki)
2.    INSTALLATION pip install meraki
3.    CONFIGURATION Edit credentials.py and add your information:
     meraki_api_key = ‘’ Organization_id = ‘’
     You can also use environment variables: export MERAKI_API_KEY=“” export MERAKI_ORG_ID=“”
     
SCRIPTS OVERVIEW
Active_networks.py Lists all active networks with online devices. Output: CSV of active networks.
Active_network_by_tag.py Lists active networks filtered by a network tag. Output: CSV of active tagged networks.
Firewall_config_By_Network_Tag.py Pulls inbound firewall rules for networks with a specific tag. Output: CSV report of firewall rules.
Firewall_DHCP_settings.py Exports firewall, VLAN1, and DHCP configuration data. Output: CSV configuration summary.
Firewall_IP_Info_By_Network_Tag.py Retrieves public/private IPs and uplink status for tagged networks. Output: CSV of firewall IP and uplink info.
Forwarding_Rules_By_Network_Tag.py Exports port forwarding rules for tagged networks. Output: CSV of port forwarding rules.
LicensesInfoByTag.py Lists all licenses and their states for networks with a given tag. Output: CSV of tagged license data.
LicensesinfoByState.py Lists all licenses filtered by state name. Output: CSV of regional license info.
MerakiLicensesInfo.py Full license audit. Includes expiring and unlicensed devices. Output: CSV of complete license inventory.
NetworkReport.py Builds full network device reports and determines Full Stack vs Hybrid Stack compliance. Output: Multiple CSVs (Firewall, Switch, AP, Fullstack, Hybrid).
Switch_config.py Exports all switch port configurations for networks filtered by tag. Output: CSV of switch port configuration.
credentials.py Stores authentication keys shared across all scripts. Used internally.

USAGE EXAMPLES
Run an individual report: python Active_networks.py
Generate firewall configuration by tag: python Firewall_config_By_Network_Tag.py
Create a license audit report: python MerakiLicensesInfo.py
Export switch configuration for a specific tag: python Switch_config.py

OUTPUT EXAMPLES
Each script outputs a timestamped CSV in the current directory. Examples: Firewall Config Report 2025-10-29.csv Network Summary 2025-10-29.csv Switch Port Config Report 2025-10-29 14-25-30.csv

COMMON PARAMETERS
Most scripts include an editable tag filter: network_tag = “” Replace  with your Meraki network tag before running the script.

ERROR HANDLING
- Catches meraki.exceptions.APIError for API-related issues. - Handles missing tags or permissions gracefully. - Skips invalid data and continues execution.

LOGGING
Scripts print progress and file generation messages. Example: Fetching networks for organization (ID: 123456) Switch Port Config Report saved as ‘Switch Port Config Report 2025-10-29 15-10-00.csv’

RECOMMENDED WORKFLOW
1. Start with NetworkReport.py to identify full vs hybrid stack studios. 2. Use the tag-based scripts (firewall, IP info, switch config) for targeted checks. 3. Run licensing reports monthly (MerakiLicensesInfo.py, LicensesInfoByTag.py). 4. Archive CSVs using date-based filenames for version tracking.

REPOSITORY STRUCTURE
MerakiAutomation/ Active_networks.py Active_network_by_tag.py Firewall_config_By_Network_Tag.py Firewall_DHCP_settings.py Firewall_IP_Info_By_Network_Tag.py Forwarding_Rules_By_Network_Tag.py LicensesInfoByTag.py LicensesinfoByState.py MerakiLicensesInfo.py NetworkReport.py Switch_config.py credentials.py README.txt

TROUBLESHOOTING
Issue: Empty CSV Cause: Tag not present in network Fix: Verify tag in Meraki dashboard.
Issue: Permission error Cause: File already open Fix: Close the CSV or rename output file.
Issue: API error Cause: Invalid credentials Fix: Check credentials.py.
Issue: No networks found Cause: Incorrect tag or Org ID Fix: Confirm organization and tag values.

LICENSE

