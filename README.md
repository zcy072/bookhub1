# 第一阶段 · 用内存数据跑通图书 CRUD

[学习路线](../README.md)　·　[01 第一个接口](../docs/BookHub-01-FastAPI与第一个接口.md) · [02 路径和查询参数](../docs/BookHub-02-路径参数查询参数与数据校验.md) · [03 请求体和响应模型](../docs/BookHub-03-请求体Pydantic与响应模型.md) · [04 局部更新与删除](../docs/BookHub-04-CRUD与HTTP状态码及项目重构.md)

## 运行

在 `bookhub1` 目录打开 PowerShell。使用 [uv](https://docs.astral.sh/uv/getting-started/installation/) 和项目指定的 Python 3.13。

```powershell
uv sync --locked
uv run fastapi dev app/main.py --port 8000
```

打开 [Swagger UI](http://127.0.0.1:8000/docs)。每个接口点 **Try it out → Execute**，在 **Server response** 里看结果。`Ctrl+C` 停止服务。内存版适合在本机逐条发送请求，多个请求同时修改同一本书时没有并发保护。重启或修改代码触发重载后，数据恢复为 5 本书和 4 个分类。

## 第一次只做这六步

| 步骤 | 操作 | 应该看到 |
| --- | --- | --- |
| 1 | 打开 [GET /health](http://127.0.0.1:8000/health) | `{"status":"ok"}` |
| 2 | `POST /api/books`，使用预填示例 | 201，记下响应里的 `id` |
| 3 | `GET /api/books/{book_id}`，填上一步的 ID | 200，书名为「FastAPI 入门」，库存为 5 |
| 4 | `PATCH /api/books/{book_id}`，提交 `{"stock": 0, "is_active": false}` | 200，书名不变，库存为 0 |
| 5 | `DELETE /api/books/{book_id}`，删除刚新增的书 | 204，响应体为空 |
| 6 | 再用相同的 ID 查详情 | 404，图书不存在 |

再试 [分类列表](http://127.0.0.1:8000/api/categories)、[分页查询](http://127.0.0.1:8000/api/books?category_id=1&page=2&page_size=1) 和 [全库总数](http://127.0.0.1:8000/api/books/count)。列表还支持 `keyword` 搜书名。留意 `total` 和当前页条数的区别。

## 打开代码

从 [main.py](app/main.py) 的 `hello` 开始，接着看 [图书路由](app/routers/books.py) 的 `create_book`。`payload` 的字段在 [schemas.py](app/schemas.py) 里，保存图书的列表在 [data.py](app/data.py) 里。

在 `data.py` 找到 `existing_ids`，再回到 `create_book` 看 `next(book_id_sequence)`。删除最新的一本书后再新增，编号仍会往前走。想知道为什么重启后数据消失，接着看 [第二阶段](../bookhub2/README.md)。

[swagger.py](app/swagger.py) 负责让 `/docs` 按图书路由的声明顺序显示接口。学习业务代码时可以先跳过它。

<details>
<summary>已有 Python 3.10 或更高版本，想用 pip 启动</summary>

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

</details>

---

学完后试试[阶段作业 · 判断库存是否够买](../guides/04-四阶段实战作业.md#stage1)。
