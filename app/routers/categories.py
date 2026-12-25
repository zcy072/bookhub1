from fastapi import APIRouter

from app.data import categories
from app.schemas import CategoryRead


router = APIRouter(prefix="/categories", tags=["分类管理"])


@router.get("", response_model=list[CategoryRead], summary="查询分类列表")
def list_categories():
    # 响应是一个数组，FastAPI 按 CategoryRead 逐项检查 id 和 name。
    return categories
