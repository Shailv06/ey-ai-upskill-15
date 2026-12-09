"""
test_mcp_client.py

Standalone client to test the Cyber Security MCP Server over Streamable HTTP.

Requirements:
    pip install fastmcp
"""

import asyncio
from fastmcp import Client

SERVER_URL = "http://127.0.0.1:8000/mcp"  # Update with the actual server URL if different

async def main():
    print(f"Connecting to MCP Server at {SERVER_URL}...\n")
    
    async with Client(SERVER_URL) as client:
        # Verify connection by listing tools
        tools = await client.list_tools()
        print(f"Connected! Found {len(tools)} tools:")
        for tool in tools:
            print(f" - {tool.name}: {tool.description.splitlines()[0]}")
        print("=" * 60)

        # # Test 1: EPSS Lookup
        # print("\n[Testing lookup_epss]")
        # res_epss = await client.call_tool("lookup_epss", {"cve": "CVE-2023-23397"})
        # print(res_epss.content[0].text)
        # print("=" * 60)

        # Test 2: NVD CVE Lookup
        print("\n[Testing lookup_cve]")
        res_cve = await client.call_tool("lookup_cve", {"keyword": "OpenSSL"})
        print(res_cve.content[0].text[:400] + "...\n[Truncated]")
        print("=" * 60)

        # # Test 3: CISA KEV Lookup
        # print("\n[Testing lookup_cisa_kev]")
        # res_kev = await client.call_tool("lookup_cisa_kev", {"keyword": "Fortinet"})
        # print(res_kev.content[0].text[:400] + "...\n[Truncated]")
        # print("=" * 60)

        # # Test 4: MITRE ATT&CK Lookup
        # print("\n[Testing lookup_attack]")
        # res_attack = await client.call_tool("lookup_attack", {"keyword": "Phishing"})
        # print(res_attack.content[0].text[:400] + "...\n[Truncated]")
        # print("=" * 60)

        # Test 5: CIS RAG (Requires local Flowise instance running on port 7860)
        print("\n[Testing ask_cis_windows11]")
        res_cis = await client.call_tool("ask_cis_windows11", {"question": "Password length policy"})
        print(res_cis.content[0].text)
        print("=" * 60)

if __name__ == "__main__":
    asyncio.run(main())
