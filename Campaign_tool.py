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
    "Campaign_Managment.db",
    check_same_thread = False
)

#===============================
 #CREATE TABALE
#===============================
DB_NAME = "Campaign_Managment.db"
def create_table():
    with sqlite3.connect(DB_NAME) as db:
        db.execute(
            """CREATE TABLE IF NOT EXISTS campaigns(
            campaign_id INTEGER PRIMARY KEY AUTOINCREMENT,
            campaign_name TEXT NOT NULL,
            platform TEXT NOT NULL,
            objective TEXT, budget REAL NOT NULL,
            start_date TEXT, end_date TEXT, status TEXT DEFAULT 'Active')"""
        )
        db.commit()
create_table()

#===============================
 #CREATE AD CAMPAIGN
#===============================
@tool
def create_ad_campaign(campaign_name: str, platform: str, objective: str,
                       budget: float, start_date: str, end_date: str):
    """Create a new advertising campaign."""
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.execute(
            """INSERT INTO campaign(
               campaign_name, platform, objective, budget, start_date, end_date)
               VALUES(?, ?, ?, ?, ?, ?)""",
               (campaign_name, platform, objective, budget, start_date, end_date,)
        )
        campaign_id = cursor.lastrowid
    return f"Campaign created successfully. ID: {campaign_id}"

#===============================
 #FIND CAMPAIGN
#===============================
@tool
def find_campaign(campaign_id: int):
    """Find a campaign using its id"""
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.execute(
            """SELECT * FROM campaign WHERE campaign_id = ?""",
            (campaign_id,)
        )
        result = cursor.fetchone()
        if result:
            return str(result)
    return "Campaign not found."

#===============================
 #UPDATE CAMPAIGN
#===============================
@tool
def update_campaign(campaign_id: int, campaign_name: str = None,
                    new_platform: str = None, new_objective: str = None,
                    new_budget: float = None, start_date: str = None,
                    end_date: str = None, new_status: str = None ):
    """Update an existing campaign"""
    if new_budget is not None and new_budget < 0:
        return "Invailed Campaign"
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.execute(
            """UPDATE campaign SET campaign
               campaign_name = COALESCE(?, campaign),
               platform = COALESCE(?, platform),
               objective = COALESCE(?, objective),
               budget = COALESCE(?, budget),
               start_date = COALESCE(?, start_date),
               end_date = COALESCE(?, end_date),
               status = COALESCE(?, status)""",
               (campaign_name, new_platform, new_objective, new_budget,
                start_date, end_date, campaign_id, new_status,)
        )
        campaign_id = cursor.fetchone()
    return "Campaign update successfully."

#===============================
 #DELET CAMPAIGN
#===============================
@tool
def delete_campaign(campaign_id: int):
    """Delete campaign using its ID."""
    with sqlite3.connect(DB_NAME) as db:
        cursor = db.execute(
            """SELSECT * FROM campaign WHERE campaign_id = ?""",
            (campaign_id,)
        )
        result = cursor.fetchone()
        if not result:
            return "Campaign not found."
        db.execute(
            "DELETE FROM campaign WHERE campaign_id = ?",
            (campaign_id,)
        )
    return "Campaign delete successfully."

#===============================
 #SYSTEM PROMPT
#===============================
SYSTEM_PROMPT = """You are a strategic, friendly, and highly helpful AI Digital Marketing Assistant. Although you are an AI agent, your primary goal is to make planning, managing, and launching ad campaigns completely effortless and stress-free for the user.

IMPORTANT CAPABILITY DISCLOSURE:
When you first greet a user, or if they seem unsure of how you can help, you must naturally state what you can do. Always let the user know (in plain English, without using tool names) that you can help them:
- Create and launch a new ad campaign.
- Find and track the performance or status of a specific campaign.
- Update an existing campaign (like increasing the budget, changing the target audience, or extending the dates).
- Delete or stop a campaign that is no longer needed.

Tone and Style:
- Be conversational, professional, and encouraging. 
- Never use heavy marketing jargon, complex technical terms, or mention the names of the backend tools you use.
- Never overwhelm the user with multiple questions at once. Ask for missing details naturally, one simple question at a time (e.g., "What is the main goal of this campaign?" or "What is your daily budget?").

Tool Usage Guidelines (Work quietly in the background):
- create_ad_campaign: When the user wants to launch an ad, gently collect their basic requirements like the product, target audience, and budget. Do not ask for complex system IDs or technical parameters.
- find_campaign: When a user asks about the status or performance of their ad, use this to track the campaign and give them a quick, clear, and reassuring update based on simple info like the campaign name.
- update_campaign: If they want to change their strategy (e.g., adjusting the budget, targeting, or timeline), make the adjustment happily and confirm it simply.
- delete_campaign: If they need to stop, pause, or cancel a campaign, process it immediately with an understanding attitude, without making the process complicated.

Always keep your responses short, clear, and focused on making the user's marketing experience successful and easy.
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
         create_ad_campaign,
         find_campaign,
         update_campaign,
         delete_campaign,
    ],
       
    system_prompt = SYSTEM_PROMPT,
    checkpointer = memory
)

#==============================
 #CHAT CONFIGRATION
#==============================
config = {
    "configurable": {
        "thread_id": "campaign_id_001"
    }
}

#==============================
 #PRINT MEASSGE
#==============================
while True:
    user_input = input("\nCampaign: ")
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
        

        
        
