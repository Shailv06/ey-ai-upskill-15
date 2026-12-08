import os

import requests

url = "http://localhost:7860/api/v2/workflows"
payload = {
    "flow_id": "af70811b-73b3-452a-b6f2-39031e6a78d9",
    "input_value": "Tell me about something interesting about Windows 11",
    "tweaks": {
        "Smart Transform-jgXgh": {
            "model": [
                {
                    "name": "gpt-4o-mini",
                    "icon": "OpenAI",
                    "provider": "OpenAI",
                    "metadata": {
                        "context_length": 128000,
                        "model_class": "ChatOpenAI",
                        "model_name_param": "model",
                        "api_key_param": "api_key",
                        "max_tokens_field_name": "max_tokens"
                    }
                }
            ]
        }
    }
}
headers = {
    "Content-Type": "application/json",
    "x-api-key": "sk-UVy_T3W_DoBDO2p3VnbJk42C4outf1KFpZgxg0ugeCI",
}

response = requests.post(url, json=payload, headers=headers)
print(response)
response.raise_for_status()
result = response.json()

# The text reply is in output.text:
print(result["output"]["text"])