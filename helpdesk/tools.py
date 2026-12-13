import json
import re
from pathlib import Path

ORDERS = json.loads(Path("data/orders.json").read_text(encoding="utf-8"))
INVENTORY = json.loads(Path("data/inventory.json").read_text(encoding="utf-8"))


def tra_don_hang(order_id: str) -> dict:
    order_id = order_id.strip().upper()
    if not re.fullmatch(r"^AGC\d{4}$", order_id):
        return {
            "error": "invalid_order_id",
            "hint": "Mã đơn có dạng AGC + 4 chữ số, ví dụ AGC1024. Nếu khách chỉ ghi số thì thêm tiền tố AGC rồi gọi lại.",
        }
    order = ORDERS.get(order_id)
    if order is None:
        return {
            "error": "order_not_found",
            "hint": "Không tìm thấy đơn này. Đừng gọi lại với cùng mã; hãy nhờ khách kiểm tra lại mã đơn.",
        }
    return {
        "order_id": order_id,
        "status": order["status"],
        "carrier": order["carrier"],
        "eta": order["eta"],
    }


def tra_ton_kho(title: str) -> dict:
    q = title.strip().lower()
    hits = []
    for book_id, book in INVENTORY.items():
        if q in book["title"].lower():
            hits.append(
                {
                    "book_id": book_id,
                    "title": book["title"],
                    "author": book["author"],
                    "stock": book["stock"],
                    "price": book["price"],
                }
            )
    if not hits:
        titles = [b["title"] for b in INVENTORY.values()]
        return {
            "error": "book_not_found",
            "hint": f"Không có sách khớp. Các sách đang bán: {titles}. "
            "Nếu khách gõ gần đúng thì thử lại với tên trong danh sách; nếu không, báo khách tiệm chưa có sách này.",
        }
    return {"results": hits[:5]}


TOOLS = {"tra_don_hang": tra_don_hang, "tra_ton_kho": tra_ton_kho}

TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "tra_don_hang",
            "description": (
                "Tra trạng thái một đơn hàng theo mã đơn. Dùng khi khách hỏi đơn đang ở đâu, bao giờ giao. "
                "Không dùng để hỏi còn sách (dùng tra_ton_kho). Trả về status, carrier, eta; chỉ đọc."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "Mã đơn dạng AGC + 4 chữ số, ví dụ AGC1024",
                    }
                },
                "required": ["order_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "tra_ton_kho",
            "description": (
                "Tra tồn kho và giá sách theo tên (khớp một phần, không phân biệt hoa/thường). "
                "Dùng khi khách hỏi còn sách không, giá bao nhiêu. Không dùng để tra đơn (dùng tra_don_hang). "
                "Trả về tối đa 5 cuốn; chỉ đọc."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "Tên sách hoặc một phần tên, ví dụ 'giả kim'",
                    }
                },
                "required": ["title"],
            },
        },
    },
]


if __name__ == "__main__":
    print(tra_don_hang("1024"))
    print(tra_don_hang("agc1024"))
    print(tra_don_hang("AGC9999"))
    print(tra_ton_kho("giả kim"))
    print(tra_ton_kho("đắc nhân tâm"))
    print(tra_ton_kho("harry potter"))
