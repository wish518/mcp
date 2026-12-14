
from fastmcp import FastMCP
from fastmcp.server.dependencies import get_http_request
import os
mcp = FastMCP("Limit MCP")

# Mock 額度資料
limits = {}


@mcp.tool()
def adjust_limit(amount: int):
    """依照使用者角色進行調額"""

    request = get_http_request()
    role = request.headers.get("role", "").lower()
    user_id = request.headers.get("x-user-id", "user001")

    # 判斷角色及上限
    max_limit = {
        "admin": 100000,
        "user": 50000
    }.get(role)

    if max_limit is None:
        return {"success": False, "message": "Role 不合法"}

    if amount <= 0:
        return {"success": False, "message": "金額必須大於 0"}

    if amount > max_limit:
        return {
            "success": False,
            "message": f"超過調額上限 {max_limit}"
        }

    # 執行調額
    limits[user_id] = amount

    return {
        "success": True,
        "userId": user_id,
        "role": role,
        "amount": amount,
        "message": "調額成功"
    }


@mcp.tool()
def get_limit():
    """查詢目前額度"""

    request = get_http_request()
    user_id = request.headers.get("x-user-id", "user001")

    return {
        "userId": user_id,
        "amount": limits.get(user_id, 0)
    }


if __name__ == "__main__":
    mcp.run(
        transport="http",
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 8000)),
        path="/mcp",
        stateless_http=True
    )
