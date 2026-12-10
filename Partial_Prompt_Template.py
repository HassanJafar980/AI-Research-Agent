from datetime import date
import os
from langchain_core.prompts import FewShotPromptTemplate, PromptTemplate
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-3.6-flash",
    temperature=0.7,
    google_api_key=os.getenv("GOOGLE_API_KEY")
)


# Step 1: Full template - with two variables
template = PromptTemplate(
    input_variables=["today", "question"],
    template="Today's date is {today}. Answer the user's question: {question}",
)

# Step 2: Permanently fix "today" (partial)
partial_template = template.partial(today=str(date.today()))

# Now partial_template only needs "question", not "today"
print("Remaining variables needed:", partial_template.input_variables)

# Step 3: Now just provide the question to use it (no need to pass
# the date every time)
final_prompt = partial_template.format(question="What day of the week is it?")
print("\n----- Generated Prompt -----")
print(final_prompt)

response = llm.invoke(final_prompt)
print("\n----- LLM Response -----")
print(response.text)

# LESSON: Partial prompts keep the code clean -> we don't
# need to pass repeated/fixed values over and over.
