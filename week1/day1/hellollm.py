from cmd import PROMPT
from http import client
import os
from pathlib import Path
from pyexpat import model
from urllib import response
from dotenv import load_dotenv
from groq import Groq


load_dotenv()
my_api_key= os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError("No API key")

client=Groq(api_key=my_api_key)

model="openai/gpt-oss-120b"

role="user"

prompt="What is AI?"

message={
    "role": role,
    "content":prompt
}

messages = [message]

response=client.chat.completions.create(model=model,messages=messages)
print(response)
print("###############################")
answer = response.choices[0].message.content
print(answer)
