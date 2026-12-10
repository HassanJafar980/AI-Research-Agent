import os
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.utilities import GoogleSerperAPIWrapper
from langchain_community.tools import GoogleSerperRun
from langchain_core.tools import tool
from langchain.agents import create_agent
from langgraph.errors import GraphRecursionError

# 1. Load API Keys
load_dotenv()

# 2. Connect Gemini
llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

# 3. Web Search Tool
search = GoogleSerperAPIWrapper(
    serper_api_key=os.getenv("SERPER_API_KEY")
)

web_search = GoogleSerperRun(
    api_wrapper=search
)

# 4. Fetch Page Tool
@tool
def fetch_page(url: str) -> str:
    """Fetch and extract readable text from a web page URL."""

    try:
        if not url.startswith(("https://", "http://")):
            return "Error: Invalid URL."

        response = requests.get(
            url,
            timeout=15,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        for tag in soup(["script", "style", "nav", "footer"]):
            tag.decompose()

        title = soup.title.get_text(strip=True) if soup.title else url
        content = soup.get_text(separator=" ", strip=True)

        if not content:
            return "Error: No readable content found."

        return (
            f"Source URL: {url}\n"
            f"Page Title: {title}\n"
            f"Content: {content[:10000]}"
        )

    except requests.RequestException as error:
        return f"Fetch failed: {error}"

    except Exception as error:
        return f"Unexpected fetch error: {error}"


# 5. Summarise Tool
@tool
def summarise(text: str) -> str:
    """Summarise fetched research information without inventing facts."""

    try:
        response = llm.invoke(
            "Summarise the following research information. "
            "Preserve important facts and source URLs. "
            "Do not invent information.\n\n" + text
        )

        return response.content

    except Exception as error:
        return f"Summarisation failed: {error}"


# 6. Define Tools
tools = [
    web_search,
    fetch_page,
    summarise
]

# 7. Research Agent Instructions
system_prompt = """
You are a professional Tool-Using Research Agent.

Your responsibilities:

1. Understand the user's research question.
2. Use web_search to find relevant information.
3. Select useful URLs from search results.
4. Use fetch_page to retrieve original page content.
5. Use at least two distinct tools when research is needed.
6. Use summarise to organize fetched information.
7. Base factual claims only on fetched sources.
8. Cite every factual claim using its source URL.
9. Never invent sources, facts or citations.
10. If a tool fails or returns nothing, try another
    relevant source when possible.
11. Clearly mention when information cannot be verified.
12. Provide a clean and professional research report.
"""

# 8. Create Agent
agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=system_prompt
)

# 9. User Input
question = input("Enter your Research Question: ")

# 10. Run Agent with Hard Step Budget
print("\nResearch Agent is working...\n")

try:
    result = agent.invoke(
        {
            "messages": [
                {"role": "user", "content": question}
            ]
        },
        config={
            "recursion_limit": 30
        }
    )

    print("\n========== RESEARCH REPORT ==========\n")

    final_message = result["messages"][-1]
    content = final_message.content

    if isinstance(content, str):
        print(content)
    else:
        for block in content:
            if isinstance(block, dict) and block.get("type") == "text":
                print(block.get("text", ""))

    print("\n========== RESEARCH COMPLETED ==========")

except GraphRecursionError:
    print("Step budget reached. Research stopped safely.")

except Exception as error:
    print(f"Research failed gracefully: {error}")