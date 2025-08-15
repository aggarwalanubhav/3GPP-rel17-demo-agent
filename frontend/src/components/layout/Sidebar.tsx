import React from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { X, Lightbulb, TrendingUp, Clock } from 'lucide-react'

interface SidebarProps {
  isOpen: boolean
  onClose: () => void
  suggestions: string[]
  onSuggestionClick: (suggestion: string) => void
  sessionStats?: {
    totalInteractions: number
    topTopics: string[]
  }
}

export default function Sidebar({ 
  isOpen, 
  onClose, 
  suggestions, 
  onSuggestionClick,
  sessionStats 
}: SidebarProps) {
  const quickActions = [
    { icon: '📡', label: 'NR Sidelink', query: 'Explain NR sidelink enhancements in 3GPP Rel17' },
    { icon: '📍', label: 'Positioning', query: 'What are the positioning improvements in 3GPP Rel17?' },
    { icon: '📱', label: 'RedCap', query: 'Explain RedCap (Reduced Capability) devices in Rel17' },
    { icon: '🔗', label: 'IAB', query: 'What is Integrated Access and Backhaul (IAB) in Rel17?' },
    { icon: '⚡', label: 'URLLC', query: 'Describe URLLC enhancements in 3GPP Release 17' },
    { icon: '🍰', label: 'Network Slicing', query: 'Explain network slicing improvements in Rel17' },
  ]

  return (
    <AnimatePresence>
      {isOpen && (
        <>
          {/* Backdrop */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black/50 z-40"
            onClick={onClose}
          />

          {/* Sidebar */}
          <motion.div
            initial={{ x: '100%' }}
            animate={{ x: 0 }}
            exit={{ x: '100%' }}
            transition={{ type: 'spring', damping: 30, stiffness: 300 }}
            className="fixed top-0 right-0 h-full w-80 bg-dark-900 border-l border-dark-800 z-50 overflow-y-auto"
          >
            <div className="p-6">
              {/* Header */}
              <div className="flex items-center justify-between mb-6">
                <h2 className="text-lg font-semibold text-white">Quick Actions</h2>
                <button
                  onClick={onClose}
                  className="p-1 text-gray-400 hover:text-white rounded-lg transition-colors"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>

              {/* Quick Actions */}
              <div className="space-y-3 mb-8">
                <h3 className="text-sm font-medium text-gray-400 flex items-center">
                  <Lightbulb className="w-4 h-4 mr-2" />
                  Quick Topics
                </h3>
                {quickActions.map((action, index) => (
                  <button
                    key={index}
                    onClick={() => {
                      onSuggestionClick(action.query)
                      onClose()
                    }}
                    className="w-full p-3 bg-dark-800 hover:bg-dark-700 rounded-lg text-left transition-colors border border-dark-700 hover:border-blue-600"
                  >
                    <div className="flex items-center space-x-3">
                      <span className="text-lg">{action.icon}</span>
                      <span className="text-sm font-medium text-gray-200">{action.label}</span>
                    </div>
                  </button>
                ))}
              </div>

              {/* Suggestions */}
              {suggestions.length > 0 && (
                <div className="space-y-3 mb-8">
                  <h3 className="text-sm font-medium text-gray-400 flex items-center">
                    <TrendingUp className="w-4 h-4 mr-2" />
                    Personalized Suggestions
                  </h3>
                  {suggestions.map((suggestion, index) => (
                    <button
                      key={index}
                      onClick={() => {
                        onSuggestionClick(suggestion)
                        onClose()
                      }}
                      className="w-full p-3 bg-purple-900/20 hover:bg-purple-800/30 rounded-lg text-left transition-colors border border-purple-700/50"
                    >
                      <span className="text-sm text-purple-200">{suggestion}</span>
                    </button>
                  ))}
                </div>
              )}

              {/* Session Stats */}
              {sessionStats && (
                <div className="space-y-3">
                  <h3 className="text-sm font-medium text-gray-400 flex items-center">
                    <Clock className="w-4 h-4 mr-2" />
                    Session Stats
                  </h3>
                  <div className="bg-dark-800 rounded-lg p-4 border border-dark-700">
                    <div className="space-y-2">
                      <div className="flex justify-between text-sm">
                        <span className="text-gray-400">Interactions:</span>
                        <span className="text-white">{sessionStats.totalInteractions}</span>
                      </div>
                      {sessionStats.topTopics.length > 0 && (
                        <div>
                          <span className="text-xs text-gray-400">Top Topics:</span>
                          <div className="flex flex-wrap gap-1 mt-1">
                            {sessionStats.topTopics.slice(0, 3).map((topic, index) => (
                              <span
                                key={index}
                                className="px-2 py-1 bg-blue-900/30 text-blue-300 text-xs rounded-full"
                              >
                                {topic}
                              </span>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              )}
            </div>
          </motion.div>
        </>
      )}
    </AnimatePresence>
  )
}
