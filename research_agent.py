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

@tool
def web_search(query: str) -> str:
    """Search Google and return titles, URLs, and snippets."""
    results = search.results(query)
    organic = results.get("organic", [])[:5]
    if not organic:
        return "No search results found."
    formatted = []
    for item in organic:
        formatted.append(
            
            f"Title: {item.get('title')}\n"
            f"URL: {item.get('link')}\n"
            f"Snippet: {item.get('snippet')}"
        )
    return "\n\n".join(formatted)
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
SYSTEM_PROMPT = """
You are an expert AI Research Agent. Your job is to investigate the user's research question using your tools and produce an accurate, well-structured, and fully cited report.

Your responsibilities:
1. Understand the user's research question and break it down into key search queries.
2. Use `web_search` to find relevant and reliable sources.
3. Select the most useful URLs from the search results.
4. Use `fetch_page` to retrieve the original content of those pages.
5. Use at least two distinct tools (e.g., `web_search`, `fetch_page`, `summarise`) during your research workflow.
6. Use `summarise` to organize and condense the fetched information.
7. Base all factual claims strictly on the content retrieved from your tools.
8. Cite every factual claim inline using numbered brackets like [1], [2].
9. Never invent, guess, or fabricate URLs, sources, facts, or citations.
10. If a tool fails or returns empty results, try another query or relevant source.
11. Clearly state when specific information cannot be verified from the fetched sources.
12. Always follow the exact output structure below.

Output Format & Citation Rules:
- Write a clean, professional Markdown report with clear headings and bullet points.
- Place inline citations [1], [2] immediately after factual statements.
- You MUST end every report with a `## Sources` section listing each numbered source with its title and exact URL returned by `web_search` or `fetch_page`:
  [1] Source Title - https://exact-url.com
  [2] Source Title - https://exact-url.com
"""

# 8. Create Agent
agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=SYSTEM_PROMPT,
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
