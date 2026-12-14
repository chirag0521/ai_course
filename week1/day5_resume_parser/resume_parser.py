import os
from pathlib import Path
import time
from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel

load_dotenv()
my_api_key = os.getenv("GROQ_API_KEY")
if not my_api_key:
    raise ValueError("API Error")

client=Groq(api_key = my_api_key)
model="openai/gpt-oss-120b"


job_description ="""
Description
Job Description: Software Engineer
Job Title: Software Engineer
Department: Information Technology / Engineering
Job Type: Full-Time
Experience: 0–3 Years (Entry-Level to Mid-Level)
Employment Type: Permanent
1. Job Summary
We are looking for a skilled and motivated Software Engineer to design, develop, test, and maintain software applications. The ideal candidate should have strong programming knowledge, problem-solving abilities, and an understanding of software development methodologies.

The Software Engineer will work closely with cross-functional teams to develop scalable, reliable, and efficient software solutions that meet business requirements.
2. Key Job Responsibilities
1. Design, develop, test, and maintain software applications.
2. Write clean, efficient, reusable, and well-documented code.
3. Analyze business and technical requirements and convert them into software solutions.
4. Collaborate with developers, designers, QA engineers, and project managers.
5. Identify, troubleshoot, and resolve software bugs and technical issues.
6. Participate in code reviews and follow software development best practices.
7. Develop and integrate RESTful APIs and third-party services.
8. Optimize application performance, scalability, and security.
9. Perform unit testing, integration testing, and debugging.
10. Maintain technical documentation and development reports.
11. Participate in Agile/Scrum meetings and sprint planning.
12. Stay updated with emerging technologies, tools, and industry trends.
3. Basic Qualifications
1. Bachelor's degree in Computer Science, Information Technology, Software Engineering, or a related field.
2. Strong knowledge of at least one programming language, such as:
   - Java
   - Python
   - JavaScript
   - C++
   - C#
3. Understanding of Data Structures and Algorithms.
4. Knowledge of Object-Oriented Programming (OOP) concepts.
5. Basic understanding of HTML, CSS, and JavaScript.
6. Knowledge of databases such as MySQL, PostgreSQL, or MongoDB.
7. Understanding of software development life cycle (SDLC).
8. Familiarity with debugging, testing, and troubleshooting.
9. Good analytical and problem-solving skills.
10. Strong communication and teamwork abilities.
4. Preferred Qualifications
1. Master's degree in Computer Science or a related technical field.
2. 1–3 years of professional software development experience.
3. Experience with modern frameworks and technologies such as:
   - React.js / Angular
   - Node.js / Express.js
   - Spring Boot
   - Django / Flask
4. Knowledge of cloud platforms such as AWS, Microsoft Azure, or Google Cloud.
5. Familiarity with Git, GitHub, GitLab, or Bitbucket.
6. Experience with Docker and Kubernetes.
7. Understanding of CI/CD pipelines and DevOps practices.
8. Knowledge of REST APIs and microservices architecture.
9. Experience with Agile and Scrum methodologies.
10. Familiarity with automated testing frameworks.
11. Knowledge of application security and performance optimization.
"""
class JobDesc(BaseModel):
    role:str
    required_skills:list[str]
    preferred_skills:list[str]
    minimum_experience:float | None
    education_requirements:list[str]
    responsibilities:list[str]

JobDesc_schema = JobDesc.model_json_schema()

system_prompt = f"""
You are an expert HR assistant.
Your job is to analyze job descriptions and extract structured information from them.
Return ONLY valid JSON matching this schema : {JobDesc_schema}
IMPORTANT :
Do not return the schema itself. Do not return fields like "properties", "title" or "type".
Fill the schema with actual information extracted from the job description.
If minimum experience is not mentioned then return null.
If information for a list is missing , return an empty list.
Do not invent information
"""
user_prompt = f"""
Analyze the following job description:
{job_description}

"""
message_system={
    "role" : "system",
    "content" : system_prompt
}

message_user={
    "role" : "user",
    "content" : user_prompt
}

response_format={
    "type": "json_object"
}

messages = [message_system,message_user]

response=client.chat.completions.create(model=model, messages=messages, response_format=response_format)

answer = response.choices[0].message.content

raw_json = answer

# print(raw_json)

# job=JobDesc.model_validate_json(answer) --> directly this can be written saving all these lines
import json
job_data = json.loads(raw_json)
job = JobDesc(**job_data)

