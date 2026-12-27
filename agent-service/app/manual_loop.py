
import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq

from langchain.messages import (
    SystemMessage,
    HumanMessage,
    ToolMessage
)

from app.tools import (
    list_project_files,
    read_project_file,
    search_project_files
)

load_dotenv()

# 1. Initialize the LLM
llm = ChatGroq(
    model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
    temperature=0
)

# 2. Register tools
tools = [
    list_project_files,
    read_project_file,
    search_project_files
]

# Map tool names to actual Python functions
tool_map = {
    tool.name: tool for tool in tools
}

# 3. Bind tools to the LLM
llm_with_tools = llm.bind_tools(tools)

SYSTEM_PROMPT = """
You are DevPilot, an AI software engineering assistant.

You can inspect software repositories using tools.

Use tools when you need actual repository information.
Never invent files or source code.

Explain your findings clearly.
"""


def run_agent(user_input: str):

    # 4. Initialize conversation messages
    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=user_input)
    ]

    max_iterations = 10

    # 5. Start the agent loop
    for iteration in range(max_iterations):

        print(f"\nAgent iteration: {iteration + 1}")

        # Send messages to LLM
        response = llm_with_tools.invoke(messages)

        # Add LLM response to conversation
        messages.append(response)

        # Check whether LLM requested a tool
        if not response.tool_calls:

            print("\nDevPilot:", response.content)
            return

        # 6. Execute requested tools
        for tool_call in response.tool_calls:

            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            tool_call_id = tool_call["id"]

            print(f"\nCalling tool: {tool_name}")
            print("Arguments:", tool_args)

            try:
                selected_tool = tool_map[tool_name]

                result = selected_tool.invoke(tool_args)

            except Exception as error:
                result = f"Tool execution failed: {error}"

            print("Tool result:", result)

            # 7. Return tool result to LLM
            messages.append(
                ToolMessage(
                    content=str(result),
                    tool_call_id=tool_call_id
                )
            )

    print("\nMaximum iterations reached.")


if __name__ == "__main__":

    print("================================")
    print("       DEVPILOT AI AGENT")
    print("================================")

    while True:

        user_input = input("\nYou: ")

        if user_input.lower() == "exit":
            break

        run_agent(user_input)
