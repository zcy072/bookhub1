from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query, Response, status

from app.data import book_id_sequence, books, categories
from app.schemas import BookCount, BookCreate, BookPage, BookRead, BookUpdate


router = APIRouter(prefix="/books", tags=["图书管理"])


def get_book_or_404(book_id: int):
    """详情、修改和删除共用同一套查找逻辑。"""

    for book in books:
        if book["id"] == book_id:
            return book

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="图书不存在",
    )


def ensure_category_exists(category_id: int) -> None:
    # 和查图书一样逐条比较。这里只需要确认存在，找到后直接结束检查。
    for category in categories:
        if category["id"] == category_id:
            return

    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="图书分类不存在",
    )


@router.get("", response_model=BookPage, summary="查询图书列表")
def list_books(
    keyword: Annotated[str | None, Query(max_length=50, description="按书名搜索")] = None,
    category_id: Annotated[int | None, Query(gt=0, description="分类 ID")] = None,
    page: Annotated[int, Query(ge=1, description="页码")] = 1,
    page_size: Annotated[int, Query(ge=1, le=100, description="每页条数")] = 2,
):
    # 未传关键词时用空串。书名和关键词都转成小写，搜索时忽略大小写。
    search_text = (keyword or "").strip().lower()

    # continue 跳过当前书，只有通过所有条件才会走到 append。
    filtered_books = []
    for book in books:
        if category_id is not None and book["category_id"] != category_id:
            continue
        if search_text and search_text not in book["title"].lower():
            continue
        filtered_books.append(book)

    # 先统计所有匹配项，再截取当前页。例如第 2 页每页 2 本，切片 [2:4] 取第 3、4 本。
    total = len(filtered_books)
    start = (page - 1) * page_size
    end = start + page_size

    return {
        "items": filtered_books[start:end],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


# 固定路径要写在 /{book_id} 前面，否则 count 会被当作图书 ID。
@router.get("/count", response_model=BookCount, summary="查询图书总数")
def count_books():
    return {"total": len(books)}


@router.post(
    "",
    response_model=BookRead,
    status_code=status.HTTP_201_CREATED,
    summary="新增图书",
)
def create_book(payload: BookCreate):
    ensure_category_exists(payload.category_id)

    # model_dump() 给出校验过的字段，编号和时间由服务端补齐。
    book = {
        "id": next(book_id_sequence),
        **payload.model_dump(),
        "created_at": datetime.now(timezone.utc),
    }

    books.append(book)
    return book


@router.delete(
    "/{book_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="删除图书",
)
def delete_book(
    book_id: Annotated[int, Path(gt=0)],
):
    book = get_book_or_404(book_id)
    # 使用查到的原字典删除。删过书以后，编号和列表下标可能相差很大。
    books.remove(book)

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.patch("/{book_id}", response_model=BookRead, summary="修改图书")
def update_book(
    book_id: Annotated[int, Path(gt=0)],
    payload: BookUpdate,
):
    book = get_book_or_404(book_id)

    # 只取客户端传入的字段，保留 0 和 False。
    changes = payload.model_dump(exclude_unset=True)

    if not changes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="至少提交一个需要修改的字段",
        )

    # 没传的字段已经排除，这里出现的 None 只能来自显式的 JSON null。
    for field, value in changes.items():
        if value is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"字段 {field} 不允许为 null",
            )

    if "category_id" in changes:
        ensure_category_exists(changes["category_id"])

    # book 指向列表里的原字典。所有字段都检查完，再一次性修改。
    book.update(changes)
    return book


@router.get("/{book_id}", response_model=BookRead, summary="查询图书详情")
def get_book(
    book_id: Annotated[int, Path(gt=0, description="图书 ID")],
):
    return get_book_or_404(book_id)
