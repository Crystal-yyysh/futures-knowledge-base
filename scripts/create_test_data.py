"""测试数据"""
import asyncio
from datetime import datetime
from uuid import uuid4

from app.core.database import AsyncSessionLocal, init_db
from app.models import User, Document, KnowledgeChunk
from app.services import hash_password, encode_texts


async def create_test_data():
    """创建测试数据"""
    await init_db()
    
    async with AsyncSessionLocal() as db:
        # 创建测试用户
        admin = User(
            id=uuid4(),
            username="admin",
            email="admin@example.com",
            password_hash=hash_password("admin123"),
            role="admin",
        )
        db.add(admin)
        
        member = User(
            id=uuid4(),
            username="member",
            email="member@example.com",
            password_hash=hash_password("member123"),
            role="member",
        )
        db.add(member)
        
        await db.commit()
        
        print("✓ 测试用户创建完成")
        
        # 创建测试文档
        doc = Document(
            id=uuid4(),
            filename="test_data.xlsx",
            original_filename="期货品种综合信息表.xlsx",
            file_path="/data/uploads/test_data.xlsx",
            file_size=0,
            file_hash="test123",
            sheet_count=3,
            status="completed",
            upload_user_id=admin.id,
            processed_at=datetime.utcnow(),
        )
        db.add(doc)
        await db.commit()
        await db.refresh(doc)
        
        print("✓ 测试文档创建完成")
        
        # 创建测试知识块
        test_chunks = [
            # 豆粕品种信息
            {"sheet": "豆粕", "row": 2, "col": "品种名称", "value": "豆粕", "content": "豆粕 - 品种名称: 豆粕"},
            {"sheet": "豆粕", "row": 2, "col": "交易代码", "value": "M", "content": "豆粕 - 交易代码: M"},
            {"sheet": "豆粕", "row": 2, "col": "交易单位", "value": "10吨/手", "content": "豆粕 - 交易单位: 10吨/手"},
            {"sheet": "豆粕", "row": 2, "col": "最小变动价位", "value": "1元/吨", "content": "豆粕 - 最小变动价位: 1元/吨"},
            {"sheet": "豆粕", "row": 2, "col": "保证金比例", "value": "10%", "content": "豆粕 - 保证金比例: 10%"},
            {"sheet": "豆粕", "row": 2, "col": "涨跌停板", "value": "±4%", "content": "豆粕 - 涨跌停板: ±4%"},
            {"sheet": "豆粕", "row": 2, "col": "夜盘交易时间", "value": "21:00-23:30", "content": "豆粕 - 夜盘交易时间: 21:00-23:30"},
            
            # 铁矿石品种信息
            {"sheet": "铁矿石", "row": 2, "col": "品种名称", "value": "铁矿石", "content": "铁矿石 - 品种名称: 铁矿石"},
            {"sheet": "铁矿石", "row": 2, "col": "交易代码", "value": "I", "content": "铁矿石 - 交易代码: I"},
            {"sheet": "铁矿石", "row": 2, "col": "交易单位", "value": "100吨/手", "content": "铁矿石 - 交易单位: 100吨/手"},
            {"sheet": "铁矿石", "row": 2, "col": "最小变动价位", "value": "0.5元/吨", "content": "铁矿石 - 最小变动价位: 0.5元/吨"},
            {"sheet": "铁矿石", "row": 2, "col": "保证金比例", "value": "10%", "content": "铁矿石 - 保证金比例: 10%"},
            {"sheet": "铁矿石", "row": 2, "col": "涨跌停板", "value": "±8%", "content": "铁矿石 - 涨跌停板: ±8%"},
            {"sheet": "铁矿石", "row": 2, "col": "夜盘交易时间", "value": "21:00-23:30", "content": "铁矿石 - 夜盘交易时间: 21:00-23:30"},
            
            # 鸡蛋品种信息
            {"sheet": "鸡蛋", "row": 2, "col": "品种名称", "value": "鸡蛋", "content": "鸡蛋 - 品种名称: 鸡蛋"},
            {"sheet": "鸡蛋", "row": 2, "col": "交易代码", "value": "JD", "content": "鸡蛋 - 交易代码: JD"},
            {"sheet": "鸡蛋", "row": 2, "col": "交易单位", "value": "5吨/手", "content": "鸡蛋 - 交易单位: 5吨/手"},
            {"sheet": "鸡蛋", "row": 2, "col": "最小变动价位", "value": "1元/500克", "content": "鸡蛋 - 最小变动价位: 1元/500克"},
            {"sheet": "鸡蛋", "row": 2, "col": "保证金比例", "value": "8%", "content": "鸡蛋 - 保证金比例: 8%"},
            {"sheet": "鸡蛋", "row": 2, "col": "涨跌停板", "value": "±5%", "content": "鸡蛋 - 涨跌停板: ±5%"},
            {"sheet": "鸡蛋", "row": 2, "col": "夜盘交易时间", "value": "无", "content": "鸡蛋 - 夜盘交易时间: 无"},
            
            # 焦煤品种信息
            {"sheet": "焦煤", "row": 2, "col": "品种名称", "value": "焦煤", "content": "焦煤 - 品种名称: 焦煤"},
            {"sheet": "焦煤", "row": 2, "col": "交易代码", "value": "JM", "content": "焦煤 - 交易代码: JM"},
            {"sheet": "焦煤", "row": 2, "col": "交易单位", "value": "100吨/手", "content": "焦煤 - 交易单位: 100吨/手"},
            {"sheet": "焦煤", "row": 2, "col": "最小变动价位", "value": "1元/吨", "content": "焦煤 - 最小变动价位: 1元/吨"},
            {"sheet": "焦煤", "row": 2, "col": "保证金比例", "value": "12%", "content": "焦煤 - 保证金比例: 12%"},
            {"sheet": "焦煤", "row": 2, "col": "涨跌停板", "value": "±6%", "content": "焦煤 - 涨跌停板: ±6%"},
            {"sheet": "焦煤", "row": 2, "col": "交割地点", "value": "天津港/日照港/青岛港", "content": "焦煤 - 交割地点: 天津港/日照港/青岛港"},
            
            # 期权信息
            {"sheet": "期权", "row": 2, "col": "品种名称", "value": "豆粕期权", "content": "豆粕期权 - 品种名称: 豆粕期权"},
            {"sheet": "期权", "row": 2, "col": "标的期货", "value": "M", "content": "豆粕期权 - 标的期货: M"},
            {"sheet": "期权", "row": 2, "col": "行权方式", "value": "美式", "content": "豆粕期权 - 行权方式: 美式"},
            {"sheet": "期权", "row": 2, "col": "到期日", "value": "交割月前第5个交易日", "content": "豆粕期权 - 到期日: 交割月前第5个交易日"},
            {"sheet": "期权", "row": 2, "col": "行权价格间距", "value": "50元/吨", "content": "豆粕期权 - 行权价格间距: 50元/吨"},
            
            {"sheet": "期权", "row": 3, "col": "品种名称", "value": "铁矿石期权", "content": "铁矿石期权 - 品种名称: 铁矿石期权"},
            {"sheet": "期权", "row": 3, "col": "标的期货", "value": "I", "content": "铁矿石期权 - 标的期货: I"},
            {"sheet": "期权", "row": 3, "col": "行权方式", "value": "美式", "content": "铁矿石期权 - 行权方式: 美式"},
            {"sheet": "期权", "row": 3, "col": "到期日", "value": "交割月前第5个交易日", "content": "铁矿石期权 - 到期日: 交割月前第5个交易日"},
            {"sheet": "期权", "row": 3, "col": "行权价格间距", "value": "10元/吨", "content": "铁矿石期权 - 行权价格间距: 10元/吨"},
        ]
        
        # 生成embedding
        texts = [c["content"] for c in test_chunks]
        embeddings = encode_texts(texts)
        
        for i, chunk_data in enumerate(test_chunks):
            chunk = KnowledgeChunk(
                id=uuid4(),
                document_id=doc.id,
                sheet_name=chunk_data["sheet"],
                row_num=chunk_data["row"],
                col_name=chunk_data["col"],
                cell_value=chunk_data["value"],
                content=chunk_data["content"],
                content_vector=embeddings[i].tolist(),
                keywords=chunk_data["content"].lower().split()[:10],
            )
            db.add(chunk)
        
        await db.commit()
        
        print(f"✓ 创建 {len(test_chunks)} 条测试知识块")
        
        print("\n" + "="*50)
        print("测试数据创建完成！")
        print("="*50)
        print("\n测试账户:")
        print("  管理员: admin / admin123")
        print("  普通成员: member / member123")
        print("\n测试问题:")
        print("  - 豆粕保证金是多少？")
        print("  - 鸡蛋涨跌停板是多少？")
        print("  - 铁矿石夜盘交易时间？")
        print("  - 豆粕期权行权方式？")
        print("  - 哪些品种支持期权？")
        print("  - 焦煤交割地点有哪些？")


if __name__ == "__main__":
    asyncio.run(create_test_data())