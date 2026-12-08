"""
mcp_cyber_tools_server.py

A FastMCP server exposing five cybersecurity tools over Streamable HTTP.

Requirements:
    pip install fastmcp requests

Run:
    python mcp_cyber_tools_server.py
"""

import requests
from fastmcp import FastMCP

mcp = FastMCP("Cyber Security MCP Server")

# ---------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------

try:
    with open(r"E:\Lenovo Ideapad 330\company-material\digital-workforce-transformation\ai-upskill-9\key-vault\nvd-database\api.key") as f:
        NVD_API_KEY = f.read().strip()
except FileNotFoundError:
    NVD_API_KEY = ""  # Fallback if key file isn't found

# ---------------------------------------------------------------------
# Tool 1 : CIS RAG
# ---------------------------------------------------------------------

@mcp.tool
def ask_cis_windows11(question: str) -> str:
    """Query the Flowise workflow knowledge base for CIS benchmarks and security guidance.

    Args:
        question: The security question or topic to search.
    """
    url = "http://localhost:7860/api/v2/workflows"
    headers = {
        "Content-Type": "application/json",
        "x-api-key": "sk-Vo5-aYA8VehrI7Gie1SC4Y8MJvzaEeeCIu1qHwPLcs4",
    }
    payload = {
        "flow_id": "93e96d7c-d22e-4882-8faf-c94fad8e4313",
        "input_value": question,
    }

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        result = response.json()
        return result.get("output", {}).get("text", "No output returned.")
    except requests.RequestException as e:
        return f"Error executing CIS workflow request: {e}"


# ---------------------------------------------------------------------
# Tool 2 : NVD CVE Lookup
# ---------------------------------------------------------------------

@mcp.tool
def lookup_cve(keyword: str) -> str:
    """Search NVD for CVEs matching a keyword."""
    url = "https://nist.gov"
    headers = {"apiKey": NVD_API_KEY} if NVD_API_KEY else {}

    r = requests.get(
        url,
        params={"keywordSearch": keyword, "resultsPerPage": 5},
        headers=headers,
        timeout=30
    )
    r.raise_for_status()

    vulns = r.json().get("vulnerabilities", [])
    if not vulns:
        return "No CVEs found."

    output = []
    for item in vulns:
        cve = item["cve"]
        output.append(
            f"CVE: {cve['id']}\nDescription:\n{cve['descriptions'][0]['value']}\n"
        )

    return "\n".join(output)


# ---------------------------------------------------------------------
# Tool 3 : CISA KEV
# ---------------------------------------------------------------------

@mcp.tool
def lookup_cisa_kev(keyword: str) -> str:
    """Search CISA Known Exploited Vulnerabilities."""
    url = "https://cisa.gov"
    r = requests.get(url, timeout=30)
    r.raise_for_status()

    data = r.json()
    results = []

    for item in data["vulnerabilities"]:
        searchable = (
            item["vendorProject"] + item["product"] + item["shortDescription"]
        ).lower()

        if keyword.lower() in searchable:
            results.append(
                f"CVE: {item['cveID']}\nVendor: {item['vendorProject']}\n"
                f"Product: {item['product']}\nDescription:\n{item['shortDescription']}\n"
                f"Required Action:\n{item['requiredAction']}\n"
            )

    return "\n".join(results) if results else "No KEV entries found."


# ---------------------------------------------------------------------
# Tool 4 : MITRE ATT&CK
# ---------------------------------------------------------------------

@mcp.tool
def lookup_attack(keyword: str) -> str:
    """Search MITRE ATT&CK techniques."""
    url = "https://githubusercontent.com"
    r = requests.get(url, timeout=60)
    r.raise_for_status()

    data = r.json()
    results = []

    for obj in data["objects"]:
        if obj.get("type") != "attack-pattern":
            continue

        if keyword.lower() in obj.get("name", "").lower():
            results.append(
                f"Technique:\n{obj['name']}\nDescription:\n{obj.get('description', '')[:500]}\n"
            )

    return "\n".join(results[:5]) if results else "No ATT&CK technique found."


# ---------------------------------------------------------------------
# Tool 5 : EPSS
# ---------------------------------------------------------------------

@mcp.tool
def lookup_epss(cve: str) -> str:
    """Retrieve the EPSS score for a CVE."""
    url = f"https://first.org{cve}"
    r = requests.get(url, timeout=20)
    r.raise_for_status()

    data = r.json()
    if not data["data"]:
        return "No EPSS score available."

    result = data["data"][0]
    return (
        f"CVE:\n{result['cve']}\n\n"
        f"EPSS Score:\n{result['epss']}\n\n"
        f"Percentile:\n{result['percentile']}\n"
    )


if __name__ == "__main__":
    # Launch using Streamable HTTP transport
    mcp.run(transport="streamable-http", host="127.0.0.1", port=8000)
