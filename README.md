# Google ADK Planner-Executor Research Agent

This project is a practical **Google ADK multi-agent workflow** where one agent plans the task and another agent executes it using tools.

The main goal of this project is to learn how agents can use tools, follow a structured workflow, and complete real-world tasks like web research, summarization, file reading, note saving, and local `.txt` file creation.

---

## What This Project Does

This agent can:

- Get the current date and time
- Return the current project goal
- Search the web using Tavily
- Summarize long text or search results
- Read local text files
- Create new `.txt` files locally
- Save research notes into a file
- Execute user requests using a Planner → Executor workflow

---

## Architecture

```text
User Request
   ↓
SequentialAgent
   ↓
Planner_Agent
   ↓
Creates execution plan
   ↓
Stores plan using output_key="execution_plan"
   ↓
Executor_Agent
   ↓
Reads {execution_plan}
   ↓
Executes tools step by step
   ↓
Final Response