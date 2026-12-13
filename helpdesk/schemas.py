# helpdesk/schemas.py
import json
from typing import Literal, Optional

from pydantic import BaseModel, Field, ValidationError

from helpdesk.llm import chat


class IntentResult(BaseModel):
    intent: Literal[
        "tra_don_hang", "tra_ton_kho", "doi_tra", "khieu_nai", "hoi_chinh_sach", "khac"
    ]
    order_id: Optional[str] = Field(default=None, pattern=r"^AGC\d{4}$")
    phone: Optional[str] = Field(default=None, pattern=r"^0\d{9}$")


def classify(text: str) -> IntentResult:
    messages = [
        {
            "role": "system",
            "content": "Phân loại tin nhắn khách của tiệm sách AGC. "
            "Chỉ trả về JSON theo schema: "
            + json.dumps(IntentResult.model_json_schema(), ensure_ascii=False),
        },
        {"role": "user", "content": text},
    ]
    for lan in range(3):  # thử tối đa 3 lần
        raw = chat(messages, json_mode=True).content  # ① gửi phiếu, ② model điền
        print(f"[lần {lan + 1}] model trả: {raw}")  # để xem retry hoạt động
        try:
            return IntentResult.model_validate_json(raw)  # ③ soát phiếu
        except ValidationError as e:
            messages.append({"role": "assistant", "content": raw})
            messages.append(
                {
                    "role": "user",
                    "content": f"JSON chưa đúng schema, lỗi:\n{e}\nHãy sửa và trả lại JSON.",
                }
            )
    raise ValueError("Model điền sai 3 lần liền")


if __name__ == "__main__":
    print(classify("đơn 1024 của mình tới đâu rồi, sđt 0901 234 567"))
