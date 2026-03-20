import csv
import os
import requests
from xml.etree import ElementTree as ET
from datetime import datetime
# Set up the API URL and authentication
api_url = 'https://api.key:x@api.bamboohr.com/api/gateway.php/tenancyName/v1/employees/directory'
headers = {'Accept': 'application/xml'}

# Make the API request and parse the XML response
response = requests.get(api_url, headers=headers)
root = ET.fromstring(response.content)

# Create a dictionary to map employee display names to their work emails
employee_map = {}
for employee in root.findall('.//employee'):
    display_name = employee.find('.//field[@id="displayName"]').text
    work_email = employee.find('.//field[@id="workEmail"]').text
    if work_email is not None:
        employee_map[display_name] = work_email.lower()

# Set the network path for the CSV file 
network_path = r'\\dc6\Script\Data'
csv_file = os.path.join(network_path, 'employees.csv')

os.makedirs(network_path, exist_ok=True)

# Write the data to a CSV file
if os.path.exists(csv_file):
    os.remove(csv_file)

with open(csv_file, 'w', newline='') as csvfile:
    fieldnames = ['id', 'displayName', 'jobTitle', 'mobilePhone', 'workEmail', 'department', 'location', 'division', 'supervisor', 'supervisorWorkEmail', 'dateOfBirth']
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

    writer.writeheader()
    for employee in root.findall('.//employee'):
        supervisor_name = employee.find('.//field[@id="supervisor"]').text
        supervisor_work_email = employee_map.get(supervisor_name, '').lower()
        employee_data = {
            'id': employee.get('id'),
            'displayName': employee.find('.//field[@id="displayName"]').text,
            'jobTitle': employee.find('.//field[@id="jobTitle"]').text,
            'mobilePhone': employee.find('.//field[@id="mobilePhone"]').text,
            'workEmail': employee.find('.//field[@id="workEmail"]').text,
            'department': employee.find('.//field[@id="department"]').text,
            'location': employee.find('.//field[@id="location"]').text,
            'division': employee.find('.//field[@id="division"]').text,
            'supervisor': employee.find('.//field[@id="supervisor"]').text,
            'supervisorWorkEmail': supervisor_work_email
        }
        # Get date of birth
        dob_url = f'https://api.key:x@api.bamboohr.com/api/gateway.php/tenancyName/v1/employees/{employee.get("id")}/?fields=dateOfBirth'
        dob_response = requests.get(dob_url, headers=headers)
        dob_root = ET.fromstring(dob_response.content)
        dob = dob_root.find('.//field[@id="dateOfBirth"]').text
        if dob != '0000-00-00':
            dob = datetime.strptime(dob, '%Y-%m-%d').strftime('%d-%m-%Y')
        else:
            dob = ''
        employee_data['dateOfBirth'] = dob
        writer.writerow(employee_data)