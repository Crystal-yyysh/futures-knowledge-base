"""API客户端"""
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1"

export interface User {
  id: string
  username: string
  email: string
  role: string
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface Document {
  id: string
  filename: string
  original_filename: string
  file_path: string
  file_size?: number
  file_hash?: string
  sheet_count: number
  status: string
  upload_user_id?: string
  created_at: string
  updated_at: string
  processed_at?: string
}

export interface SourceReference {
  document_id: string
  document_filename: string
  sheet_name: string
  row_num: number
  col_name: string
  cell_value?: string
  content: string
  score: number
}

export interface Session {
  id: string
  user_id: string
  title?: string
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface Message {
  id: string
  session_id: string
  role: string
  content: string
  sources: SourceReference[]
  created_at: string
}

export interface TokenResponse {
  access_token: string
  token_type: string
  expires_in: number
  user: User
}

class ApiClient {
  private token: string | null = null

  setToken(token: string | null) {
    this.token = token
    if (token) {
      localStorage.setItem("token", token)
    } else {
      localStorage.removeItem("token")
    }
  }

  getToken(): string | null {
    if (!this.token) {
      this.token = localStorage.getItem("token")
    }
    return this.token
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const headers: HeadersInit = {
      "Content-Type": "application/json",
      ...options.headers,
    }

    const token = this.getToken()
    if (token) {
      ;(headers as Record<string, string>)["Authorization"] = `Bearer ${token}`
    }

    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
      ...options,
      headers,
    })

    if (!response.ok) {
      const error = await response.json().catch(() => ({}))
      throw new Error(error.detail || `请求失败: ${response.status}`)
    }

    return response.json()
  }

  // Auth
  async login(username: string, password: string): Promise<TokenResponse> {
    const response = await this.request<TokenResponse>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ username, password }),
    })
    this.setToken(response.access_token)
    return response
  }

  async register(
    username: string,
    email: string,
    password: string
  ): Promise<User> {
    return this.request<User>("/auth/register", {
      method: "POST",
      body: JSON.stringify({ username, email, password }),
    })
  }

  async getMe(): Promise<User> {
    return this.request<User>("/auth/me")
  }

  // Documents
  async getDocuments(
    page = 1,
    pageSize = 20
  ): Promise<{ total: number; items: Document[] }> {
    return this.request(`/documents?page=${page}&page_size=${pageSize}`)
  }

  async uploadDocument(file: File): Promise<Document> {
    const formData = new FormData()
    formData.append("file", file)

    const token = this.getToken()
    const response = await fetch(`${API_BASE_URL}/documents/upload`, {
      method: "POST",
      headers: token
        ? { Authorization: `Bearer ${token}` }
        : {},
      body: formData,
    })

    if (!response.ok) {
      throw new Error("上传失败")
    }

    return response.json()
  }

  async deleteDocument(id: string): Promise<void> {
    await this.request(`/documents/${id}`, { method: "DELETE" })
  }

  // Knowledge
  async searchKnowledge(
    query: string,
    limit = 10
  ): Promise<{ query: string; total: number; sources: SourceReference[] }> {
    return this.request(`/knowledge/search?q=${encodeURIComponent(query)}&limit=${limit}`)
  }

  // Chat
  async getSessions(): Promise<Session[]> {
    return this.request("/chat")
  }

  async createSession(title?: string): Promise<Session> {
    return this.request("/chat", {
      method: "POST",
      body: JSON.stringify({ title }),
    })
  }

  async getSessionHistory(
    sessionId: string
  ): Promise<{ session: Session; messages: Message[] }> {
    return this.request(`/chat/${sessionId}`)
  }

  async sendMessage(
    message: string,
    sessionId?: string
  ): Promise<{ message: string; session_id: string; sources: SourceReference[] }> {
    return this.request("/chat/message", {
      method: "POST",
      body: JSON.stringify({ message, session_id: sessionId }),
    })
  }

  async deleteSession(sessionId: string): Promise<void> {
    await this.request(`/chat/${sessionId}`, { method: "DELETE" })
  }
}

export const api = new ApiClient()