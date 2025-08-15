export const API_ENDPOINTS = {
    CHAT_STREAM: '/api/chat/stream',
    CHAT_MESSAGE: '/api/chat/message',
    FILES_UPLOAD: '/api/files/upload',
    ANALYSIS: '/api/analysis',
    SUGGESTIONS: '/api/chat/suggestions',
    CLEAR_SESSION: '/api/chat/clear'
  } as const
  
  export const FILE_UPLOAD_CONFIG = {
    MAX_FILES: 5,
    MAX_FILE_SIZE: 100 * 1024 * 1024, // 100MB
    MAX_TOTAL_SIZE: 500 * 1024 * 1024, // 500MB
    ACCEPTED_TYPES: ['.log', '.txt', '.csv', '.out']
  } as const
  
  export const UI_CONFIG = {
    ANIMATION_DURATION: 300,
    TYPING_DELAY: 50,
    MAX_MESSAGE_LENGTH: 10000
  } as const
  