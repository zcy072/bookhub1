from datetime import datetime, timezone
from decimal import Decimal
from itertools import count


# 两个列表用 ID 关联。例如前两本书的 category_id 都是 1，指向「编程技术」。
# 数据只在当前进程中保存。开发服务器重载时，示例数据会重新生成。
categories = [
    {"id": 1, "name": "编程技术"},
    {"id": 2, "name": "文学小说"},
    {"id": 3, "name": "科普读物"},
    {"id": 4, "name": "历史文化"},
]

books = [
    {
        "id": 1,
        "category_id": 1,
        "title": "Python 编程入门",
        "author": "BookHub 示例作者",
        "price": Decimal("59.90"),
        "stock": 30,
        "is_active": True,
        "created_at": datetime(2026, 1, 1, 9, 0, tzinfo=timezone.utc),
    },
    {
        "id": 2,
        "category_id": 1,
        "title": "FastAPI 实战",
        "author": "BookHub 示例作者",
        "price": Decimal("69.00"),
        "stock": 20,
        "is_active": True,
        "created_at": datetime(2026, 1, 1, 10, 0, tzinfo=timezone.utc),
    },
    {
        "id": 3,
        "category_id": 2,
        "title": "三体",
        "author": "刘慈欣",
        "price": Decimal("45.00"),
        "stock": 15,
        "is_active": True,
        "created_at": datetime(2026, 1, 1, 11, 0, tzinfo=timezone.utc),
    },
    {
        "id": 4,
        "category_id": 2,
        "title": "活着",
        "author": "余华",
        "price": Decimal("39.80"),
        "stock": 0,
        "is_active": False,
        "created_at": datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc),
    },
    {
        "id": 5,
        "category_id": 3,
        "title": "时间简史",
        "author": "史蒂芬·霍金",
        "price": Decimal("49.00"),
        "stock": 12,
        "is_active": True,
        "created_at": datetime(2026, 1, 1, 13, 0, tzinfo=timezone.utc),
    },
]


# 删除最后一本书后，下一本仍使用新 ID。初始化时只读取一次示例书的编号。
# count 每次被 next() 取值后前进一位。空列表从 1 开始编号。
existing_ids = [book["id"] for book in books]
book_id_sequence = count(max(existing_ids, default=0) + 1)
