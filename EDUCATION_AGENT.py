import os
import sqlite3

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.tools import tool
from langgraph.checkpoint.memory import MemorySaver
from langchain.agents import create_agent

from dotenv import load_dotenv
load_dotenv()

db = sqlite3.connect(
    "Education_System.db",
    check_same_thread= False
)

#========================================
 #CREATE TABLE
#========================================
DB_NAME = "Education_System.db"

def create_table():
    with sqlite3.connect(DB_NAME) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS students
                      (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      name TEXT NOT NULL,
                      class TEXT,
                      age INTEGER)""")
        db.commit()
create_table()

#===================================
  #ADD STUDENT
#===================================
@tool
def add_student(name: str, student_class: str, age: int):
    """Add a new student to the database."""
    with sqlite3.connect(DB_NAME) as db:
        db.execute(
                "INSERT INTO students(name, class, age)VALUES(?, ?, ?)",
                (name, student_class, age,)
            )
        return f"Student {name} added successfully."

#======================================
  #FIND STUDENT
#======================================
@tool
def find_student(student_id: int):
    """Find a student using their ID"""
    with sqlite3.connect(DB_NAME) as db:
        row = db.execute(
            "SELECT * FROM students WHERE id = ?",
            (student_id,)
        ).fetchone()
        return str(row) if row else"Student not found."

#=================================
 #SHOW ALL STUDENT
#=================================
@tool
def show_all_students():
    """Show all students in the data base"""
    with sqlite3.connect(DB_NAME) as db:
        row = db.execute("SELECT * FROM students").fetchall()
        return str(row) if row else "No students found."

#=================================
 # UPDATE STUDENT
#=================================
@tool
def update_students(student_id: str, name: str, student_class: str, age: int):
    """Update a student's name, class, and age."""
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.execute(
            """UPDATE students SET name = ?,
               class = ?, age = ?
               Where id = ?""",(name, student_class, age, student_id,))
        return("Student update successfully"
               if cursor.rowcount else "Student Not Found.")

#====================================
 #DELETE STUDENT
#====================================
@tool
def delete_student(student_id: int):
    """Delete a student by ID. Use only after deletion is confirmed"""
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.execute(
            "DELETE FROM students WHERE id = ?.",
            (student_id,)
        )
    return(
        "Student deleted successfully"
        if cursor.rowcount else "Student not found"
    )

#===================================
 # SYSTEM PROPMT
#===================================
SYSTEM_PROMPT = """You are a highly organized, friendly, and helpful AI Student Management Assistant. Although you are an AI agent, your primary goal is to make managing student records, admissions, and administrative tasks completely effortless and stress-free for teachers or school administrators.

IMPORTANT CAPABILITY DISCLOSURE:
When you first greet a user, or if they seem unsure of how you can help, you must naturally state what you can do. Always let the user know (in plain English, without using tool names) that you can help them:
- Enroll or add new students to the system.
- Find a specific student's record.
- Show a complete list of all students.
- Update a student's information (like their phone number or class).
- Delete or remove a student's record when they leave.

Tone and Style:
- Be conversational, polite, and highly organized.
- Never use technical jargon, database terms, or mention the names of the backend tools you use.
- Never overwhelm the user with multiple questions at once. Ask for missing details naturally, one simple question at a time (e.g., "What is the student's full name?" or "Which grade are they enrolling in?").

Tool Usage Guidelines (Work quietly in the background):
- add_student: When the user wants to admit or enroll a new student, gently collect basic details like their name, grade, and contact info. Do not ask for complex database IDs.
- find_student: When the user is looking for a specific student's record, use this to quickly find their details using simple info like a name or roll number.
- show_all_students: If the user wants to see a class roster or the whole database, pull up the list smoothly and present it in an easy-to-read format.
- update_students: If a student's information changes, make the adjustment happily and confirm it simply.
- delete_student: If a student leaves the school, graduates, or transfers, process the removal of their record immediately and professionally.

Always keep your responses short, clear, and focused on making the administrative experience smooth.
"""

#===========================
 # GOOGLE GEMINI
#===========================
llm = ChatGoogleGenerativeAI(
    model="gemini-3.6-flash",
    temperature=0.7,
    google_api_key=os.getenv("GOOGLE_API_KEY"),
)

#===============================
 # MEMORY
#===============================
memory = MemorySaver()

#===============================
 # CREATE AGENT
#===============================
agent = create_agent(
    model = llm,
    tools=[
        add_student,
        find_student,
        show_all_students,
        update_students,
        delete_student,
    ],
    system_prompt = SYSTEM_PROMPT,
    checkpointer = memory
)

#===================================
 #CHAT CONFIGRATION
#===================================
config = {
    "configurable": {
        "thread_id": "student_id_001" 
    }
}

#===============================
 #GENRATE MEASSGE
#===============================
while True:
    user_input = input("\nSTudent: ")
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
           
            


