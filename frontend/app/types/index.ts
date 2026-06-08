"""类型定义"""
export interface User {
  id: string
  username: string
  email: string
  role: "admin" | "member" | "guest"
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
  status: "pending" | "processing" | "completed" | "failed"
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
  role: "user" | "assistant"
  content: string
  sources: SourceReference[]
  created_at: string
}

export interface ChatMessage {
  id: string
  role: "user" | "assistant"
  content: string
  sources: SourceReference[]
  created_at: string
}

export interface SearchResult {
  query: string
  total: number
  sources: SourceReference[]
}