from __future__ import annotations

import asyncio
from os import environ
from pathlib import Path
from typing import TypedDict

import requests

try:
    from langchain.agents import create_agent
    from langchain_openai import ChatOpenAI
    from langchain_mcp_adapters.client import MultiServerMCPClient
except ImportError:
    create_agent = None
    ChatOpenAI = None
    MultiServerMCPClient = None


NVD_API_KEY_PATH = (
    Path(__file__).resolve().parents[2]
    / "work"
    / "key_vault"
    / "nvd"
    / "api.key"
)

OPENAI_API_KEY_PATH = (
    Path(__file__).resolve().parents[2]
    / "work"
    / "key_vault"
    / "openai"
    / "api.key"
)

GROQ_API_KEY_PATH = (
    Path(__file__).resolve().parents[2]
    / "work"
    / "key_vault"
    / "groq"
    / "api.key"
)


class CyberState(TypedDict, total=False):
    query: str
    use_rag: bool
    use_cve: bool
    rag: str
    cves: str
    final: str


CIS_GUIDANCE = {
    "smb": [
        "Disable SMBv1 and restrict SMB traffic to approved network segments.",
        "Enforce SMB signing and encryption for supported Windows systems.",
        "Remove anonymous access, unnecessary shares, and broad write permissions.",
        "Audit file-share access and enable alerts for unusual bulk file activity.",
        "Maintain immutable backups and test restoration procedures.",
    ],
    "password": [
        "Apply a password length, lockout, and account-separation policy through Group Policy.",
        "Use phishing-resistant MFA for privileged and remote access.",
        "Disable or isolate shared and legacy accounts.",
    ],
    "firewall": [
        "Enable Windows Defender Firewall for domain, private, and public profiles.",
        "Use default-deny inbound rules and allow only documented applications.",
        "Remove obsolete exceptions and restrict remote administration.",
        "Centralize firewall logs and review denied and allowed traffic.",
    ],
    "rdp": [
        "Require Network Level Authentication and restrict RDP to approved networks.",
        "Expose remote access through a VPN or secure gateway with MFA.",
        "Limit RDP privileges and monitor sign-ins, lockouts, and new sessions.",
    ],
    "openssl": [
        "Inventory every installed OpenSSL library and dependent application.",
        "Upgrade affected components to a supported security release.",
        "Rebuild containers and services that bundle vulnerable libraries.",
        "Rotate keys or certificates when compromise is suspected.",
    ],
    "openssh": [
        "Disable direct root login and password authentication where possible.",
        "Permit SSH from approved networks and managed identities.",
        "Use current key algorithms and maintain authentication audit logs.",
    ],
    "exchange": [
        "Apply Microsoft Exchange and Windows security updates promptly.",
        "Require MFA for administration and restrict administrative endpoints.",
        "Review mailbox forwarding, OAuth consent, transport logs, and sign-in anomalies.",
        "Use Microsoft-supported Exchange emergency mitigation controls when needed.",
    ],
    "windows": [
        "Inventory Windows builds and security update status.",
        "Apply CIS baseline controls through approved Group Policy or configuration management.",
        "Enable Microsoft Defender, attack-surface rules, and centralized logging.",
    ],
    "default": [
        "Inventory affected systems, dependencies, and exposed services.",
        "Apply vendor security updates through a tested change process.",
        "Use least privilege, network segmentation, MFA, and endpoint monitoring.",
        "Test controls in staging before production deployment.",
    ],
}


