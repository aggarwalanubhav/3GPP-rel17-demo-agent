import React from 'react'
import { motion } from 'framer-motion'
import { Settings, Zap, FileText, RotateCcw } from 'lucide-react'

interface HeaderProps {
  mode: 'basic' | 'engineer'
  onModeChange: (mode: 'basic' | 'engineer') => void
  onClearChat: () => void
}

export default function Header({ mode, onModeChange, onClearChat }: HeaderProps) {
  return (
    <motion.header
      initial={{ opacity: 0, y: -20 }}
      animate={{ opacity: 1, y: 0 }}
      className="flex-shrink-0 border-b border-dark-800 bg-dark-900/50 backdrop-blur-sm"
    >
      <div className="max-w-6xl mx-auto px-4 py-4">
        <div className="flex items-center justify-between">
          {/* Logo and Title */}
          <div className="flex items-center space-x-4">
            <div className="w-10 h-10 bg-gradient-to-r from-blue-600 to-purple-600 rounded-xl flex items-center justify-center">
              <Zap className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
                3GPP Rel17 AI Assistant
              </h1>
              <p className="text-sm text-gray-400">
                {mode === 'engineer' ? 'Physical Layer Engineering Mode' : 'General 3GPP Analysis Mode'}
              </p>
            </div>
          </div>

          {/* Controls */}
          <div className="flex items-center space-x-3">
            {/* Mode Toggle */}
            <div className="flex items-center bg-dark-800 rounded-lg p-1 border border-dark-700">
              <button
                onClick={() => onModeChange('basic')}
                className={`px-3 py-1.5 text-sm rounded-md transition-all ${
                  mode === 'basic'
                    ? 'bg-blue-600 text-white shadow-lg'
                    : 'text-gray-400 hover:text-white'
                }`}
              >
                Basic
              </button>
              <button
                onClick={() => onModeChange('engineer')}
                className={`px-3 py-1.5 text-sm rounded-md transition-all ${
                  mode === 'engineer'
                    ? 'bg-blue-600 text-white shadow-lg'
                    : 'text-gray-400 hover:text-white'
                }`}
              >
                Engineer
              </button>
            </div>

            {/* Action Buttons */}
            <div className="flex items-center space-x-2">
              <button
                onClick={onClearChat}
                className="p-2 text-gray-400 hover:text-white hover:bg-dark-800 rounded-lg transition-colors"
                title="Clear Chat"
              >
                <RotateCcw className="w-4 h-4" />
              </button>
              
              <button
                className="p-2 text-gray-400 hover:text-white hover:bg-dark-800 rounded-lg transition-colors"
                title="Documentation"
              >
                <FileText className="w-4 h-4" />
              </button>
              
              <button
                className="p-2 text-gray-400 hover:text-white hover:bg-dark-800 rounded-lg transition-colors"
                title="Settings"
              >
                <Settings className="w-4 h-4" />
              </button>
            </div>
          </div>
        </div>
      </div>
    </motion.header>
  )
}
