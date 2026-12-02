import os

import requests

url = "http://localhost:7860/api/v2/workflows"
payload = {
    "flow_id": "af70811b-73b3-452a-b6f2-39031e6a78d9",
    "input_value": "Tell me about WINDOWS 11 briefly"
}
headers = {
    "Content-Type": "application/json",
    "x-api-key": "sk-oa5AeGVmQhDEivvuVXvQSsbFS8aFCOnaVOT6dew53WE",
}

response = requests.post(url, json=payload, headers=headers)
response.raise_for_status()
result = response.json()

# The text reply is in output.text:
print(result["output"]["text"])