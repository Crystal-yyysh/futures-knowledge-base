#!/bin/bash
# ============================================
# 启动脚本 - 期货与期权知识库系统
# ============================================

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  期货与期权知识库系统启动脚本${NC}"
echo -e "${GREEN}========================================${NC}"

# 检查Docker
if ! command -v docker &> /dev/null; then
    echo -e "${RED}错误: Docker未安装${NC}"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}错误: Docker Compose未安装${NC}"
    exit 1
fi

# 检查.env文件
if [ ! -f .env ]; then
    echo -e "${YELLOW}提示: 创建.env配置文件${NC}"
    cp .env.example .env
    echo -e "${GREEN}已创建.env文件，请根据需要修改配置${NC}"
fi

# 停止旧服务
echo -e "${YELLOW}停止旧服务...${NC}"
docker-compose down 2>/dev/null || true

# 构建并启动
echo -e "${YELLOW}构建并启动服务...${NC}"
docker-compose up -d --build

# 等待服务就绪
echo -e "${YELLOW}等待服务就绪...${NC}"
sleep 10

# 检查服务状态
echo -e "${YELLOW}检查服务状态...${NC}"
docker-compose ps

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}启动完成！${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "访问地址:"
echo "  - 前端:     http://localhost"
echo "  - 后端API: http://localhost:8000"
echo "  - API文档:  http://localhost:8000/docs"
echo "  - MinIO:   http://localhost:9001 (minioadmin/minioadmin)"
echo ""
echo "常用命令:"
echo "  查看日志:   docker-compose logs -f"
echo "  停止服务:  docker-compose down"
echo "  重启服务:  docker-compose restart"
echo "  重建索引:  docker-compose exec backend python -m app.services.rebuild_index"