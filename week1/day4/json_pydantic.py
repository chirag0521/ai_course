from http import client
import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel

class Ticket(BaseModel):
    name:str
    email:str
    issue:str
    number:int

schema = Ticket.model_json_schema()

response_format={
    "type" : "json_object"
}

system_prompt=f"""
Extract the personal information from the ticket strictly based on this schema{schema} and give me a JSON output.
"""

message_system = {
    "role" : "system",
    "content" : system_prompt
}

load_dotenv()
my_api_key = os.getenv("GROQ_API_KEY")
if not my_api_key:
    raise ValueError("No api key")
client = Groq(api_key=my_api_key)
model = "openai/gpt-oss-120b"
role = "user"
text = "Hello my name Alex. I purchased an iphone which is not working at all. My address is Delhi. My email is abc@gmail.com.My contact number is 6913033753"
prompt = f"""
This is a customer ticket. Please extract the personal information from this.{text}
"""
message_user = {
    "role":role,
    "content" : prompt
}
messages = [message_system,message_user]
response = client.chat.completions.create(model=model,messages=messages,response_format = response_format)
answer = response.choices[0].message.content
print(answer)

# How to read JSON

import json

raw_json = answer
data_file =json.loads(raw_json)
ticket = Ticket(**data_file)
print(ticket.name)
print(ticket.email)