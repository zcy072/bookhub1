"""第一阶段的文档页面。图书接口按 routers/books.py 的声明顺序展示。"""

import json
from html import escape

from fastapi import APIRouter, FastAPI
from fastapi.openapi.docs import get_swagger_ui_oauth2_redirect_html
from fastapi.responses import HTMLResponse


def register_swagger_ui(app: FastAPI, router: APIRouter, prefix: str) -> None:
    # 同一路径可以有不同 HTTP 方法，所以用「方法 + 完整路径」确定显示顺序。
    operations = []
    for route in router.routes:
        for method in route.methods:
            operations.append(f"{method.lower()} {prefix}{route.path}")

    @app.get("/docs", include_in_schema=False, response_class=HTMLResponse)
    async def swagger_ui():
        return PAGE.replace("__TITLE__", escape(app.title)).replace(
            "__BOOK_OPERATIONS__", json.dumps(operations)
        )

    # 自定义了 /docs，也要保留 Swagger UI 的登录回调页。
    @app.get("/docs/oauth2-redirect", include_in_schema=False)
    async def swagger_ui_redirect():
        return get_swagger_ui_oauth2_redirect_html()


PAGE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui.css">
    <link rel="icon" href="https://fastapi.tiangolo.com/img/favicon.png">
    <title>__TITLE__ - Swagger UI</title>
</head>
<body>
    <div id="swagger-ui"></div>
    <script src="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
    <script>
        const bookOperations = __BOOK_OPERATIONS__;

        function position(operation) {
            const key = `${operation.get("method")} ${operation.get("path")}`;
            const index = bookOperations.indexOf(key);
            return index === -1 ? bookOperations.length : index;
        }

        const ui = SwaggerUIBundle({
            url: "./openapi.json",
            dom_id: "#swagger-ui",
            layout: "BaseLayout",
            deepLinking: true,
            showExtensions: true,
            showCommonExtensions: true,
            oauth2RedirectUrl: new URL("./docs/oauth2-redirect", window.location.href).href,
            operationsSorter: (first, second) => position(first) - position(second),
            presets: [SwaggerUIBundle.presets.apis, SwaggerUIBundle.SwaggerUIStandalonePreset],
        });
    </script>
</body>
</html>
"""
