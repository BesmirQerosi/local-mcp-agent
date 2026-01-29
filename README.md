🤖 Local AI Agent (MCP Style)

A fully autonomous intelligent agent that runs entirely on your local machine. This application combines the power of local LLMs (Qwen 2.5 via Ollama) with real-world tools (Web Search, Stock Market, Calculator, etc.) to solve complex, multi-step tasks.

The project is built using a modern Client-Server architecture (React + FastAPI) and includes a secure user authentication system.

🚀 Key Features
100% Local & Private: Uses Ollama for intelligence. Your data stays on your machine (except for external web searches).

Smart Tools:
🌍 Web Search: For latest news and current events (DuckDuckGo).
💰 Stock Price: Real-time financial data (Yahoo Finance).
🧮 Calculator: Precise mathematical operations (no LLM hallucinations).
🌤️ Weather: Real-time weather forecasts.
📄 PDF Summarizer: Upload, read, and summarize PDF documents.
📝 Notes: Saves important information to a local file.

Multi-Step Reasoning: The agent can perform chains of actions (e.g., Find the CEO -> Get their birth year -> Calculate their age -> Save to notes).

User System: Secure Login/Register functionality using JWT (JSON Web Tokens).

Modern UI: ChatGPT-style interface (Dark Mode), fully responsive for Desktop and Mobile.

🛠️ Tech Stack
Backend (Python)
FastAPI: High-performance, asynchronous API framework.
LangGraph & LangChain: For agent orchestration and tool management.
Ollama: For running the local LLM (qwen2.5:3b).
SQLite: Database for user management and chat history.
Passlib & Jose: For security (Password Hashing & JWT).
Frontend (JavaScript)
React + Vite: For a fast and reactive user interface.
Axios: For handling API requests.
React Router: For navigation (Login/Register/Chat).
Lucide React: For modern, clean icons.

⚙️ Installation & Setup
Follow these steps to get the project running.
Prerequisites
Python 3.10+ installed.
Node.js & npm installed.
Ollama installed and running (Download from ollama.com).

Step 1: Setup the AI Model
Open your terminal and pull the Qwen model (or any other supported model):
code
Bash
ollama pull qwen2.5:3b

Step 2: Backend Setup
Navigate to the project root folder.
Create a virtual environment (recommended):
code
Bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

Install the required Python packages:
code
Bash
pip install fastapi uvicorn langchain langchain-ollama langgraph duckduckgo-search yfinance wikipedia pypdf passlib[bcrypt] python-jose[cryptography] python-multipart

Start the Backend server:
code
Bash
uvicorn api:app --reload
The server will be running at: http://127.0.0.1:8000

Step 3: Frontend Setup
Open a new terminal and navigate to the client folder:
code
Bash
cd client
Install Node dependencies:
code
Bash
npm install
Start the React application:
code
Bash
npm run dev
The app will be accessible at: http://localhost:5173

📖 How to Use
Open your browser and go to http://localhost:5173.
You will see the Login page. Click "Sign up" to create a new account.
Once logged in, you will access the main Chat Interface.
Try these prompts:
"Search for the latest news on SpaceX." (Uses Web Search)
"What is the stock price of Apple (AAPL)?" (Uses Stock Tool)
"Calculate 1550 multiplied by 4 and divided by 2." (Uses Calculator)
"Who is the CEO of Tesla? How old is he?"
Click the Paperclip icon to upload and summarize a PDF.

📂 Project Structure
code
Text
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

🛡️ Security
Passwords are securely hashed using pbkdf2_sha256.
Communication between Frontend and Backend is protected via JWT (JSON Web Tokens).
Data isolation: Each user can only access their own chat history.

🤝 Contributing
This is an Open Source project. Feel free to Fork the repo and add new tools or features!
Author: [Besmir Qersosi]
Version: 1.0.0