def read_nvd_api_key() -> str:
    try:
        return NVD_API_KEY_PATH.read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def read_key(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def extract_agent_answer(result: object) -> str:
    if isinstance(result, dict) and "messages" in result:
        messages = result["messages"]
        if messages:
            last_message = messages[-1]
            content = getattr(last_message, "content", None)
            if content:
                return str(content)
    return str(result)


def planner_node(state: CyberState) -> CyberState:
    query = state["query"].lower()
    use_rag = any(
        keyword in query
        for keyword in (
            "cis",
            "benchmark",
            "harden",
            "secure",
            "configure",
            "policy",
            "password",
            "firewall",
            "smb",
            "rdp",
            "openssh",
            "openssl",
            "exchange",
            "windows",
        )
    )
    use_cve = any(
        keyword in query
        for keyword in (
            "cve",
            "latest",
            "vulnerab",
            "exploit",
            "threat",
            "attack",
            "epss",
            "kev",
        )
    )
    if "secure" in query and use_cve:
        use_rag = True
    if not use_rag and not use_cve:
        use_rag = True

    return {
        "query": state["query"],
        "use_rag": use_rag,
        "use_cve": use_cve,
        "rag": "",
        "cves": "",
        "final": "",
    }


def rag_node(state: CyberState) -> CyberState:
    if not state["use_rag"]:
        return {"rag": ""}

    query = state["query"].lower()
    selected: list[str] = []
    for topic, recommendations in CIS_GUIDANCE.items():
        if topic != "default" and topic in query:
            selected.extend(recommendations)
    if not selected:
        selected = CIS_GUIDANCE["default"]

    return {
        "rag": "\n".join(f"- {recommendation}" for recommendation in selected)
    }


def cve_keyword(query: str) -> str:
    normalized = query.lower()
    mappings = (
        ("openssl", "OpenSSL"),
        ("openssh", "OpenSSH"),
        ("exchange", "Microsoft Exchange"),
        ("windows smb", "Windows SMB"),
        ("smb", "Windows SMB"),
        ("windows", "Windows"),
        ("apache", "Apache"),
        ("rdp", "Remote Desktop Protocol"),
    )
    for marker, keyword in mappings:
        if marker in normalized:
            return keyword

    words = [
        word
        for word in normalized.replace("?", "").replace(".", "").split()
        if len(word) > 3
    ]
    return " ".join(words[:4]) or "cybersecurity"


def cve_node(state: CyberState) -> CyberState:
    if not state["use_cve"]:
        return {"cves": ""}

    keyword = cve_keyword(state["query"])
    headers = {}
    api_key = read_nvd_api_key()
    if api_key:
        headers["apiKey"] = api_key

    try:
        response = requests.get(
            "https://services.nvd.nist.gov/rest/json/cves/2.0",
            params={"keywordSearch": keyword, "resultsPerPage": 5},
            headers=headers,
            timeout=20,
        )
        response.raise_for_status()
        vulnerabilities = response.json().get("vulnerabilities", [])
    except requests.RequestException as exc:
        return {
            "cves": (
                f"NVD lookup for '{keyword}' is currently unavailable "
                f"({exc.__class__.__name__}). Verify advisories directly "
                "with the vendor or NVD."
            )
        }

    if not vulnerabilities:
        return {"cves": f"No CVEs were returned for '{keyword}'."}

    lines = [f"CVEs matching '{keyword}':"]
    for item in vulnerabilities:
        cve = item["cve"]
        descriptions = cve.get("descriptions", [])
        description = next(
            (
                entry["value"]
                for entry in descriptions
                if entry.get("lang") == "en"
            ),
            descriptions[0]["value"] if descriptions else "No description available.",
        )
        lines.append(f"- {cve.get('id', 'Unknown CVE')}: {description[:500]}")
    lines.append(
        "Confirm affected versions, exploitation status, and patch availability "
        "before assigning production priority."
    )
    return {"cves": "\n".join(lines)}


def validator_node(state: CyberState) -> CyberState:
    sections = ["Cybersecurity assessment"]

    if state["rag"]:
        sections.append("\nRecommended controls:\n" + state["rag"])

    if state["cves"]:
        sections.append("\nThreat intelligence:\n" + state["cves"])

    sections.append(
        "\nValidation checklist:\n"
        "- Verify the system, software version, and configuration scope.\n"
        "- Test changes in a staging environment.\n"
        "- Retain rollback steps and monitor logs after deployment."
    )
    return {"final": "\n".join(sections)}


class CyberAssistant:
    def process(self, query: str) -> dict:
        state = planner_node({"query": query})
        state.update(rag_node(state))
        state.update(cve_node(state))
        state.update(validator_node(state))
        state["mcp_status"] = "not configured"
        state["agent_status"] = "local fallback"

        if (
            MultiServerMCPClient is not None
            and ChatOpenAI is not None
            and create_agent is not None
        ):
            state.update(asyncio.run(self._process_with_mcp_and_agents(state)))
        return dict(state)

    async def _process_with_mcp_and_agents(self, state: CyberState) -> dict:
        updates: dict = {}
        groq_key = read_key(GROQ_API_KEY_PATH)
        openai_key = read_key(OPENAI_API_KEY_PATH)

        if openai_key:
            agent_model = ChatOpenAI(
                model="gpt-4.1-mini",
                openai_api_key=openai_key,
                temperature=0,
            )
        elif groq_key:
            agent_model = ChatOpenAI(
                model="openai/gpt-oss-20b",
                openai_api_key=groq_key,
                openai_api_base="https://api.groq.com/openai/v1",
                temperature=0,
            )
        else:
            updates["mcp_status"] = "API key unavailable"
            updates["agent_status"] = "local fallback"
            return updates

        try:
            client = MultiServerMCPClient(
                {
                    "cyber": {
                        "transport": "streamable_http",
                        "url": "http://127.0.0.1:8000/mcp",
                    }
                }
            )
            tools = await client.get_tools()
        except Exception as exc:
            updates["mcp_status"] = (
                f"MCP unavailable: {exc.__class__.__name__}: {exc}"
            )
            updates["agent_status"] = "local fallback"
            return updates

        tool_names = {tool.name for tool in tools}
        updates["mcp_status"] = "connected"
        updates["mcp_tools"] = sorted(tool_names)

        try:
            if state["use_rag"]:
                rag_tools = [
                    tool for tool in tools if tool.name == "ask_cis_windows11"
                ]
                if rag_tools:
                    retrieval_agent = create_agent(
                        model=agent_model,
                        tools=rag_tools,
                        system_prompt="You are the Retrieval Agent. Use the CIS RAG tool when needed.",
                    )
                    rag_result = await retrieval_agent.ainvoke(
                        {
                            "messages": [
                                {"role": "user", "content": state["query"]}
                            ]
                        }
                    )
                    rag_answer = extract_agent_answer(rag_result)
                    if rag_answer:
                        updates["rag"] = rag_answer

            if state["use_cve"]:
                cve_tools = [
                    tool for tool in tools if tool.name == "lookup_cve"
                ]
                if cve_tools:
                    threat_agent = create_agent(
                        model=agent_model,
                        tools=cve_tools,
                        system_prompt="You are the Threat Agent. Look up relevant CVEs.",
                    )
                    cve_result = await threat_agent.ainvoke(
                        {
                            "messages": [
                                {"role": "user", "content": state["query"]}
                            ]
                        }
                    )
                    cve_answer = extract_agent_answer(cve_result)
                    if cve_answer:
                        updates["cves"] = cve_answer

            validator_agent = create_agent(
                model=agent_model,
                tools=[],
                system_prompt=(
                    "You are the Validator Agent. Combine evidence and clearly "
                    "label recommended controls, threat context, uncertainties, "
                    "and validation steps."
                ),
            )
            validation_prompt = (
                f"Query:\n{state['query']}\n\n"
                f"RAG:\n{updates.get('rag', state.get('rag', ''))}\n\n"
                f"CVEs:\n{updates.get('cves', state.get('cves', ''))}"
            )
            validation_result = await validator_agent.ainvoke(
                {
                    "messages": [
                        {"role": "user", "content": validation_prompt}
                    ]
                }
            )
            final_answer = extract_agent_answer(validation_result)
            if final_answer:
                updates["final"] = final_answer
            updates["agent_status"] = "MCP agents invoked"
            print("=*="*50)
            print("\nValidation Response\n")
            print(updates)
        except Exception as exc:
            updates["agent_status"] = (
                f"Agent invocation failed: {exc.__class__.__name__}: {exc}"
            )

        return updates
