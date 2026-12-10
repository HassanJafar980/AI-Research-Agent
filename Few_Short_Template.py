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


# Step 1: Define a few examples (input -> output)
examples = [
    {"word": "happy", "antonym": "sad"},
    {"word": "tall", "antonym": "short"},
    {"word": "fast", "antonym": "slow"},
]

# Step 2: Template for how each example should be formatted
example_template = PromptTemplate(
    input_variables=["word", "antonym"],
    template="Word: {word}\nAntonym: {antonym}",
)

# Step 3: Build the FewShotPromptTemplate that joins examples + new question
few_shot_prompt = FewShotPromptTemplate(
    examples=examples,
    example_prompt=example_template,
    prefix="Give the antonym (opposite) of each word.",  # instructions on top
    suffix="Word: {input_word}\nAntonym:",                # the real question at the bottom
    input_variables=["input_word"],
)

# Step 4: Loop - keep asking for words until the user types 'quit'
while True:
    myword = input("\nEnter your word (type 'quit' to exit): ").strip()

    if myword.lower() in ("quit", "exit", "q"):
        print("Goodbye!")
        break

    if not myword:
        print("Please enter a word.")
        continue

    final_prompt = few_shot_prompt.format(input_word=myword)
    print("----- Generated Few-Shot Prompt -----")
    print(final_prompt)

    response = llm.invoke(final_prompt)
    print("\n----- LLM Response -----")
    print(response.text)