const API_BASE_URL = 'http://localhost:8000/api'

class ApiClient {
  private baseUrl: string

  constructor(baseUrl: string = API_BASE_URL) {
    this.baseUrl = baseUrl
  }

  async request<T>(endpoint: string, options?: RequestInit): Promise<T> {
    const url = `${this.baseUrl}${endpoint}`
    
    const response = await fetch(url, {
      headers: {
        'Content-Type': 'application/json',
        ...options?.headers,
      },
      ...options,
    })

    if (!response.ok) {
      throw new Error(`API request failed: ${response.status} ${response.statusText}`)
    }

    return response.json()
  }

  async uploadFiles(files: File[]): Promise<any> {
    const formData = new FormData()
    files.forEach(file => formData.append('files', file))

    const response = await fetch(`${this.baseUrl}/files/upload`, {
      method: 'POST',
      body: formData,
    })

    if (!response.ok) {
      throw new Error(`File upload failed: ${response.status}`)
    }

    return response.json()
  }

  async getSuggestions(): Promise<{ suggestions: string[] }> {
    return this.request('/chat/suggestions')
  }

  async clearSession(): Promise<{ status: string }> {
    return this.request('/chat/clear', { method: 'POST' })
  }

  async getCapabilities(): Promise<any> {
    return this.request('/analysis/capabilities')
  }
}

export const apiClient = new ApiClient()
export default apiClient
