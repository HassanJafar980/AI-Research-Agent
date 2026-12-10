import os
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain.agents import create_agent

# Load API keys
load_dotenv()

# 1. Connect Gemini LLM
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0,
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

# 2. Create Web Search Tool
search_tool = TavilySearchResults(
    max_results=5,
    tavily_api_key=os.getenv("TAVILY_API_KEY")
)

tools = [search_tool]

# 3. System Instructions
system_prompt = """
You are an intelligent Research Agent.

Your responsibilities:

1. Understand the user's research question.
2. Use the web search tool to find relevant information.
3. Collect information from multiple sources.
4. Analyze and summarize the information.
5. Provide accurate and clear answers.
6. Include source URLs as clickable citations.
7. Never invent facts or source links.
8. If information is unavailable, clearly say so.
"""

# 4. Create Research Agent
agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=system_prompt
)

# 5. Get User Question
user_question = input("Enter your Research Question: ")

# 6. Run Agent
print("\nResearching your question...\n")

result = agent.invoke(
    {
        "messages": [
            {"role": "user", "content": user_question}
        ]
    },
    config={"recursion_limit": 15}
)

# 7. Display Final Answer
print("\n========== RESEARCH REPORT ==========\n")

final_answer = result["messages"][-1].content

print(final_answer)

print("\n========== RESEARCH COMPLETED ==========")