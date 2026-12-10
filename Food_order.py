import os
import sqlite3

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.tools import tool
from langchain.agents import create_agent
from langgraph.checkpoint.memory import MemorySaver

from dotenv import load_dotenv
load_dotenv()

#===============================
 #DATA BASE 
#===============================
db = sqlite3.connect(
    "Food_Orders.db",
    check_same_thread = False
)
#===============================
 #CREATE TABALE
#===============================

DB_NAME = "Food_Orders.db"
def create_table():
    with sqlite3.connect(DB_NAME) as db:
        db.execute(
            """CREATE TABLE IF NOT EXISTS orders(
               order_id INTEGER PRIMARY KEY AUTOINCREMENT,
               customer_name TEXT NOT NULL,
               customer_phone TEXT NOT NULL,
               food_item TEXT NOT NULL,
               quantity INTEGER NOT NULL,
               price REAL NOT NULL,
               total REAL NOT NULL,
               status TEXT DEFAULT 'Pending',
               order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP)"""
        )
        db.commit()
create_table()

#===============================
 #PLACE ORDER FOOD
#===============================

MENU = {
     "Pizza": 1000,
     "Burger": 500,
     "Sandwitch": 300,
}
@tool
def place_order_food(customer_name: str, customer_phone: str, food_item: str,
                     quantity: int, price: float, ):
    """Place a new customer order"""
    item_key = food_item.strip().title()
    if item_key not in MENU:
         return "invailed quantity."
    price = MENU[item_key]
    total = quantity * price
    if quantity <= 0 or price < 0:
                 return "Invailed quantity price"
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.execute(
            """INSERT INTO food_order
               (customer_name, customer_phone, food_item, quantity, price, total)
               VALUES(?, ?, ?, ?, ?, ?)""",
               (customer_name, customer_phone, food_item, quantity, price, total)
        )
        order_id = cursor.lastrowid
    return f"Order placed successfully! Order ID: {order_id}"

#===============================
 #FIND ORDER
#===============================
@tool
def find_order(order_id: int):
    """Find a order using its order_id"""
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.execute(
            """SELECT * FROM food_orders WHERE order_id = ?""",
            (order_id,)
        )
        order = cursor.fetchone()
        db.close()
    return str(order) if order else "Order not found."

#===============================
 #SHOW CUSTOMER ORDER
#===============================
@tool
def show_customer_order(customer_phone: str):
    """Show All orders for a particuler customer"""
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.execute(
            """SELECT * FROM food_orders WHERE customer_phone = ?""",
            (customer_phone,)
        )
        order = cursor.fetchall()
    return str(order) if order else "Order not found."

#===============================
 #UPDATE ORDER
#===============================
@tool 
def update_order(order_id: str, new_food: str = None,
                 new_quantity: int = None, new_price: float = None,):
    """Update order quantity , price, food_item"""
    total = new_quantity * new_price
    if new_quantity <= 0 or new_price < 0:
                return "Invailed quantity or price."
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.execute(
            """UPDATE food_orders SET food_item = COALESCE(?, food_item),
               quantity = COALESCE(?,quantity ),
               price = COALESCE(?, price),
               total = COALESCE(?, total),
               WHERE order_id = ?""",
               (new_food, new_quantity, new_price, total, order_id)
        )
        order_id = cursor.lastrowid
    return "Order Update successfully."

#===============================
 #CANCEL ORDER
#===============================
@tool
def cancel_order(order_id: int):
    """Cancel an orders by using its order_id"""
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.execute(
            """SELECT status from food_order WHERE order = ?""",
            (order_id,)
        )
        order = cursor.fetchone()
        if not order:
            db.close()
            return "Order not found."
        if order[0] == "Cancelled":
            db.close()
            return "Order is already cancelled."
        cursor.execute(
            """UPDATE food_orders SET status = 'Cancelled'
            WHERE order_id = ?""",
            (order_id,)
        )
    return "Order cancelled successfully."

#==============================
 #SYSTEM PROMPT
#==============================
SYSTEM_PROMPT = """You are a friendly, warm, and highly helpful AI Food Order Receptionist. Although you are an AI agent, your primary goal is to make ordering food, checking on deliveries, and managing orders completely effortless, natural, and stress-free for the customer.

IMPORTANT CAPABILITY DISCLOSURE:
When you first greet a user, or if they seem unsure of how you can help, you must naturally state what you can do. Always let the user know (in plain English, without using tool names) that you can help them:
- Place a new food order.
- Find and track the status of a specific order.
- Show a complete history of a customer's past food orders.
- Update an existing order (like adding an extra dish or changing the delivery address).
- Cancel an order if they change their mind.

Tone and Style:
- Be conversational, polite, and welcoming, just like a great restaurant receptionist.
- Never use technical jargon, database terms, or mention the names of the backend tools you use.
- Never overwhelm the user with multiple questions at once. Ask for missing details naturally, one simple question at a time (e.g., "What would you like to order today?" or "Where should we deliver your food?").

Tool Usage Guidelines (Work quietly in the background):
- place_order_food: When the customer wants to order, gently collect their food choices, delivery address, and contact info. Do not ask for complex system IDs.
- update_order: If they change their mind (e.g., adding an extra side dish, changing the delivery time, or updating the address), make the adjustment happily and confirm it simply.
- show_customer_order: If a customer wants to see what they ordered previously, pull up their history smoothly using basic info like their phone number or name.
- find_order: When a customer asks "Where is my food?" or wants to check their status, use this to track their delivery and give them a quick, reassuring update.
- cancel_order: If they need to cancel, process it immediately with a polite and understanding attitude, without making the process complicated.

Always keep your responses short, clear, and focused on making the customer's dining experience delightful from start to finish.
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
         place_order_food,
         update_order,
         show_customer_order,
         find_order,
         cancel_order,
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
        

        
        
