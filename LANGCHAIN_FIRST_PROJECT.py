import os

from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate

load_dotenv()



llm = ChatGoogleGenerativeAI(
    model="gemini-3.6-flash",
    temperature=0,
    GOOGLE_API_KEY=os.getenv("GOOGLE_API_KEY")
)

user_Name = input("Enter the Name ")
user_Matricmarks = input("Enter the Matric marks ")
user_Intermarks = input("Enter the Inter marks ")
user_Degree = input("Enter the degree Name ")

template = "Ask the student {Name} {Matricmarks}out of 1200 {Intermarks}out of 1200 and ask the {Degree}in which he get admission and tell merit list of lahore univresty in which his name appear in 2026"
prompt = PromptTemplate(
    input_varaibles = [user_Name, user_Matricmarks, user_Intermarks, user_Degree],
    template= template
)
final_prompt= prompt.format(Name = user_Name, Matricmarks = user_Matricmarks, Intermarks = user_Intermarks, Degree =user_Degree)
print("----- Generated Prompt -----")
print(final_prompt)

response = llm.invoke(final_prompt)

print(response.text) 
