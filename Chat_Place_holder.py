import os
from dotenv import load_dotenv
 
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage
 
load_dotenv()
 
# ==========================================================
# Create Gemini LLM
# ==========================================================
llm = ChatGoogleGenerativeAI(
    model="gemini-3.6-flash",
    temperature=0.7,
    google_api_key=os.getenv("GOOGLE_API_KEY"),
)
 
# Step 1: Template with a slot for history
chat_template = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant. Use the conversation history to answer."),
    MessagesPlaceholder(variable_name="chat_history"),
    ("human", "{question}"),
])
 
# Step 2: Initial conversation history
chat_history = [
    HumanMessage(content="My name is HASAAN."),
    AIMessage(content="Nice to meet you, HASAAN!"),
]
 
# Step 3: Chat loop (type 'exit' or 'quit' to stop)
print("Chat shuru! Band karne ke liye 'exit' ya 'quit' likhein.\n")
 
while True:
    new_question = input("Enter your Question: ").strip()
 
    if not new_question:
        continue  # empty input ignore karo
 
    if new_question.lower() in ("exit", "quit", "q"):
        print("Allah Hafiz!")
        break
 
    messages = chat_template.format_messages(
        chat_history=chat_history,
        question=new_question,
    )
 
    print("\n----- Full Message List Sent to Model -----")
    for m in messages:
        print(f"{m.type}: {m.content}")
 
    try:
        response = llm.invoke(messages)
    except Exception as e:
        print(f"\nError aaya: {e}\n")
        continue
 
    print("\n----- LLM Response -----")
    print(response.text)
    print()
 
    chat_history.append(HumanMessage(content=new_question))
    chat_history.append(AIMessage(content=response.text))