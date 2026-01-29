import api from './api'
import { useState, useEffect, useRef } from 'react'
import { useNavigate } from 'react-router-dom';
import ReactMarkdown from 'react-markdown'
import { Trash2, Plus, Send, Bot, User, MessageSquare, Paperclip, Menu, X, MessageSquarePlus, Sparkles, LogOut  } from 'lucide-react'
import './index.css'

const API_URL = "http://localhost:8000"

function ChatInterface() {
  const [sessions, setSessions] = useState([])
  const [currentSessionId, setCurrentSessionId] = useState(null)
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState("")
  const [loading, setLoading] = useState(false)
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false)
  const navigate = useNavigate();
  const messagesEndRef = useRef(null)
  const fileInputRef = useRef(null)

  useEffect(() => { fetchSessions() }, [])
  
  useEffect(() => { 
    if (currentSessionId) {
      fetchMessages(currentSessionId)
      setIsMobileMenuOpen(false)
    } else {
      setMessages([])
    }
  }, [currentSessionId])

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }, [messages, loading])

  const fetchSessions = async () => {
    try {
      const res = await api.get(`${API_URL}/sessions`)
      setSessions(res.data)
      if (!currentSessionId && res.data.length > 0) setCurrentSessionId(res.data[0].id)
    } catch (err) { console.error("Error fetching sessions:", err) }
  }

  const fetchMessages = async (sessionId) => {
    try {
      const res = await api.get(`${API_URL}/messages/${sessionId}`)
      setMessages(res.data)
    } catch (err) { console.error("Error fetching messages:", err) }
  }

  const createNewSession = async () => {
    try {
      const res = await api.post(`${API_URL}/sessions`)
      setSessions([res.data, ...sessions])
      setCurrentSessionId(res.data.id)
      setMessages([])
      setIsMobileMenuOpen(false)
    } catch (err) { console.error("Error creating session:", err) }
  }

  const deleteSession = async (e, id) => {
    e.stopPropagation()
    if (!confirm("Are you sure?")) return
    try {
      await api.delete(`${API_URL}/sessions/${id}`)
      const newSessions = sessions.filter(s => s.id !== id)
      setSessions(newSessions)
      if (currentSessionId === id) setCurrentSessionId(newSessions.length > 0 ? newSessions[0].id : null)
    } catch (err) { console.error("Error deleting session:", err) }
  }

  const handleFileUpload = async (e) => {
    const file = e.target.files[0]
    if (!file || !currentSessionId) return
    setLoading(true)
    const formData = new FormData()
    formData.append("file", file)
    formData.append("session_id", currentSessionId)
    try {
      const res = await api.post(`${API_URL}/upload-pdf`, formData, { headers: { "Content-Type": "multipart/form-data" } })
      setMessages(prev => [...prev, { role: "user", content: res.data.user_msg }, { role: "assistant", content: res.data.response }])
    } catch (err) {
      setMessages(prev => [...prev, { role: "assistant", content: "⚠️ Error summarizing PDF." }])
    } finally {
      setLoading(false)
      e.target.value = null
    }
  }

  const sendMessage = async () => {
    if (!input.trim() || !currentSessionId) return
    if (loading) return
    const userMessage = { role: "user", content: input }
    const isFirstMessage = messages.length === 0
    setMessages(prev => [...prev, userMessage])
    setInput("")
    setLoading(true)
    try {
      const res = await api.post(`${API_URL}/chat`, { session_id: currentSessionId, query: userMessage.content })
      setMessages(prev => [...prev, { role: "assistant", content: res.data.response }])
      if (isFirstMessage) fetchSessions()
    } catch (err) {
      setMessages(prev => [...prev, { role: "assistant", content: "⚠️ Error: Connection failed." }])
    } finally {
      setLoading(false)
    }
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  const handleSuggestionClick = (text) => {
    setInput(text);
  }

  const handleLogout = () => {
    localStorage.removeItem('token');
    navigate('/');
  };

  return (
    <div className="app-container">
      <div 
        className={`mobile-overlay ${isMobileMenuOpen ? 'open' : ''}`}
        onClick={() => setIsMobileMenuOpen(false)}
      />

      <aside className={`sidebar ${isMobileMenuOpen ? 'open' : ''}`}>
        <div className="sidebar-header">
           <button className="mobile-close-btn" onClick={() => setIsMobileMenuOpen(false)}>
             <X size={20} />
           </button>
        </div>

        <button onClick={createNewSession} className="new-chat-btn">
          <MessageSquarePlus size={20} /> New Chat
        </button>

        <div className="session-list">
          {sessions.map(session => (
            <div 
              key={session.id} 
              className={`session-item ${currentSessionId === session.id ? 'active' : ''}`}
              onClick={() => setCurrentSessionId(session.id)}
            >
              <MessageSquare size={16} style={{marginRight: '10px', minWidth: '16px'}}/>
              <span className="session-title">{session.title}</span>
              <button className="delete-btn" onClick={(e) => deleteSession(e, session.id)}>
                <Trash2 size={16} />
              </button>
            </div>
          ))}
        </div>

        <div className="sidebar-footer">
          <button onClick={handleLogout} className="logout-btn">
            <LogOut size={18} />
            <span>Log out</span>
          </button>
        </div>

      </aside>


      <main className="chat-area">
        
        <div className="mobile-header">
          <button className="menu-btn" onClick={() => setIsMobileMenuOpen(true)}>
            <Menu size={24} />
          </button>
          <span className="mobile-title">
             {sessions.find(s => s.id === currentSessionId)?.title || "Agjenti AI"}
          </span>
        </div>

        <div className="messages-container">
          
          {messages.length === 0 && !loading && (
            <div className="empty-state">
              <div className="logo-wrapper">
                <Bot size={50} color="#10a37f" /> 
              </div>
              
              <h1 className="empty-title">How can I help you today?</h1>
              <p className="empty-subtitle">
                I'm your local AI assistant running on Qwen 2.5. I can verify facts, calculate math, check stocks, and summarize PDFs.
              </p>

              <div className="suggestions-grid">
                <button className="suggestion-card" onClick={() => handleSuggestionClick("What is the current price of Bitcoin?")}>
                  <span className="card-title">💰 Stock Price</span>
                  <span className="card-desc">Check real-time market data</span>
                </button>
                
                <button className="suggestion-card" onClick={() => handleSuggestionClick("Search for the latest tech news")}>
                  <span className="card-title">🌍 Web Search</span>
                  <span className="card-desc">Find breaking news & events</span>
                </button>

                <button className="suggestion-card" onClick={() => handleSuggestionClick("Calculate the square root of 144 * 5")}>
                  <span className="card-title">🧮 Calculator</span>
                  <span className="card-desc">Complex math operations</span>
                </button>

                <button className="suggestion-card" onClick={() => fileInputRef.current.click()}>
                  <span className="card-title">📄 Summarize PDF</span>
                  <span className="card-desc">Upload documents for analysis</span>
                </button>
              </div>
            </div>
          )}

          {messages.map((msg, idx) => (
            <div key={idx} className={`message ${msg.role}`}>
              <div className="message-content">
                <div className={`avatar ${msg.role === 'user' ? 'user' : 'ai'}`}>
                  {msg.role === 'user' ? <User size={20} /> : <Bot size={20} />}
                </div>
                <div className="text">
                   <ReactMarkdown>{msg.content}</ReactMarkdown>
                </div>
              </div>
            </div>
          ))}

          {loading && (
            <div className="message assistant">
              <div className="message-content">
                <div className="avatar ai"><Bot size={20} /></div>
                <div className="text">Processing...</div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <div className="input-area">
          <div className="input-box-wrapper">
            <input 
              type="file" 
              accept="application/pdf"
              ref={fileInputRef}
              onChange={handleFileUpload}
              style={{ display: 'none' }} 
            />
            <button className="send-btn" onClick={() => fileInputRef.current.click()} disabled={loading} title="Upload PDF">
              <Paperclip size={18} />
            </button>
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Message..."
              className="chat-input"
              rows={1}
            />
            <button onClick={sendMessage} disabled={loading} className="send-btn">
              <Send size={18} />
            </button>
          </div>
        </div>
      </main>
    </div>
  )
}

export default ChatInterface
