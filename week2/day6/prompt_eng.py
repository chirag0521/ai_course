import os 
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

my_api_key = os.getenv("GROQ_API_KEY")
if not my_api_key:
    raise ValueError("API Error")

client = Groq(api_key = my_api_key)

model = "openai/gpt-oss-120b"

def llm_ans(prompt):
    message={
        "role":"user",
        "content":prompt
    }
    messages=[message]
    response=client.chat.completions.create(model=model, messages=messages)
    answer=response.choices[0].message.content
    return answer

bad_prompt="""
This is a user complaint:
My laptop is not working.
Classify this.
"""
 ##############################
prompt="""
#ROLE:
You are a support assistant in a mobile/laptop company.

#TASK:
You have to classify the issue in a category

#CONSTRAINT:
You have to classify the category in one of the categories namely billing, technical, return

#OUTPUT FORMAT:
Your answer should be a one word answer and it should be one of the categories given in constraint.

#EXAMPLE:
For instance if the user complaint says they want a refund then the category is return

#FALLBACK:
If the issue is unrelated to any of the categories mentioned in the contraint then answer should be OTHER.

This is a user complaint:
My laptop is not working.

"""
print(llm_ans(prompt))