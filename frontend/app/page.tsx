"""主页"""
"use client"

import Link from "next/link"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"

export default function HomePage() {
  return (
    <div className="min-h-screen bg-gradient-to-b from-background to-muted">
      <div className="container mx-auto px-4 py-16">
        <div className="text-center mb-16">
          <Badge variant="secondary" className="mb-4">
            生产级系统
          </Badge>
          <h1 className="text-4xl font-bold mb-4">
            期货与期权综合知识库
          </h1>
          <p className="text-xl text-muted-foreground mb-8">
            智能问答平台 - 精准检索 - 来源可追溯
          </p>
          <div className="flex justify-center gap-4">
            <Link href="/chat">
              <Button size="lg">开始提问</Button>
            </Link>
            <Link href="/admin">
              <Button size="lg" variant="outline">
                管理员入口
              </Button>
            </Link>
          </div>
        </div>

        <div className="grid md:grid-cols-3 gap-6">
          <Card>
            <CardHeader>
              <CardTitle>品种信息查询</CardTitle>
              <CardDescription>
                查询期货品种的交易代码、合约单位、保证金比例等信息
              </CardDescription>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground">
                示例：豆粕保证金是多少？铁矿石夜盘交易时间？
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>期权规则查询</CardTitle>
              <CardDescription>
                查询期权行权方式、到期日、交割方式等规则
              </CardDescription>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground">
                示例：豆粕期权行权方式？哪些品种支持期权？
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>风险管理制度</CardTitle>
              <CardDescription>
                查询涨跌停板、限仓制度、套保制度等信息
              </CardDescription>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground">
                示例：鸡蛋涨跌停板是多少？焦煤交割地点有哪些？
              </p>
            </CardContent>
          </Card>
        </div>

        <div className="mt-16 text-center">
          <h2 className="text-2xl font-bold mb-4">技术架构</h2>
          <div className="flex justify-center gap-8 flex-wrap">
            <div className="text-center">
              <div className="font-semibold">后端</div>
              <div className="text-sm text-muted-foreground">Python FastAPI</div>
            </div>
            <div className="text-center">
              <div className="font-semibold">数据库</div>
              <div className="text-sm text-muted-foreground">PostgreSQL + pgvector</div>
            </div>
            <div className="text-center">
              <div className="font-semibold">缓存</div>
              <div className="text-sm text-muted-foreground">Redis</div>
            </div>
            <div className="text-center">
              <div className="font-semibold">对象存储</div>
              <div className="text-sm text-muted-foreground">MinIO</div>
            </div>
            <div className="text-center">
              <div className="font-semibold">前端</div>
              <div className="text-sm text-muted-foreground">Next.js 15 + TypeScript</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}