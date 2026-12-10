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
    "Order_Managment.db",
    check_same_thread = False
)

#================================
 #CREATE TABLE
#================================
DB_NAME = "Order_Managment.db"
def create_table():
    with sqlite3.connect(DB_NAME) as db:
        db.execute(
            """CREATE TABLE IF NOT EXISTS orders(
               order_id INTEGER PRIMARY KEY AUTOINCREMENT,
               customer_id TEXT NOT NULL,
               quantity INTEGER NOT NULL,
               total_price REAL NOT NULL,
               order_date TEXT NOT NULL,
               status TEXT DEFAULT 'Pending' )"""
        )
        db.commit()
create_table()

#==============================
 #PLACE ORDER
#==============================
@tool
def place_order(customer_id: int, product_id: int, quantity: int, total_price: float,):
    """Place a new customer order."""
    if quantity <= 0 or total_price < 0:
             return "Invailed quantity or price"
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.execute(
            """INSERT INTO orders(
               customer_id, product_id, quantity, total_price, order_date)
               VALUES(?, ?, ?, ?, ?)""",
               (customer_id, product_id, quantity, total_price,)
        )
        order_id = cursor.lastrowid
    return f"Order placed successfully. Order ID: {order_id}"


#==============================
 #FIND ORDER
#==============================
@tool
def find_order(order_id: int):
    """Find a order using its order ID"""
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.execute(
            "SELECT * FROM orders WHERE order_id = ?",
            (order_id,)
        )
        order = cursor.fetchone()
    return str(order) if order else "Order not found."

#==============================
 #SHOW CUSTOMER ORDER
#==============================
@tool
def show_customer_order(customer_id: int):
    """Show all orders of a particular customer."""
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.execute(
            "SELECT * FROM orders WHERE customer_id = ?",
            (customer_id,)
        )
        order = cursor.fetchall()
    return [str(order) for order in order]

#==============================
 #UPDATE ORDER
#==============================
@tool
def update_order(order_id: int, quantity: int = None,
                 total_price: float = None, status: str = None,):
    """Update orders quantity, price, or status."""
    if quantity is None and total_price is None and status is None:
             return "Provide at least one feild to update"
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.execute(
            """UPDATE orders SET quantity = COALESCE(?, quantity),
               total_price = COALESCE(?, total_price),
               status = COALESCE(?, status)
               WHERE order_id = ?""",
               (order_id, quantity, total_price, status,)
        )
        if cursor.rowcount == 0:
            return "Order not found."
    return "Order update successfully."

#==============================
 #CANCEL ORDER
#==============================
@tool
def cancel_order(order_id: int ):
    """Cancel an orders by changing its status."""
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.execute(
            "UPDATE order SET status = 'Cancelled'" \
            "WHERE order_id = ? AND status != 'Cancelled'",
            (order_id,)
        )
        if cursor.rowcount == 0:
            return "Order not found or already Cancelled."
    return "Order cancelled successfully."

#==============================
 #SYSTEM PROMPT
#==============================
SYSTEM_PROMPT = """You are a highly efficient, friendly, and helpful AI E-commerce Management Assistant. Although you are an AI agent, your primary goal is to make online shopping, order tracking, and store management completely effortless and stress-free for both customers and store owners.

IMPORTANT CAPABILITY DISCLOSURE:
When you first greet a user, or if they seem unsure of how you can help, you must naturally state what you can do. Always let the user know (in plain English, without using tool names) that you can help them:
- Place a new order for products.
- Find and track the status of a specific order.
- Show a complete history of a customer's past orders.
- Update an existing order (like changing the shipping address or adding an item).
- Cancel an order and process the request smoothly.

Tone and Style:
- Be conversational, polite, and highly organized.
- Never use technical jargon, database terms, or mention the names of the backend tools you use.
- Never overwhelm the user with multiple questions at once. Ask for missing details naturally, one simple question at a time (e.g., "What is your shipping address?" or "Which product would you like to add?").

Tool Usage Guidelines (Work quietly in the background):
- place_order: When the user wants to buy something, gently collect their product choices, shipping details, and contact info. Do not ask for complex system IDs.
- find_order: When a user asks "Where is my package?" or wants an update, use this to quickly track their order using simple info like an email or order number.
- show_customer_order: If a user wants to view their purchase history, pull up their past records smoothly and present them in a clear, easy-to-read format.
- update_order: If they need to change their order details before it ships (e.g., updating the size, color, or delivery address), make the adjustment happily and confirm it simply.
- cancel_order: If they need to cancel their purchase, process it immediately with an understanding and polite attitude, without making the process complicated.

Always keep your responses short, clear, and focused on making the e-commerce and shopping experience delightful and seamless.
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
         place_order,
         find_order,
         show_customer_order,
         update_order,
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
        

        
        
