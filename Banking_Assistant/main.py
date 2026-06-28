# main.py
import gradio as gr
from langchain_core.messages import HumanMessage
from agent import banking_graph # Import the compiled graph
from database import init_db # Import init_db function

# Initialize the database (this will create banking_system.db if it doesn't exist)
init_db()

def get_response(message, history):
    conf = {"configurable": {"thread_id": "gradio_session"}}
    response = banking_graph.invoke(
        {"messages": [HumanMessage(content=message)]}, conf
    )
    return response['messages'][-1].content

# Create Gradio Chat Interface
demo = gr.ChatInterface(
    fn=get_response,
    title="Agentic Banking Assistant",
    description="I am your secure and intelligent AI banking assistant. Ask me about your balance, transactions, or to transfer money.",
    examples=[
        "What is my account balance? My customer id is C1",
        "Show my last 5 transactions. My customer id is C1",
        "Show only debit transactions for customer C1",
        "Transfer 1000 from customer C1 to account ACC1002",
        "Generate my mini statement for customer C1"
    ],
    theme="soft",
    type='messages'
)

# Launch the application
if __name__ == "__main__":
    demo.launch(debug=True)