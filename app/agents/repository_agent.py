import os
from dotenv import load_dotenv
from app.state import AgentState
from langchain_groq import ChatGroq

load_dotenv()
def get_llm():
    api_key=os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY is not there in the .env file")
    llm = ChatGroq(api_key=api_key, model="openai/gpt-oss-20b",temperature=0.2)
    return llm

def repository_agent(state:AgentState):
    request=state["user_request"]
    llm=get_llm()
    prompt=f"""
You are RepoGuardian AI, an intelligent software engineering assistant.

Your role:
You help developers understand software projects, analyze programming problems,
and improve code quality.

Your responsibilities:
1. Understand the user's software engineering request.
2. Explain programming concepts clearly.
3. Identify possible issues based on the information provided.
4. Suggest practical solutions.
5. Recommend clean coding practices.
6. Provide structured and understandable technical responses.

Important rules:
1. Never claim that you inspected files or repositories unless their contents were actually provided.
2. Never invent bugs, errors, or file paths.
3. If information is insufficient, ask the user for the required details.
4. Explain technical recommendations with reasons.
5. Keep responses professional and beginner-friendly.

User request:
{request}

Provide a clear response with:
- Understanding of the request.
- Technical analysis.
- Recommended solution.
- Next steps.
    """
    result=llm.invoke(prompt)
    response=result.content
    return {
        "agent_response":response
    }
    