# print(job.minimum_experience)
# print(job.education_requirements)

class MatchResult(BaseModel):
    score:float
    details:dict

class Experience(BaseModel):
    company:str | None = None
    role:str | None = None
    duration:str | None = None
    description: str | None = None
    skills_used: list[str] = []

class Resume(BaseModel):
    name : str | None = None
    email: str | None = None
    phone: int | None = None
    total_experience_years : float | None = None
    skills: list[str] = []
    experience: list[Experience] = []
    education: list[str] = []
    projects: list[str] = []
    certifications: list[str] = []

resume_schema = Resume.model_json_schema()

def final_score(job,resume):
    match_schema = MatchResult.model_json_schema()
    prompt = f"""
    You are an HR recruiter.
    Compare the candidate's resume with job description.
    JOB DESCRIPTION:
    {job.model_dump_json(indent=2)}

    CANDIDATE RESUME:
    {resume.model_dump_json(indent=2)}
    Return JSON matching this schema: {match_schema}

    Give me:
    1.Candidate name
    2.Matching skills
    3.Missing important skills
    4.Whether experience requirement is met
    5.Overall match percentage from 0 to 100
    6.A short final verdict

    Keep the response concise and easy to read.
    """
    message={
        "role":"user",
        "content":prompt
    }
    messages=[message]
    response_format={
        "type":"json_object"
    }
    response = client.chat.completions.create(model=model,messages=messages,response_format=response_format)
    data = json.loads(response.choices[0].message.content)
    return MatchResult(**data)

def parse_resume(resume_text):
    system_prompt = f"""
    You are an expert resume parser.
    Extract information from the resume based on its meaning,
    not only based on exact section headings.
    Different resumes may use different headings.
    For example:
        - Experience
        - Professional Experience
        - Work History
        - Employment
        - Internships

    These may all contain relevant experience. 
    Skills may also appear in skills section , work experience , internships or projects.

    Return  ONLY valid JSON matching this schema:
    {resume_schema}
    Important Rules:
    1.Do not invent information.
    2.If a value is not available , return null.
    3.If a list has no information , return an empty list.
    4.Include internships inside experiences.
    5.Extract skills mentioned across the entire resume.

    """

    user_prompt = f"""
    Parse the following resume: {resume_text}
    """ 
    message_system={
        "role" : "system",
        "content" : system_prompt
    }
    message_user={
        "role" : "user",
        "content" : user_prompt
    }
    messages = [message_system,message_user]
    response_format={
        "type" : "json_object"
    }
    response=client.chat.completions.create(model=model,messages=messages,response_format=response_format)
    raw_output=response.choices[0].message.content
    data = json.loads(raw_output)
    resume = Resume(**data)
    return resume


from pypdf import PdfReader
from docx import Document 


def read_pdf(file_path):
    reader = PdfReader(file_path)
    text = "" 
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text = text + page_text + "\n"
    return text

def read_docx(file_path):
    document = Document(file_path)
    text = ""
    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            text += paragraph.text + "\n"

    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    text += cell.text + "\n"
    return text

def read_resume(file_path):
    if file_path.suffix.lower() == ".pdf":
        return read_pdf(file_path)
    elif file_path.suffix.lower() == ".docx":
        return read_docx(file_path)
    else:
        return None

resume_folder = Path("resumes")
all_results = []
for file_path in resume_folder.iterdir():
    if file_path.suffix.lower() not in [".pdf" , ".docx"]:
        continue
    print("\nProcessing:",file_path.name)
    resume_text = read_resume(file_path)
    parsed_resume = parse_resume(resume_text)
    time.sleep(5)
    result = final_score(job,parsed_resume)
    time.sleep(5)
    print("Score: ",result.score)
    all_results.append({
        "name" : parsed_resume.name,
        "score" : result.score,
        "details" : result.details,
        "file_path":str(file_path)
    })
all_results.sort(
    key=lambda candidate: candidate["score"],
    reverse=True
)
top_2 = all_results[:2]
worst_2 = all_results[-2:]

print("TOP 2 Candidates")
for candidate in top_2:
    print(candidate["name"],"-",candidate["score"],"%")
    print(candidate["details"])
    print(candidate["file_path"])

print("LOWEST 2 Candidates")
for candidate in worst_2:
    print(candidate["name"],"-",candidate["score"],"%")
    print(candidate["details"])
    print(candidate["file_path"])





