from http import client
import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

my_api_key = os.getenv("GROQ_API_KEY")
if not my_api_key:
    raise ValueError("No API key")

client = Groq(api_key = my_api_key)

model = "openai/gpt-oss-120b"

# SYSTEM 
role = "user"

prompt = "I love you"

message_system = {
    "role" : "system",
    "content" : "You are my loving girlfriend"
}

message = {
    "role" : role,
    "content": prompt
}

messages = [message_system,message]

# TEMPERATURE

message_system_1 = {
    "role" : "system",
    "content" : "You are a brand manager"
}

message_1 = {
    "role" :"user",
    "content" : "Suggest me a name for my food company only names"
}

messages_1 = [message_system_1,message_1]

response = client.chat.completions.create(model = model, messages = messages_1, temperature=2)

answer = response.choices[0].message.content

print(answer)