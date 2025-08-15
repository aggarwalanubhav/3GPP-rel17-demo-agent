'use client'

import React, { useState, useRef, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Send, Upload, Loader2, X } from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter'
import { tomorrow } from 'react-syntax-highlighter/dist/cjs/styles/prism'

interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
  files?: File[]
}

interface ChatInterfaceProps {
  mode?: 'basic' | 'engineer'
}

export default function ChatInterface({ mode = 'basic' }: ChatInterfaceProps) {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [status, setStatus] = useState<string | null>(null)
  const [uploadedFiles, setUploadedFiles] = useState<File[]>([])
  const [suggestions, setSuggestions] = useState<string[]>([])
  const [includeLogs, setIncludeLogs] = useState<boolean>(true)
  const [sessionId, setSessionId] = useState<string>('')

  const messagesEndRef = useRef<HTMLDivElement>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    // Create or reuse a stable session id
    const existing = localStorage.getItem('sessionId')
    if (existing) {
      setSessionId(existing)
    } else {
      const id = crypto?.randomUUID?.() || `${Date.now()}-${Math.random().toString(16).slice(2)}`
      localStorage.setItem('sessionId', id)
      setSessionId(id)
    }
  }, [])

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleFileUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
    const files = Array.from(event.target.files || [])
    if (files.length === 0) {
      if (fileInputRef.current) fileInputRef.current.value = ''
      return
    }
    if (files.length + uploadedFiles.length > 5) {
      alert('Maximum 5 files allowed')
      if (fileInputRef.current) fileInputRef.current.value = ''
      return
    }
    setUploadedFiles(prev => [...prev, ...files])
    // Clear input so selecting same file again fires onChange
    if (fileInputRef.current) fileInputRef.current.value = ''
  }

  const removeFile = (index: number) => {
    setUploadedFiles(uploadedFiles.filter((_, i) => i !== index))
  }

  const sendMessage = async () => {
    // Allow submission with files only (no message required)
    if (!input.trim() && uploadedFiles.length === 0) return

    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: input || (uploadedFiles.length > 0 ? '📁 Uploaded files for analysis' : ''),
      timestamp: new Date(),
      files: uploadedFiles.length > 0 ? uploadedFiles : undefined
    }

    setMessages(prev => [...prev, userMessage])
    setInput('')
    setIsLoading(true)

    try {
      const formData = new FormData()
      formData.append('message', input || '')
      formData.append('mode', mode || 'basic')
      formData.append('session_id', sessionId || '')
      formData.append('include_logs', includeLogs ? 'true' : 'false')
      if (uploadedFiles.length > 0) {
        uploadedFiles.forEach((file) => {
          formData.append('files', file)
        })
      }

      const response = await fetch('http://localhost:8000/api/chat/stream', {
        method: 'POST',
        body: formData
      })

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }

      // SSE parsing
      const isProgress = (text: string) => {
        const t = text.trim().toLowerCase()
        return (
          t.startsWith('🔍') ||
          t.startsWith('🧠') ||
          t.includes('found cached results') ||
          t.startsWith('searching') ||
          t.startsWith('generating')
        )
      }

      setStatus('Starting...')
      const assistantMessageId = (Date.now() + 1).toString()
      setMessages(prev => [
        ...prev,
        {
          id: assistantMessageId,
          role: 'assistant',
          content: '',
          timestamp: new Date()
        }
      ])

      if (!response.body) {
        throw new Error('Response body is null')
      }

      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''
      let done = false

      while (!done) {
        const { value, done: readerDone } = await reader.read()
        if (value) {
          buffer += decoder.decode(value, { stream: true })

          // Process complete SSE events separated by double newlines
          let idx
          while ((idx = buffer.indexOf('\n\n')) !== -1) {
            const event = buffer.slice(0, idx)
            buffer = buffer.slice(idx + 2)

            if (event.trim().startsWith(':')) continue

            const dataLine = event
              .split('\n')
              .find((line) => line.startsWith('data:'))
            if (!dataLine) continue

            const jsonStr = dataLine.replace(/^data:\s*/, '')
            try {
              const msg = JSON.parse(jsonStr)
              if (msg.type === 'status' && typeof msg.content === 'string') {
                setStatus(msg.content)
              } else if (msg.type === 'content' && typeof msg.content === 'string') {
                setMessages(prev => prev.map(m =>
                  m.id === assistantMessageId
                    ? { ...m, content: m.content + msg.content }
                    : m
                ))
              } else if (msg.type === 'complete') {
                if (Array.isArray(msg.suggestions)) {
                  setSuggestions(msg.suggestions)
                }
                setStatus(null)
                done = true
              } else if (msg.type === 'error' && typeof msg.content === 'string') {
                setStatus(null)
                setMessages(prev => prev.map(m =>
                  m.id === assistantMessageId
                    ? { ...m, content: `❌ ${msg.content}` }
                    : m
                ))
                done = true
              }
            } catch (e) {
              console.error('Failed to parse SSE data event', e, jsonStr)
            }
          }
        }
        if (readerDone) done = true
      }
    } catch (error) {
      console.error('Error sending message:', error)
      setMessages(prev => [...prev, {
        id: (Date.now() + 2).toString(),
        role: 'assistant',
        content: `❌ Connection error: ${error instanceof Error ? error.message : 'Unknown error'}`,
        timestamp: new Date()
      }])
    } finally {
      setIsLoading(false)
      setStatus(null)
      // keep uploadedFiles? clear after submit:
      setUploadedFiles([])
    }
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  return (
    <div className="flex flex-col h-screen bg-gradient-to-br from-dark-950 via-dark-900 to-dark-800 text-white">
      {/* Header */}
      <div className="flex-shrink-0 p-4 border-b border-dark-800">
        <div className="max-w-4xl mx-auto">
          <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
            🛠️ 3GPP Rel17 AI Assistant
          </h1>
          <p className="text-gray-400 text-sm mt-1">
            {mode === 'engineer' ? 'Physical Layer Engineering Mode' : 'General 3GPP Analysis Mode'}
          </p>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4">
        <div className="max-w-4xl mx-auto space-y-6">
          <AnimatePresence>
            {messages.map((message) => (
              <motion.div
                key={message.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div className={`max-w-3xl p-4 rounded-xl ${
                  message.role === 'user'
                    ? 'bg-gradient-to-r from-blue-600 to-blue-700 text-white'
                    : 'bg-dark-800 text-gray-100 border border-dark-700'
                }`}>
                  {message.files && message.files.length > 0 && (
                    <div className="mb-3 p-2 bg-black/20 rounded-lg">
                      <p className="text-xs text-gray-300 mb-2">📁 Uploaded Files:</p>
                      {message.files.map((file, index) => (
                        <div key={index} className="text-xs text-gray-400">
                          - {file.name} ({(file.size / 1024 / 1024).toFixed(2)} MB)
                        </div>
                      ))}
                    </div>
                  )}

                  <ReactMarkdown
                    components={{
                      code({node, inline, className, children, ...props}) {
                        const match = /language-(\w+)/.exec(className || '')
                        return !inline && match ? (
                          <SyntaxHighlighter
                            style={tomorrow}
                            language={match[1]}
                            PreTag="div"
                            {...props}
                          >
                            {String(children).replace(/\n$/, '')}
                          </SyntaxHighlighter>
                        ) : (
                          <code className={className} {...props}>
                            {children}
                          </code>
                        )
                      }
                    }}
                  >
                    {message.content}
                  </ReactMarkdown>
                </div>
              </motion.div>
            ))}
          </AnimatePresence>

          {(isLoading || status) && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="flex justify-start"
            >
              <div className="bg-dark-800 p-4 rounded-xl border border-dark-700">
                <div className="flex items-center space-x-2">
                  <Loader2 className="w-4 h-4 animate-spin" />
                  <span className="text-gray-400">{status || 'Processing your query...'}</span>
                </div>
              </div>
            </motion.div>
          )}

          <div ref={messagesEndRef} />
        </div>
      </div>

      {/* Suggestions */}
      {suggestions.length > 0 && (
        <div className="flex-shrink-0 p-4 border-t border-dark-800">
          <div className="max-w-4xl mx-auto">
            <p className="text-sm text-gray-400 mb-2">💡 Suggestions:</p>
            <div className="flex flex-wrap gap-2">
              {suggestions.map((suggestion, index) => (
                <button
                  key={index}
                  onClick={() => setInput(suggestion)}
                  className="px-3 py-1 bg-dark-800 hover:bg-dark-700 rounded-full text-sm text-gray-300 border border-dark-700 transition-colors"
                >
                  {suggestion}
                </button>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Input Area */}
      <div className="flex-shrink-0 p-4 border-t border-dark-800">
        <div className="max-w-4xl mx-auto">
          {/* File Upload Area */}
          {uploadedFiles.length > 0 && (
            <div className="mb-4 p-3 bg-dark-800 rounded-lg border border-dark-700">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm text-gray-400">📁 Files ({uploadedFiles.length}/5):</span>
              </div>
              <div className="space-y-1">
                {uploadedFiles.map((file, index) => (
                  <div key={index} className="flex items-center justify-between text-xs">
                    <span className="text-gray-300">
                      {file.name} ({(file.size / 1024 / 1024).toFixed(2)} MB)
                    </span>
                    <button
                      onClick={() => removeFile(index)}
                      className="text-red-400 hover:text-red-300 ml-2"
                    >
                      <X className="w-3 h-3" />
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Controls row */}
          <div className="flex items-center mb-3 gap-4">
            <label className="flex items-center gap-2 text-sm text-gray-300">
              <input
                type="checkbox"
                checked={includeLogs}
                onChange={(e) => setIncludeLogs(e.target.checked)}
              />
              Include previously uploaded logs
            </label>
          </div>

          {/* Input Row */}
          <div className="flex items-end space-x-3">
            <div className="flex-1 relative">
              <textarea
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder={uploadedFiles.length > 0 
                  ? "Ask about the uploaded files or 3GPP Rel17..." 
                  : "Ask about 3GPP Rel17 or upload log files..."
                }
                className="w-full bg-dark-800 border border-dark-700 rounded-xl p-4 pr-12 text-white placeholder-gray-400 focus:outline-none focus:border-blue-500 resize-none"
                rows={input.split('\n').length > 3 ? input.split('\n').length : 3}
                disabled={isLoading}
              />
            </div>

            <input
              ref={fileInputRef}
              type="file"
              multiple
              accept=".log,.txt,.csv,.out"
              onChange={handleFileUpload}
              className="hidden"
            />

            <button
              onClick={() => fileInputRef.current?.click()}
              disabled={isLoading || uploadedFiles.length >= 5}
              className="p-3 bg-dark-800 hover:bg-dark-700 border border-dark-700 rounded-xl text-gray-400 hover:text-white transition-colors disabled:opacity-50"
            >
              <Upload className="w-5 h-5" />
            </button>

            <button
              onClick={sendMessage}
              disabled={isLoading || (input.trim() === '' && uploadedFiles.length === 0)}
              className="p-3 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 rounded-xl text-white transition-all disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <Send className="w-5 h-5" />
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}