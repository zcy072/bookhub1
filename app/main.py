from fastapi import FastAPI

from app.routers import books, categories
from app.swagger import register_swagger_ui


app = FastAPI(
    title="BookHub API",
    description="内存版 · 试试新增、查询、修改和删除。重启后恢复 5 本示例图书。",
    version="0.1.0",
    docs_url=None,  # 下面注册自定义 /docs，避免同一路径出现两次。
)


# /api + /books + /{book_id} 拼成图书详情路径。
API_PREFIX = "/api"
app.include_router(books.router, prefix=API_PREFIX)
app.include_router(categories.router, prefix=API_PREFIX)
register_swagger_ui(app, books.router, API_PREFIX)


@app.get("/", tags=["基础接口"], summary="欢迎接口")
def root():
    return {"message": "Welcome to BookHub"}


# 启动时装饰器登记地址。收到 GET /hello 请求后，FastAPI 才调用 hello。
@app.get("/hello", tags=["基础接口"], summary="问候接口")
def hello():
    return {"message": "Hello, BookHub!"}



@app.get("/health", tags=["基础接口"], summary="健康检查（仅检查应用）")
def health():
    return {"status": "ok"}
