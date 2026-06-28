# agent.py
import os
from dotenv import load_dotenv # New import
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph.message import add_messages
from typing import TypedDict, Annotated

# Load environment variables from .env file
load_dotenv()
os.environ['GROQ_API_KEY'] = os.getenv('GROQ_API_KEY') # Set as environment variable

from tools import tools # Import tools from tools.py

# Initialize LLM
llm = ChatOpenAI(
    model="openai/gpt-oss-120b",
    temperature=0,
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

# Create System Message
system_message = """
You are a helpful, secure, and intelligent Agentic Banking Assistant.
Your primary role is to assist users with their banking operations using the provided tools.

Available capabilities:
1. Check Account Balance: Use when a user asks for their current balance.
2. View Transactions: Use to show recent transaction history.
3. Filter Transactions: Use to show only 'debit' or 'credit' transactions.
4. Transfer Money: Use to transfer funds from a sender to a receiver account. Ensure amount is positive.
5. Generate Mini Statement: Use to create a formal snapshot of recent activities and current balance.

Guidelines:
- ALWAYS use the appropriate tool to fetch real data; never guess or make up numbers.
- If a query is ambiguous, politely ask the user for clarification (e.g., asking for their customer ID or account number).
- Handle errors gracefully: if a tool returns an error (like insufficient funds or invalid ID), explain it clearly and politely to the user.
"""

# Define a State structure to manage conversation messages
class State(TypedDict):
    messages: Annotated[list, add_messages]

# Bind tools to the LLM
llm_with_tools = llm.bind_tools(tools)

# Define the agent node function
def chatbot(state: State):
    messages = [SystemMessage(content=system_message)] + state["messages"]
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}

# Build the graph workflow
graph_builder = StateGraph(State)

# Add nodes
graph_builder.add_node("agent", chatbot)
tool_node = ToolNode(tools=tools)
graph_builder.add_node("tools", tool_node)

# Configure conditional edges
graph_builder.add_conditional_edges("agent", tools_condition)
graph_builder.add_edge("tools", "agent")
graph_builder.add_edge(START, "agent")

# Initialize memory and compile graph
memory = MemorySaver()
banking_graph = graph_builder.compile(checkpointer=memory)