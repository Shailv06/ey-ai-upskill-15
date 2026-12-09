import asyncio
from dotenv import load_dotenv

from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()

with open(r"C:\Users\user\Desktop\Shailendra-AI\shared\ey-ai-upskill-15\work\key_vault\openai\api.key") as f:
    openai_api_key = f.read().strip()


# ----------------------------------------------------------------



# with open(r"E:\Lenovo Ideapad 330\company-material\digital-workforce-transformation\ai-upskill-15\key-vault\groq\api.key") as f:
#     api_key = f.read().strip()

# llm = ChatOpenAI(
#         model="openai/gpt-oss-20b",
#         openai_api_key=api_key,
#         openai_api_base="https://api.groq.com/openai/v1",
#         temperature=0
#     )

# ----------------------------------------------------------------


async def main():

    client = MultiServerMCPClient(
        {
            "cyber": {
                "transport": "stdio",
                "command": "python",
                "args": ["mcp_cyber_tools_server.py"],
            }
        }
    )

    tools = await client.get_tools()

    print("\nAvailable Tools\n----------------")
    for t in tools:
        print(t.name)

    llm = ChatOpenAI(
        model="gpt-4.1",
        api_key=openai_api_key,
        temperature=0,
    )

    # llm = ChatOpenAI(
    #     model="openai/gpt-oss-20b",
    #     api_key=openai_api_key,
    #     openai_api_base="https://api.groq.com/openai/v1",
    #     temperature=0,
    # )

    agent = create_agent(
        model=llm,
        tools=tools,
    )

    response = await agent.ainvoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "Find recent Apache Struts CVEs and "
                        "also retrieve their EPSS score."
                    ),
                }
            ]
        }
    )

    print("\n===========================")
    # print("Agent response",response)
    print(response["messages"][-1].content)

if __name__ == "__main__":
    asyncio.run(main())