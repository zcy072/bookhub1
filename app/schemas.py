from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_serializer


class BookCreate(BaseModel):
    """新增图书请求模型"""

    category_id: int = Field(gt=0, description="所属分类 ID")
    title: str = Field(min_length=1, max_length=100, description="图书名称")
    author: str = Field(min_length=1, max_length=50, description="图书作者")
    price: Decimal = Field(ge=0, max_digits=8, decimal_places=2, description="价格（元）")
    stock: int = Field(default=0, ge=0, description="库存数量")
    is_active: bool = Field(default=True, description="是否上架")

    # 先去掉字符串首尾的空白，再检查长度。extra="forbid" 会拒绝拼错的字段名。
    # examples 只给 Swagger 预填示例，省略库存时仍使用上面声明的默认值 0。
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "category_id": 1,
                    "title": "FastAPI 入门",
                    "author": "示例作者",
                    "price": "39.90",
                    "stock": 5,
                }
            ]
        },
    )


class BookUpdate(BaseModel):
    """局部修改图书请求模型"""

    # PATCH 允许省略字段。显式传 null 和省略字段的区别在 update_book 中处理。
    category_id: int | None = Field(default=None, gt=0)
    title: str | None = Field(default=None, min_length=1, max_length=100)
    author: str | None = Field(default=None, min_length=1, max_length=50)
    price: Decimal | None = Field(default=None, ge=0, max_digits=8, decimal_places=2)
    stock: int | None = Field(default=None, ge=0)
    is_active: bool | None = None

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
        json_schema_extra={"examples": [{"stock": 0, "is_active": False}]},
    )


class BookRead(BaseModel):
    """图书响应模型"""

    id: int
    category_id: int
    title: str
    author: str
    price: Decimal
    stock: int
    is_active: bool
    created_at: datetime

    # 内部仍用 Decimal 计算，输出 JSON 时统一显示两位小数。
    @field_serializer("price", when_used="json")
    def serialize_price(self, value: Decimal) -> str:
        # Decimal 允许负零，所有零价统一显示为 0.00。
        return "0.00" if value == 0 else format(value, ".2f")


class BookPage(BaseModel):
    """图书分页响应模型"""

    # items 仅包含当前页，total 统计满足筛选条件的全部记录。
    items: list[BookRead]
    total: int
    page: int
    page_size: int


class BookCount(BaseModel):
    """图书数量响应模型"""

    total: int


class CategoryRead(BaseModel):
    """分类响应模型"""

    id: int
    name: str
