
import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.agents import create_agent

from app.prompts import SYSTEM_PROMPT
from app.tools import (
    list_project_files,
    read_project_file,
    search_project_files
)

load_dotenv()

llm = ChatGroq(
    model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
    temperature=0
)

tools = [
    list_project_files,
    read_project_file,
    search_project_files
]

agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=SYSTEM_PROMPT
)

# Conversation history
conversation = []


def chat(message: str) -> str:

    conversation.append({
        "role": "user",
        "content": message
    })

    result = agent.invoke({
        "messages": conversation
    })

    # Preserve the complete conversation
    conversation.clear()
    conversation.extend(result["messages"])

    return result["messages"][-1].content


if __name__ == "__main__":

    print("DevPilot AI Software Engineer")
    print("Type 'exit' to quit.")

    while True:

        message = input("\nYou: ")

        if message.lower() == "exit":
            break

        try:
            response = chat(message)
            print("\nDevPilot:", response)

        except Exception as error:
            print("\nError:", error)
