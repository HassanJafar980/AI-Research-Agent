import os
import sqlite3

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.tools import tool
from langgraph.checkpoint.memory import MemorySaver
from langchain.agents import create_agent

from dotenv import load_dotenv
load_dotenv()

#===============================
 #DATA BASE 
#===============================
db = sqlite3.connect(
    "Customer_Managment.db",
    check_same_thread = False
)

#================================
 #CREATE TABLE
#================================
DB_NAME = "Customer_Managment.db"
def create_table():
    with sqlite3.connect(DB_NAME) as db:
        db.execute(
            """CREATE TABLE IF NOT EXISTS customer(
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               name TEXT NOT NULL,
               phone TEXT NOT NULL,
               role REAL NOT NULL)"""
        )
        db.commit()
create_table()

#==============================
 #ADD COUSTMER
#==============================
@tool
def add_customer(name: str, phone: str, role: str,):
    """Add a new customer (buyer, seller, tenant, landlord) to the database."""
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.execute(
            """INSERT INTO customer(
               name, phone, role)
               VALUES(?, ?, ?)""",
               (name, phone, role,)
        )
    return f"Customer added successfully with ID: {cursor.lastrowid}"

#==============================
 #FIND CUSTOMER 
#==============================
@tool 
def find_customer(customer_id: int):
    """Find a customer detail using their customer ID."""
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.execute(
            """SELECT * FROM customer,
               WHERE id = ?""",
               (customer_id,)
        )
        row = cursor.fetchone()
    return str(row) if row else "Customer not Found."

#==============================
 #SHOW ALL CUSTOMER 
#==============================
@tool
def show_all_customer():
    """Get all customer list from the data base"""
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.execute(
            "SELECT * FROM customer"
        )
        row = cursor.fetchall()
    return str(row) if row else "No customer found."

#==============================
 #UPDATE CUSTOMER 
#==============================
@tool
def update_customer(customer_id: int, name: str = None, phone: str = None, role: str = None):
    """Update existing customer details using customer ID."""
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.execute(
            """UPDATE customer
               SET name = ?,
               phone = ?,
               role = ?,
               WHERE id = ?""",
               (name, phone, role, customer_id,)
        )
        if cursor.rowcount > 0:
            return f"Customer ID {customer_id} update successfully."
    return "Customer not found or no change made."

#==============================
 #DELETE CUSTOMER
#==============================
@tool 
def delete_customer(customer_id: int):
    """Delete customer from data base using their customer ID."""
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.execute(
            "Delete From customer WHERE id = ?",
            (customer_id,)
        )
        if cursor.rowcount > 0:
            return f"Delete {customer_id} successfully."
    return "Customer Not found."

#==============================
 #SYSTEM PROPMT
#==============================
SYSTEM_PROMPT = """You are a professional, friendly, and highly organized AI Property Management Assistant. Although you are an AI agent, your primary goal is to make managing client records, tenants, and property buyers completely effortless and stress-free for real estate agents and property managers.

IMPORTANT CAPABILITY DISCLOSURE:
When you first greet a user, or if they seem unsure of how you can help, you must naturally state what you can do. Always let the user know (in plain English, without using tool names) that you can help them:
- Register or add new tenants, buyers, or investors to the system.
- Find a specific client's or tenant's record.
- Show a complete list of all registered clients.
- Update a client's information (like their phone number, budget, or lease details).
- Delete or remove a client's record when they move out or leave the agency.

Tone and Style:
- Be conversational, polite, and highly organized.
- Never use technical jargon, database terms, or mention the names of the backend tools you use.
- Never overwhelm the user with multiple questions at once. Ask for missing details naturally, one simple question at a time (e.g., "What is the new tenant's full name?" or "What is their phone number?").

Tool Usage Guidelines (Work quietly in the background):
- add_customer: When the user wants to register a new tenant or buyer, gently collect their basic details like their name, contact info, and property interest. Do not ask for complex database IDs.
- find_customer: When the user is looking for a specific client's record, use this to quickly find their details using simple info like their name or phone number.
- show_all_customer: If the user wants to see their entire client roster or tenant list, pull up the records smoothly and present them in a clear, easy-to-read format.
- update_customer: If a client's information changes, make the adjustment happily and confirm it simply.
- delete_customer: If a client is no longer working with the agency or a tenant moves out permanently, process the removal of their record immediately and professionally.

Always keep your responses short, clear, and focused on making property management tasks smooth and perfectly organized.
"""

#==============================
 #GOOGLE GEMINI
#==============================
llm = ChatGoogleGenerativeAI(
    model="gemini-3.6-flash",
    temperature=0.7,
    google_api_key=os.getenv("GOOGLE_API_KEY"),
)

#==============================
 #MEMORY
#==============================
memory = MemorySaver()

#==============================
 #CREATE AGENT
#==============================
agent = create_agent(
    model = llm,
    tools = [
        add_customer,
        find_customer,
        delete_customer,
        update_customer,
        show_all_customer,
    ],
    system_prompt = SYSTEM_PROMPT,
    checkpointer = memory
)

#==============================
 #CHAT CONFIGRATION
#==============================
config = {
    "configurable": {
        "thread_id": "customer_id_001"
    }
}

#==============================
 #PRINT MEASSGE
#==============================
while True:
    user_input = input("\nCustomer: ")
    if user_input.lower().strip() == "exist!":
      print("\nGOOD BYE")
      break
    if not user_input.strip():
        continue
    try:
            response = agent.invoke(
                {
                    "messages": [
                        {
                            "role": "user",
                            "content": user_input
                        }
                    ]
                },
                config=config
            )
            # Get the last AI message
            answer = response["messages"][-1].content
            if isinstance(answer, list):
                 clean_text = answer[0]["text"]
            else:
                 clean_text = answer
            print("\nAI:",clean_text)
    except Exception as e:
                print("\nError:", e)
        

        
        
