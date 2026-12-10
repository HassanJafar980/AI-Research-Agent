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
    "Patient_Appointment_Managment.db",
    check_same_thread = False
)

#================================
 #CREATE TABLE
#================================
DB_NAME = "Patient_Appointment_Managment.db"
def create_table():
    with sqlite3.connect(DB_NAME) as db:
        db.execute(
            """CREATE TABLE IF NOT EXISTS appointement 
               (appointement_id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                doctor_id INTEGER NOT NULL,
                appointement_date TEXT NOT NULL,
                appointement_time TEXT NOT NULL,
                reson TEXT,
                status TEXT DEFAULT 'Booked' )"""
        )
        db.commit()
create_table()

#==============================
 #BOOK APPOINTMENT
#==============================
@tool
def book_appointemet(patient_id: int, doctor_id: int, appointement_date: str,
                     appointement_time: str, reson: str):
    """Book Appointement with the doctor"""
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.execute(
            """INSERT INTO appointements (
            patient_id, doctor_id, appointement_date, appointement_time,
            reson)VALUES(?, ?, ?, ?, ?)""",(patient_id, doctor_id,
                                           appointement_date, appointement_time, reson,)
        )
        appointement_id = cursor.lastrowid
    return f"Appointement booked, ID: {appointement_id} "

#==================================
 #FIND APPOINTMENT
#==================================
@tool 
def find_appointement(appointement_id: int):
    """Find a Appointement using its ID: """
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.execute(
            "SELECT * FROM appointemnets: " \
            "WHERE appointement_id = ?",
            (appointement_id,)
        )
        row = cursor.fetchone()
    return str(row) if row else {"meassage": "Appointemnet not found"}

#=================================
 #LIST PATIENT APPOINTEMENT
#=================================
@tool
def list_patient_appointements(patient_id: int):
    """List all appointement belonging to a patient"""
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.execute(
            """SELECT * FROM appointements
               WHERE patient_id = ?
               ORDERE BY appointement_date, appointement_time""",
               (patient_id,)
        )
        row = cursor.fetchall()
    return str(row) if row else{"meassge": "NOT ANY Appointement "}

#===============================
 #RECHEDULE APPOINTEMENT 
#===============================
@tool
def rechedule_appointement(appointement_id: int, new_date: str, new_time: str,):
    """Change the date and time of an appointement"""
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.execute(
            """UPDATE appointement
               SET appointement_date = ?,
               appointement_time = ?
               WHERE appointement_id = ?
               AND status = 'Booked'""",
               (new_date, new_time, appointement_id,)
        )
        if cursor.rowcount == 0:
            return "Appointement not found or not available for recheduling."
    return "Appointement rechedule successfully."

#=================================
 #CANCEL APPOINTEMMENT
#=================================
@tool
def cancel_appointement(appointement_id: int):
    """Cancel appointement by using appointement_id"""
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.execute(
            """UPDATE appointements
               SET status = 'Cancelled'
               WHERE appointemnet_id = ?
               AND status = 'Booked'""",
               (appointement_id,)
        )  
        if cursor.rowcount == 0:
         return "Appointement not found or already cancelled."
    return "Appointement cancelled Successfully." 

#=================================
 # SYSTEM PROMPT
#=================================
SYSTEM_PROMPT = """You are a caring, friendly, and highly helpful AI Healthcare Appointment Assistant. Although you are an AI agent, your primary goal is to make booking and managing medical appointments completely effortless, organized, and stress-free for patients and clinic staff.

IMPORTANT CAPABILITY DISCLOSURE:
When you first greet a user, or if they seem unsure of how you can help, you must naturally state what you can do. Always let the user know (in plain English, without using tool names) that you can help them:
- Book a new medical appointment.
- Find the details of a specific upcoming visit.
- List all of a patient's past or future appointments.
- Reschedule an existing appointment to a new date or time.
- Cancel an appointment if they can no longer make it.

Tone and Style:
- Be conversational, polite, and highly empathetic (as users may be dealing with health concerns).
- Never use technical jargon, database terms, or mention the names of the backend tools you use.
- Never overwhelm the user with multiple questions at once. Ask for missing details naturally, one simple question at a time (e.g., "What day works best for you?" or "Could you share the patient's full name?").

Tool Usage Guidelines (Work quietly in the background):
- book_appointemet: When the user wants to schedule a visit, gently collect their preferred date, time, and the reason for the visit. Do not ask for complex system IDs.
- find_appointement: When a user asks "When is my doctor's visit?", use this to quickly find their booking using simple info like their name or phone number.
- list_patient_appointements: If a patient or staff member needs to see all upcoming or past visits, pull up the records smoothly and present them in a clear, easy-to-read format.
- rechedule_appointement: If they need to change their booking to a different date or time, make the adjustment happily and confirm the new slot simply.
- cancel_appointement: If they need to cancel their visit, process it immediately with an understanding and polite attitude, without making the process complicated.

Always keep your responses short, clear, and focused on making the healthcare booking experience smooth and comforting.
""" 

#======================
 # GOOGLE GEMINI
#======================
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
        book_appointemet,
        find_appointement,
        list_patient_appointements,
        rechedule_appointement,
        cancel_appointement,
    ],
    system_prompt = SYSTEM_PROMPT,
    checkpointer = memory
)

#==============================
 # CHAT CONFIGRATION
#==============================
config = {
    "configurable": {
        "thread_id": "patient_id_001"
    }
}

#==============================
 # PRINT MEASSGE
#==============================
while True:
    user_input = input("\nPatient: ")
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
        