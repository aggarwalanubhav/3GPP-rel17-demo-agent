import React from 'react'
import { motion } from 'framer-motion'
import ReactMarkdown from 'react-markdown'
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter'
import { tomorrow } from 'react-syntax-highlighter/dist/esm/styles/prism'
import { Copy, User, Bot } from 'lucide-react'

interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
  files?: File[]
}

interface MessageBubbleProps {
  message: Message
}

export default function MessageBubble({ message }: MessageBubbleProps) {
  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text)
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'} mb-6`}
    >
      <div className={`flex max-w-4xl ${message.role === 'user' ? 'flex-row-reverse' : 'flex-row'} space-x-3`}>
        {/* Avatar */}
        <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
          message.role === 'user' 
            ? 'bg-gradient-to-r from-blue-600 to-blue-700' 
            : 'bg-gradient-to-r from-purple-600 to-purple-700'
        }`}>
          {message.role === 'user' ? (
            <User className="w-4 h-4 text-white" />
          ) : (
            <Bot className="w-4 h-4 text-white" />
          )}
        </div>

        {/* Message Content */}
        <div className={`flex-1 ${message.role === 'user' ? 'mr-3' : 'ml-3'}`}>
          <div className={`p-4 rounded-xl ${
            message.role === 'user'
              ? 'bg-gradient-to-r from-blue-600 to-blue-700 text-white'
              : 'bg-dark-800 text-gray-100 border border-dark-700'
          }`}>
            {/* Files Section */}
            {message.files && message.files.length > 0 && (
              <div className="mb-3 p-3 bg-black/20 rounded-lg border border-white/10">
                <p className="text-xs text-gray-300 mb-2 font-medium">📁 Uploaded Files:</p>
                <div className="space-y-1">
                  {message.files.map((file, index) => (
                    <div key={index} className="flex items-center justify-between text-xs">
                      <span className="text-gray-400">
                        • {file.name}
                      </span>
                      <span className="text-gray-500">
                        {(file.size / 1024 / 1024).toFixed(2)} MB
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}
            
            {/* Message Text */}
            <div className="prose prose-invert max-w-none">
              <ReactMarkdown
                components={{
                  code({node, inline, className, children, ...props}) {
                    const match = /language-(\w+)/.exec(className || '')
                    return !inline && match ? (
                      <div className="relative">
                        <SyntaxHighlighter
                          style={tomorrow}
                          language={match[1]}
                          PreTag="div"
                          className="rounded-lg !bg-black/30"
                          {...props}
                        >
                          {String(children).replace(/\n$/, '')}
                        </SyntaxHighlighter>
                        <button
                          onClick={() => copyToClipboard(String(children))}
                          className="absolute top-2 right-2 p-1 bg-black/20 rounded hover:bg-black/40 transition-colors"
                        >
                          <Copy className="w-3 h-3" />
                        </button>
                      </div>
                    ) : (
                      <code className="px-1.5 py-0.5 bg-black/20 rounded text-sm" {...props}>
                        {children}
                      </code>
                    )
                  },
                  h1: ({children}) => <h1 className="text-xl font-bold mt-4 mb-2">{children}</h1>,
                  h2: ({children}) => <h2 className="text-lg font-semibold mt-3 mb-2">{children}</h2>,
                  h3: ({children}) => <h3 className="text-base font-medium mt-2 mb-1">{children}</h3>,
                  ul: ({children}) => <ul className="list-disc pl-4 space-y-1">{children}</ul>,
                  ol: ({children}) => <ol className="list-decimal pl-4 space-y-1">{children}</ol>,
                  blockquote: ({children}) => (
                    <blockquote className="border-l-4 border-blue-400 pl-4 italic text-gray-300">
                      {children}
                    </blockquote>
                  ),
                  table: ({children}) => (
                    <div className="overflow-x-auto">
                      <table className="min-w-full border border-gray-600 rounded-lg">
                        {children}
                      </table>
                    </div>
                  ),
                  th: ({children}) => (
                    <th className="border border-gray-600 px-3 py-2 bg-dark-700 font-medium">
                      {children}
                    </th>
                  ),
                  td: ({children}) => (
                    <td className="border border-gray-600 px-3 py-2">
                      {children}
                    </td>
                  )
                }}
              >
                {message.content}
              </ReactMarkdown>
            </div>
            
            {/* Copy Button */}
            <div className="flex justify-end mt-3">
              <button
                onClick={() => copyToClipboard(message.content)}
                className="text-gray-400 hover:text-gray-200 p-1 rounded transition-colors"
                title="Copy message"
              >
                <Copy className="w-4 h-4" />
              </button>
            </div>
          </div>
          
          {/* Timestamp */}
          <div className={`text-xs text-gray-500 mt-1 ${message.role === 'user' ? 'text-right' : 'text-left'}`}>
            {message.timestamp.toLocaleTimeString()}
          </div>
        </div>
      </div>
    </motion.div>
  )
}
