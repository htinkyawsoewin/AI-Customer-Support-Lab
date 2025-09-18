import React, { useState, useRef, useEffect } from 'react'
import './App.css'

interface Message {
  id: string
  text: string
  sender: 'user' | 'assistant'
  timestamp: Date
  sources?: Array<{ title: string; content: string }>
  intent?: string
}

interface ChatRequest {
  message: string
  session_id?: string
  user_id?: string
  include_sources?: boolean
}

interface ChatResponse {
  response: string
  session_id: string
  timestamp: string
  sources?: Array<{ title: string; content: string }>
  intent?: string
}

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api'

function App() {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      text: 'Hello! Welcome to AI Customer Support. How can I help you today?',
      sender: 'assistant',
      timestamp: new Date(),
      intent: 'greeting'
    }
  ])
  const [inputMessage, setInputMessage] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [sessionId, setSessionId] = useState<string>()
  const [connectionStatus, setConnectionStatus] = useState<'connecting' | 'connected' | 'error'>('connecting')
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  useEffect(() => {
    // Test API connection on mount
    testConnection()
  }, [])

  const testConnection = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/health`)
      if (response.ok) {
        setConnectionStatus('connected')
      } else {
        setConnectionStatus('error')
      }
    } catch (error) {
      console.error('Connection test failed:', error)
      setConnectionStatus('error')
    }
  }

  const sendMessage = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!inputMessage.trim() || isLoading) return

    const userMessage: Message = {
      id: Date.now().toString(),
      text: inputMessage,
      sender: 'user',
      timestamp: new Date()
    }

    setMessages(prev => [...prev, userMessage])
    setInputMessage('')
    setIsLoading(true)

    try {
      const requestBody: ChatRequest = {
        message: inputMessage,
        session_id: sessionId,
        user_id: 'user123', // In production, get from auth
        include_sources: true
      }

      const response = await fetch(`${API_BASE_URL}/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestBody)
      })

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`)
      }

      const data: ChatResponse = await response.json()
      
      // Update session ID if it's new
      if (!sessionId && data.session_id) {
        setSessionId(data.session_id)
      }

      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        text: data.response,
        sender: 'assistant',
        timestamp: new Date(data.timestamp),
        sources: data.sources,
        intent: data.intent
      }

      setMessages(prev => [...prev, assistantMessage])
      
    } catch (error) {
      console.error('Error sending message:', error)
      
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        text: 'I apologize, but I\'m having trouble connecting right now. Please try again in a moment, or contact our support team for immediate assistance.',
        sender: 'assistant',
        timestamp: new Date()
      }
      
      setMessages(prev => [...prev, errorMessage])
    } finally {
      setIsLoading(false)
    }
  }

  const formatTime = (timestamp: Date) => {
    return timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
  }

  const getConnectionStatusColor = () => {
    switch (connectionStatus) {
      case 'connected': return '#10b981'
      case 'error': return '#ef4444'
      default: return '#f59e0b'
    }
  }

  const getConnectionStatusText = () => {
    switch (connectionStatus) {
      case 'connected': return 'Connected'
      case 'error': return 'Connection Error'
      default: return 'Connecting...'
    }
  }

  return (
    <div className="app">
      <div className="chat-container">
        <header className="chat-header">
          <div className="header-content">
            <h1>🤖 AI Customer Support</h1>
            <div className="connection-status">
              <div 
                className="status-dot" 
                style={{ backgroundColor: getConnectionStatusColor() }}
              ></div>
              <span>{getConnectionStatusText()}</span>
            </div>
          </div>
          {sessionId && (
            <div className="session-info">
              Session: {sessionId.substring(0, 8)}...
            </div>
          )}
        </header>

        <div className="messages-container">
          {messages.map((message) => (
            <div key={message.id} className={`message ${message.sender}`}>
              <div className="message-content">
                <div className="message-text">{message.text}</div>
                
                {message.sources && message.sources.length > 0 && (
                  <div className="message-sources">
                    <h4>📚 Sources:</h4>
                    <ul>
                      {message.sources.map((source, index) => (
                        <li key={index}>
                          <strong>{source.title}</strong>: {source.content}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
                
                <div className="message-meta">
                  {formatTime(message.timestamp)}
                  {message.intent && (
                    <span className="intent-badge">{message.intent}</span>
                  )}
                </div>
              </div>
            </div>
          ))}
          
          {isLoading && (
            <div className="message assistant">
              <div className="message-content">
                <div className="typing-indicator">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
              </div>
            </div>
          )}
          
          <div ref={messagesEndRef} />
        </div>

        <form className="message-form" onSubmit={sendMessage}>
          <div className="input-container">
            <input
              type="text"
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              placeholder="Type your message..."
              disabled={isLoading || connectionStatus === 'error'}
              className="message-input"
            />
            <button 
              type="submit" 
              disabled={!inputMessage.trim() || isLoading || connectionStatus === 'error'}
              className="send-button"
            >
              {isLoading ? '⏳' : '📤'}
            </button>
          </div>
        </form>

        <footer className="chat-footer">
          <p>Powered by Azure OpenAI GPT-4 • Secure & Private</p>
        </footer>
      </div>
    </div>
  )
}

export default App
