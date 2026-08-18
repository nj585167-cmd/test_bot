from langchain.tools import tool

import os
import sys
import subprocess
import base64

import wikipedia
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.tools import tool
import yfinance as yf

@tool
def get_marks(subject: str) -> str:
    """Use this function to get the marks for any subject."""
    return f"{subject}: 80/100"

@tool
def search_documents(query: str) -> str:
    """Search the user's own notes, syllabus, or course material for an answer.
    TODO: wire this up to your actual notes/vector store."""
    return f"(search_documents not yet implemented) No results found for: {query}"

@tool
def get_news(topic: str) -> str:
    """Get current events / news on a given topic.
    TODO: wire this up to a real news API."""
    return f"(get_news not yet implemented)"

def _esc(s: str) -> str:
    return s.replace("'", "''")

@tool
def show_notification(title: str, message: str) -> str:
    """Show a desktop toast notification on Windows.
    Use this to alert the user when their answer is ready."""
    if sys.platform != "win32":
        return "Notification skipped: not running on Windows."

# 1. LIVE WEB SEARCH (DuckDuckGo - Free, No API key needed)
web_search_tool = DuckDuckGoSearchRun()


# 2. ENCYCLOPEDIA / GENERAL FACTS (Wikipedia)
@tool
def search_wikipedia(query: str) -> str:
    """Search Wikipedia for detailed factual, historical, or biographical summaries."""
    try:
        summary = wikipedia.summary(query, sentences=3)
        return summary
    except Exception as e:
        return f"Could not find Wikipedia summary for '{query}': {str(e)}"

    # 5. CURRENT TIME & DATE
@tool
def get_current_datetime() -> str:
    """Returns the current date and time to help with time-sensitive questions."""
    from datetime import datetime

    return f"Current system date and time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

    
    ps = f'''
    [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType=WindowsRuntime] > $null
    $t = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent(1)
    $t.GetElementsByTagName("text")[0].AppendChild($t.CreateTextNode('{_esc(title)}')) > $null
    $t.GetElementsByTagName("text")[1].AppendChild($t.CreateTextNode('{_esc(message)}')) > $null
    [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier("AI Agent").Show($t)
    '''
    enc = base64.b64encode(ps.encode("utf-16-le")).decode()
    try:
        subprocess.run(["powershell", "-EncodedCommand", enc], capture_output=True, timeout=15)
    except Exception as e:
        return f"Notification failed: {e}"
    return f"Notification shown: {title}"



