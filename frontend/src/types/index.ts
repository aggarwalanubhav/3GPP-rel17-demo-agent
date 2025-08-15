export interface Message {
    id: string
    role: 'user' | 'assistant'
    content: string
    timestamp: Date
    files?: File[]
  }
  
  export interface ChatRequest {
    message: string
    files?: string[]
    mode?: 'basic' | 'engineer'
  }
  
  export interface ChatResponse {
    response: string
    suggestions?: string[]
  }
  
  export interface FileUploadResponse {
    files: UploadedFile[]
    total_files: number
    total_size: number
  }
  
  export interface UploadedFile {
    filename: string
    size: number
    temp_path: string
    content: string
  }
  
  export interface SessionStats {
    totalInteractions: number
    topTopics: string[]
  }
  
  export interface AnalysisCapabilities {
    log_analysis: {
      supported_formats: string[]
      detectable_issues: string[]
      extractable_metrics: string[]
    }
    calculations: {
      rf_calculations: string[]
      phy_calculations: string[]
      validation: string[]
    }
    debugging: {
      root_cause_analysis: boolean
      systematic_debugging: boolean
      recommendation_engine: boolean
      multi_layer_correlation: string[]
    }
  }
  