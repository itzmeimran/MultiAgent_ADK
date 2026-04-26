from dotenv import load_dotenv
from google.adk.agents import LlmAgent, SequentialAgent
from google.adk.models.lite_llm import LiteLlm
from tavily import TavilyClient
from datetime import datetime
import os

load_dotenv()


# -----------------------------
# Tools
# -----------------------------

def get_current_date_time() -> str:
    """Get current/today date and time."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def get_current_project_goal() -> str:
    """Returns the current learning goal of this project."""
    return "The goal is to learn Google ADK by building a planner and executor research assistant agent."


def simple_search(query: str) -> str:
    """Search information for the given query using Tavily."""
    try:
        client = TavilyClient()
        response = client.search(
            query=query,
            search_depth="advanced",
            max_results=5
        )
        return str(response)

    except Exception as e:
        return f"Tavily search failed: {str(e)}"


def text_summarizer(text: str) -> str:
    """Returns a detailed summary of given text."""

    if not text or not text.strip():
        return "No text provided."

    if len(text) <= 10000:
        return text

    return text[:10000] 


def create_text_file(file_name: str, content: str) -> str:
    """
    Creates a new .txt file with the given file name and content.
    """

    try:
        # Make sure file name is not empty
        if not file_name.strip():
            return "File name cannot be empty."

        # Ensure the file ends with .txt
        if not file_name.endswith(".txt"):
            file_name = file_name + ".txt"

        # Optional: store all created files inside a folder
        folder_name = "created_files"
        os.makedirs(folder_name, exist_ok=True)

        file_path = os.path.join(folder_name, file_name)

        with open(file_path, "w", encoding="utf-8") as file:
            file.write(content)

        return f"File created successfully: {file_path}"

    except Exception as e:
        return f"Error while creating file: {str(e)}"

def save_note(title: str, content: str) -> str:
    """Saves research notes into a local text file."""
    try:
        filename = "research_notes.txt"

        with open(filename, "a", encoding="utf-8") as file:
            file.write("\n\n" + "=" * 50 + "\n")
            file.write(f"Title: {title}\n")
            file.write(f"Saved At: {datetime.now()}\n\n")
            file.write(content)

        return f"Note saved successfully in {filename}"

    except Exception as e:
        return f"Failed to save note: {str(e)}"


def read_text_file(file_path: str) -> str:
    """Reads content from a local text file."""
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return file.read()[:5000]

    except FileNotFoundError:
        return f"File not found: {file_path}"

    except Exception as e:
        return f"Error reading file: {str(e)}"


# -----------------------------
# Model
# -----------------------------

model = LiteLlm(model="openai/gpt-4o-mini")


# -----------------------------
# Planner Agent
# -----------------------------

planner_agent = LlmAgent(
    name="Planner_Agent",
    model=model,
    instruction="""
You are a Planner Agent.

Your job is ONLY to create a step-by-step execution plan.
Do not execute tools.
Do not answer the user directly.

Available executor tools:
- get_current_date_time: use for current date/time.
- get_current_project_goal: use for project goal.
- simple_search: use for latest/current/web information.
- text_summarizer: use for summarizing long text or search results.
- save_note: use when user asks to save/store/write notes.
- read_text_file: use when user asks to read/explain/analyze a local text file.
- create_text_file: use when user ask to create a new .txt file in local
Rules:
- Create a practical execution plan.
- Mention the exact tool name.
- Mention clear input for each tool.
- Keep the plan short and executable.
- Return only the plan.
- Do not include final answer.

Output format:

PLAN:
1. <step>
Tool: <tool_name>
Input: <input>

2. <step>
Tool: <tool_name>
Input: <input>

FINAL_OUTPUT:
<what executor should return>
""",
    output_key="execution_plan",
)


# -----------------------------
# Executor Agent
# -----------------------------

executor_agent = LlmAgent(
    name="Executor_Agent",
    model=model,
    instruction="""
You are an Executor Agent.

You must execute the plan below step by step:

{execution_plan}

Important rules:
- Follow the plan in order.
- Use the exact tools mentioned in the plan.
- Do not stop after reading the plan.
- Do not say you cannot use tools if the tools are available.
- Do not return raw Tavily JSON.
- Convert tool outputs into a clean beginner-friendly answer.
- If save_note is used, confirm that the note was saved.
- If create_text_file is used, confirm that the note was created.
- If a tool fails, explain the error clearly.

Final response format:

RESULT:
<clean final answer>

COMPLETED TOOLS:
- <tool name>
- <tool name>
""",
    tools=[
        get_current_date_time,
        get_current_project_goal,
        simple_search,
        text_summarizer,
        save_note,
        read_text_file,
        create_text_file
    ],
)


# -----------------------------
# Root Agent: Fixed Pipeline
# -----------------------------

root_agent = SequentialAgent(
    name="researcher",
    sub_agents=[
        planner_agent,
        executor_agent,
    ],
)