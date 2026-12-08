import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

my_api_key = os.getenv("GROQ_API_KEY")
if not my_api_key:
    raise ValueError("No API KEY")
client = Groq(api_key = my_api_key)
model="openai/gpt-oss-120b"
prompt1 = "Hi"
prompt2 = "What is AI"
prompt3 = "What is tokenization"
prompts=[prompt1,prompt2,prompt3]
for prompt in prompts:
    message={
    "role" : "user",
    "content" : prompt
    }
    messages = [message]
    response = client.chat.completions.create(model=model,messages=messages,max_tokens=50)
    usage=response.usage
    print(f"Prompt:{prompt} --> your tokens:{usage.prompt_tokens} completion_tokens:{usage.completion_tokens} :::: Total tokens:{usage.prompt_tokens+usage.completion_tokens} :: Finish reason :{response.choices[0].finish_reason}")



# answer = response.choices[0].message.content

# print(answer)