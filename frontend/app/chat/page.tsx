"""聊天主页面"""
"use client"

import { useState, useRef, useEffect } from "react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { api, type Message, type Session, type SourceReference } from "@/lib/api"
import { cn } from "@/lib/utils"

export default function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState("")
  const [isLoading, setIsLoading] = useState(false)
  const [sessions, setSessions] = useState<Session[]>([])
  const [currentSession, setCurrentSession] = useState<Session | null>(null)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    loadSessions()
  }, [])

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }, [messages])

  const loadSessions = async () => {
    try {
      const data = await api.getSessions()
      setSessions(data)
      if (data.length > 0 && !currentSession) {
        loadHistory(data[0].id)
      }
    } catch (error) {
      console.error("加载会话失败:", error)
    }
  }

  const loadHistory = async (sessionId: string) => {
    try {
      const data = await api.getSessionHistory(sessionId)
      setMessages(data.messages)
      setCurrentSession(data.session)
    } catch (error) {
      console.error("加载历史失败:", error)
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!input.trim() || isLoading) return

    const userMessage = input.trim()
    setInput("")
    setIsLoading(true)

    try {
      const response = await api.sendMessage(userMessage, currentSession?.id)
      
      // 添加用户消息
      const newUserMessage: Message = {
        id: Date.now().toString(),
        role: "user",
        content: userMessage,
        sources: [],
        created_at: new Date().toISOString(),
      }
      
      // 添加助手消息
      const newAssistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: response.message,
        sources: response.sources,
        created_at: new Date().toISOString(),
      }
      
      setMessages(prev => [...prev, newUserMessage, newAssistantMessage])
      
      // 更新或创建会话
      if (!currentSession) {
        const newSessions = await api.getSessions()
        setSessions(newSessions)
        if (newSessions.length > 0) {
          setCurrentSession(newSessions[0])
        }
      }
    } catch (error) {
      console.error("发送消息失败:", error)
    } finally {
      setIsLoading(false)
    }
  }

  const handleNewChat = async () => {
    setMessages([])
    setCurrentSession(null)
  }

  const handleSelectSession = (session: Session) => {
    loadHistory(session.id)
  }

  return (
    <div className="flex h-screen bg-background">
      {/* 侧边栏 */}
      <div className="w-64 border-r bg-card p-4 flex flex-col">
        <div className="flex items-center justify-between mb-4">
          <h2 className="font-semibold">会话列表</h2>
          <Button size="sm" variant="outline" onClick={handleNewChat}>
            新会话
          </Button>
        </div>
        <div className="flex-1 overflow-y-auto">
          {sessions.map(session => (
            <div
              key={session.id}
              className={cn(
                "p-2 rounded cursor-pointer mb-1 text-sm truncate",
                currentSession?.id === session.id
                  ? "bg-primary text-primary-foreground"
                  : "hover:bg-accent"
              )}
              onClick={() => handleSelectSession(session)}
            >
              {session.title || "新会话"}
            </div>
          ))}
        </div>
      </div>

      {/* 主聊天区域 */}
      <div className="flex-1 flex flex-col">
        <CardHeader className="border-b">
          <CardTitle>期货与期权知识库 - 智能问答</CardTitle>
        </CardHeader>

        {/* 消息列表 */}
        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          {messages.length === 0 && (
            <div className="text-center text-muted-foreground mt-20">
              <p className="text-lg">欢迎使用期货与期权知识库</p>
              <p className="text-sm mt-2">
                您可以询问关于期货品种、期权规则、保证金等问题
              </p>
            </div>
          )}
          {messages.map(msg => (
            <div
              key={msg.id}
              className={cn(
                "flex",
                msg.role === "user" ? "justify-end" : "justify-start"
              )}
            >
              <div
                className={cn(
                  "max-w-[80%] rounded-lg p-3",
                  msg.role === "user"
                    ? "bg-primary text-primary-foreground"
                    : "bg-muted"
                )}
              >
                <p className="whitespace-pre-wrap">{msg.content}</p>
                
                {/* 来源引用 */}
                {msg.sources.length > 0 && (
                  <div className="mt-3 pt-3 border-t">
                    <p className="text-xs font-semibold mb-2">来源:</p>
                    <div className="space-y-1">
                      {msg.sources.map((source, idx) => (
                        <div key={idx} className="text-xs bg-background p-2 rounded">
                          <Badge variant="outline" className="mr-1">
                            {source.sheet_name}
                          </Badge>
                          <span className="text-muted-foreground">
                            {source.col_name}: {source.cell_value}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          ))}
          {isLoading && (
            <div className="flex justify-start">
              <div className="bg-muted rounded-lg p-3">
                <span className="animate-pulse">正在思考...</span>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* 输入区域 */}
        <div className="border-t p-4">
          <form onSubmit={handleSubmit} className="flex gap-2">
            <Input
              value={input}
              onChange={e => setInput(e.target.value)}
              placeholder="请输入您的问题..."
              disabled={isLoading}
            />
            <Button type="submit" disabled={isLoading || !input.trim()}>
              发送
            </Button>
          </form>
        </div>
      </div>
    </div>
  )
}