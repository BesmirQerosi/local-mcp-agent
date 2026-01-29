import sqlite3
import datetime
import requests
import warnings
import yfinance as yf 
import re
from langchain_ollama import ChatOllama
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent
from pypdf import PdfReader
from typing import Dict, Any, List
import logging
from ddgs import DDGS
import math
from passlib.context import CryptContext

logger = logging.getLogger(__name__)

warnings.filterwarnings("ignore")

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")
DB_NAME = "chat_history.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                  email TEXT UNIQUE, 
                  hashed_password TEXT)''')

    c.execute('''CREATE TABLE IF NOT EXISTS sessions
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                  user_id INTEGER,
                  title TEXT, 
                  created_at TIMESTAMP,
                  FOREIGN KEY(user_id) REFERENCES users(id))''')

    c.execute('''CREATE TABLE IF NOT EXISTS messages
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                  session_id INTEGER, 
                  role TEXT, 
                  content TEXT, 
                  timestamp TIMESTAMP,
                  FOREIGN KEY(session_id) REFERENCES sessions(id))''')
    conn.commit()
    conn.close()
    

def create_user(email, password):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    hashed_pw = pwd_context.hash(password)
    try:
        c.execute("INSERT INTO users (email, hashed_password) VALUES (?, ?)", (email, hashed_pw))
        conn.commit()
        print(f"DEBUG DB: User {email} created successfully.")
        return True
    except sqlite3.IntegrityError:
        print(f"DEBUG DB: Error - Email {email} already exists.")
        return False
    except Exception as e:
        print(f"DEBUG DB: Unexpected Error: {e}")
        return False
    finally:
        conn.close()
        
def get_user_by_email(email):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT id, email, hashed_password FROM users WHERE email = ?", (email,))
    user = c.fetchone()
    conn.close()
    return user

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def create_session(user_id, title="New Chat"):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    timestamp = str(datetime.datetime.now())
    c.execute("INSERT INTO sessions (user_id, title, created_at) VALUES (?, ?, ?)", (user_id, title, timestamp))
    session_id = c.lastrowid
    conn.commit()
    conn.close()
    return session_id

def get_sessions(user_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT id, title FROM sessions WHERE user_id = ? ORDER BY id DESC", (user_id,))
    data = c.fetchall()
    conn.close()
    return data

def delete_session(session_id, user_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM messages WHERE session_id = ? AND session_id IN (SELECT id FROM sessions WHERE user_id = ?)", (session_id, user_id))
    c.execute("DELETE FROM sessions WHERE id = ? AND user_id = ?", (session_id, user_id))
    conn.commit()
    conn.close()

def update_session_title(session_id, new_title):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("UPDATE sessions SET title = ? WHERE id = ?", (new_title, session_id))
    conn.commit()
    conn.close()
            
def save_message(session_id, role, content):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    timestamp = str(datetime.datetime.now())
    c.execute("INSERT INTO messages (session_id, role, content, timestamp) VALUES (?, ?, ?, ?)",
              (session_id, role, content, timestamp))
    conn.commit()
    conn.close()

def get_messages(session_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT role, content FROM messages WHERE session_id = ? ORDER BY id", (session_id,))
    data = c.fetchall()
    conn.close()
    return [{"role": role, "content": content} for role, content in data]



@tool
def get_stock_price(ticker: str):
    """
    Gets the current stock price. 
    Input: Ticker symbol (e.g., 'TSLA' for Tesla, 'AAPL' for Apple, 'BTC-USD' for Bitcoin).
    If the user asks for a company name, try to guess the ticker.
    Returns: The price as a number string (e.g., "235.50").
    """
    print(f"--- Tool Called: Stock Price ({ticker}) ---")
    try:
        stock = yf.Ticker(ticker)
        price = stock.fast_info.last_price
        currency = stock.fast_info.currency
        return f"{price:.2f}"
    except Exception as e:
        return f"Error fetching price: {e}"

@tool
def get_current_time():
    """Returns the current date and time. 
    ONLY use this tool if the user explicitly asks for the time/date, 
    or if you need it to calculate someone's age. 
    DO NOT use this for greetings or general conversation."""
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

@tool
def calculate(expression: str):
    """
    Calculates a mathematical expression.
    Supports complex math like: 'sqrt(144) + 50', 'pow(2,3)', 'log(100)'.
    """
    print(f"--- Tool Called: Calculator ({expression}) ---")
    try:
        clean_expr = expression.replace(",", "")
        
        forbidden = ["import", "exec", "os", "sys", "open", "read", "write", "lambda"]
        if any(bad in clean_expr.lower() for bad in forbidden):
            return "Error: Unsafe expression detected."

        math_env = {k: v for k, v in math.__dict__.items() if not k.startswith("__")}
        
        result = eval(clean_expr, {"__builtins__": None}, math_env)
        
        if isinstance(result, float) and result.is_integer():
            result = int(result)
            
        return f"{result:,}"
        
    except Exception as e:
        return f"Math Error: {e}. Tip: Use 'sqrt(x)' for square root."


@tool
def search_web(query: str) -> Dict[str, Any]:
    """
    PRIMARY SEARCH TOOL. Use this for ALL factual queries including history, 
    current events, biographies, and geography. 
    This is your only source for real-world data outside of your internal weights.
    """
    logger.info(f"[WEB_SEARCH] Query received: {query}")

    try:
        results = list(DDGS().text(query, max_results=5)) 

        if not results:
            logger.warning(f"[WEB_SEARCH] No results found for: {query}")
            return {
                "success": False,
                "error": "NO_RESULTS",
                "message": "No live web results found. Try a broader query.",
                "results": []
            }

        formatted_results: List[Dict[str, str]] = []

        for r in results:
            formatted_results.append({
                "title": str(r.get("title", "No Title")),
                "snippet": str(r.get("body", "No content available")),
                "url": str(r.get("href", "#"))
            })

        logger.info(f"[WEB_SEARCH] Success: {len(formatted_results)} results retrieved.")

        return {
            "success": True,
            "query": query,
            "results": formatted_results
        }

    except Exception as e:
        logger.exception(f"[WEB_SEARCH] Critical Error during search: {e}")
        return {
            "success": False,
            "error": "SEARCH_FAILED",
            "message": "The search engine is currently unavailable.",
            "results": []
        }

@tool
def get_weather(city: str):
    """Gets weather for a city."""
    print(f"--- Tool Called: Weather ({city}) ---")
    try:
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&language=en&format=json"
        geo_resp = requests.get(geo_url).json()
        if not geo_resp.get("results"): return f"City '{city}' not found."
        lat = geo_resp["results"][0]["latitude"]
        lon = geo_resp["results"][0]["longitude"]
        weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,wind_speed_10m"
        w_data = requests.get(weather_url).json()
        temp = w_data["current"]["temperature_2m"]
        wind = w_data["current"]["wind_speed_10m"]
        return f"Weather in {city}: {temp}°C, Wind: {wind} km/h"
    except Exception as e:
        return f"Error: {str(e)}"

@tool
def save_note(content: str):
    """
    Saves a note to memory. 
    CRITICAL: Input must be the ACTUAL text/number, NOT placeholders like '[result]'.
    """
    print(f"--- Tool Called: Save Note ({content[:50]}...) ---")
    
    if "[" in content and "]" in content:
        if any(x in content.lower() for x in ["result", "value", "price", "calculate", "weather"]):
            error_msg = f"ERROR: You tried to save a placeholder '{content}'. STOP! You must put the ACTUAL NUMBER/NAME inside the note. Example: 'Value is 500', NOT 'Value is [result]'."
            print(f"--- BLOCKING BAD SAVE: {error_msg} ---")
            return error_msg

    try:
        with open("my_notes.txt", "a", encoding="utf-8") as f:
            f.write(f"[{datetime.datetime.now()}] {content}\n")
        return "Note saved successfully."
    except Exception as e:
        return f"Error: {e}"

@tool
def get_notes():
    """Reads notes."""
    try:
        with open("my_notes.txt", "r", encoding="utf-8") as f:
            return f.read()[:1000]
    except FileNotFoundError:
        return "No notes found."

def extract_text_from_pdf(pdf_file):
    pdf_reader = PdfReader(pdf_file)
    text = ""
    for page in pdf_reader.pages:
        text += page.extract_text() or ""
    return text


def get_agent_executor(model_name="qwen2.5:3b"):
    tools = [get_stock_price, search_web, get_weather, calculate, get_current_time, save_note, get_notes]

    llm = ChatOllama(model=model_name, temperature=0)
    agent_executor = create_react_agent(llm, tools)
    return agent_executor