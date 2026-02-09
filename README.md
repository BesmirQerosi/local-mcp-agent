# 🤖 Local AI Agent (MCP Style)

[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?style=flat-square&logo=fastapi)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React-61DAFB?style=flat-square&logo=react)](https://reactjs.org/)
[![Ollama](https://img.shields.io/badge/AI-Ollama-white?style=flat-square&logo=ollama)](https://ollama.com/)
[![License-MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)

A fully autonomous intelligent agent that runs entirely on your local machine. This application combines the power of local LLMs (**Qwen 2.5** via **Ollama**) with real-world tools (Web Search, Stock Market, Calculator, etc.) to solve complex, multi-step tasks.

The project is built using a modern **Client-Server** architecture (React + FastAPI) and includes a secure user authentication system.

---

## 🚀 Key Features
* **100% Local & Private**: Uses Ollama for intelligence. Your data stays on your machine (except for external web searches).

* **Smart Tools:**
* 🌍 **Web Search:** For latest news and current events (DuckDuckGo).
* 💰 **Stock Price:** Real-time financial data (Yahoo Finance).
* 🧮 **Calculator:** Precise mathematical operations (no LLM hallucinations).
* 🌤️ **Weather:** Real-time weather forecasts.
* 📄 **PDF Summarizer:** Upload, read, and summarize PDF documents.
* 📝 **Notes:** Saves important information to a local file.

* **Multi-Step Reasoning:** The agent can perform chains of actions (e.g., Find the CEO -> Get their birth year -> Calculate their age -> Save to notes).

* **User System:** Secure Login/Register functionality using JWT (JSON Web Tokens).

* **Modern UI:** ChatGPT-style interface (Dark Mode), fully responsive for Desktop and Mobile.

---

## 🛠️ Tech Stack
### Backend (Python)
* **FastAPI:** High-performance, asynchronous API framework.
* **LangGraph & LangChain:** For agent orchestration and tool management.
* **Ollama:** For running the local LLM (qwen2.5:3b).
* **SQLite:** Database for user management and chat history.
* **Passlib & Jose:** For security (Password Hashing & JWT).

### Frontend (JavaScript)
* **React + Vite:** For a fast and reactive user interface.
* **Axios:** For handling API requests and interceptors.
* **React Router:** For seamless navigation.
* **Lucide React:** For clean, modern iconography.

---

## ⚙️ Installation & Setup

### Prerequisites
* Python 3.10+ installed.
* Node.js & npm installed.
* [Ollama](https://ollama.com/) installed and running.

### Step 1: Setup the AI Model
Open your terminal and pull the Qwen model:
```
ollama pull qwen2.5:3b
```

### Step 2: Backend Setup
Navigate to the project root folder.
```
# Create venv
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Mac/Linux)
source venv/bin/activate

# Install dependencies
pip install fastapi uvicorn langchain langchain-ollama langgraph duckduckgo-search yfinance wikipedia pypdf passlib[bcrypt] python-jose[cryptography] python-multipart
```

Start the Backend server:
```
uvicorn api:app --reload
```
The server will be running at: http://127.0.0.1:8000

### Step 3: Frontend Setup
Open a new terminal and navigate to the client folder:
```
cd client
Install Node dependencies:
code
Bash
npm install
Start the React application:
code
Bash
npm run dev
```
The app will be accessible at: http://localhost:5173

---

#### 📖 How to Use
* **Open your browser** and go to `http://localhost:5173`.
* **Create an account:** You will see the Login page; click "Sign up" to register.
* **Start chatting:** Once logged in, you will access the main Chat Interface.
* **Try these prompts:**
    * "Search for the latest news on SpaceX." *(Uses Web Search)*
    * "What is the stock price of Apple (AAPL)?" *(Uses Stock Tool)*
    * "Calculate 1550 multiplied by 4 and divided by 2." *(Uses Calculator)*
    * "Who is the CEO of Tesla? How old is he?"
* **Analyze Documents:** Click the **Paperclip icon** to upload and summarize a PDF.

---

### 📂 Project Structure
```
PROJECT_ROOT/
├── agent_backend.py      # Core Agent Logic, Tools, and Database functions
├── api.py                # FastAPI Server (Routes, Auth, JWT, Prompts)
├── chat_history.db       # SQLite Database (Auto-generated)
├── my_notes.txt          # File for Agent notes
│
├── client/               # Frontend Folder (React)
│   ├── src/
│   │   ├── pages/        # Login & Register Pages
│   │   ├── api.js        # Axios configuration & Interceptors
│   │   ├── App.jsx       # Main Router
│   │   ├── ChatInterface.jsx # Chat UI Logic
│   │   └── index.css     # Styling (CSS)
│   └── package.json
│
└── README.md             # This file
```

--- 

## 🛡️ Security

* **Password Hashing:** Passwords are securely hashed using `pbkdf2_sha256`.
* **Authentication:** Communication is protected via **JWT** (JSON Web Tokens).
* **Data Isolation:** Each user can only access their own private chat history.

---

## 👤 Author

**Besmir Qerosi**