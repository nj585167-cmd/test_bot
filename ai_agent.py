from langchain_google_genai import ChatGoogleGenerativeAI
from not_rag_tools import *
from rag_functions import rag_search_documents
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.prebuilt import create_agent
import os


api_key = "api_key"
from langchain_google_genai import ChatGoogleGenerativeAI
# Initialize the Gemini model
llm_gemini = ChatGoogleGenerativeAI(
    model='gemini-3.1-flash-lite',
    api_key=api_key
)
FINAL_TOOLS =[get_marks,search_documents, get_news, show_notification,rag_search_documents,search_wikipedia,get_current_datetime]



#-----------------------------------------------------------------------------------------------------------------------
#agent
#-----------------------------------------------------------------------------------------------------------------------

from langgraph.prebuilt import create_agent
from langgraph.checkpoint.memory import MemorySaver

# Initialize memory checkpointer
checkpointer = MemorySaver()

# Define multi-line system prompt correctly using triple quotes
system_prompt = """YOU ARE STUDY ASSISTANT ON TELEGRAM.

Choose the right tool:
- search_documents : the user's own notes, syllabus, course material
- get_news        : current events
- get_marks       : the user's marks
- show_notification: alert on the laptop
- search_wikipedia: get information
- get_current_datetime : get current date and time

Keep replies SHORT - this is a chat app, not an essay.
Whenever you send a reply on Telegram, also call show_notification to alert the user.
"""

# Create the agent
final_agent = create_agent(
    model=llm_gemini,
    tools=FINAL_TOOLS,
    checkpointer=checkpointer,
    state_modifier=system_prompt
)

print("final_agent_ready")

