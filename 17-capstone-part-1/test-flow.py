import os

import requests

url = "http://localhost:7860/api/v2/workflows"
payload = {
    "flow_id": "af70811b-73b3-452a-b6f2-39031e6a78d9",
    "input_value": "How do I harden Windows SMB against ransomware?"
}
headers = {
    "Content-Type": "application/json",
    "x-api-key": "sk-F_PqWUqO6elhCfIOXJdgBO5WD0cwBAIkUv3Gb8YOuU0",
}

response = requests.post(url, json=payload, headers=headers)
response.raise_for_status()
result = response.json()

# The text reply is in output.text:
print(result["output"]["text"])