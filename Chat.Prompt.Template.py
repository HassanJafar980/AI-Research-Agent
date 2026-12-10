import os
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate



load_dotenv()

# ==========================================================
# Create Gemini LLM
# ==========================================================

llm = ChatGoogleGenerativeAI(
    model="gemini-3.6-flash",
    temperature=0.7,
    google_api_key=os.getenv("GOOGLE_API_KEY")
)


# Step 1: Build a chat template -> tuples of (role, message)
chat_template = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant that replies in a friendly tone."),
    ("human", "Tell me a fun fact about {subject}. in ROMAN URDU language"),
])

# Step 2: Format the template with values -> produces a list of messages
messages = chat_template.format_messages(subject="Russian Girl")

print("----- Generated Messages -----")
for m in messages:
    # print each message's type (SystemMessage/HumanMessage) and content
    print(f"{m.type}: {m.content}")

response = llm.invoke(messages)

print("\n----- LLM Response -----")
print(response.text)