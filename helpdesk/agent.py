import json

from helpdesk.llm import chat
from helpdesk.tools import TOOLS, TOOL_SCHEMAS

SYSTEM = (
    "Bạn là nhân viên chăm sóc khách hàng của Nhà sách AGC. Trả lời ngắn gọn, lịch sự, bằng tiếng Việt. "
    "Chỉ dùng dữ liệu lấy từ tool, không bịa trạng thái đơn hay tồn kho. "
    "Nếu tool báo lỗi, đọc hint để sửa lời gọi. "
    "Với yêu cầu đổi trả, khiếu nại hoặc hỏi chính sách, nói rõ bạn chưa xử lý được và sẽ chuyển cho nhân viên."
)

HANDOFF = "Xin lỗi, mình chưa xử lý được yêu cầu này. Mình đã chuyển cho nhân viên hỗ trợ trực tiếp."


class LoopDetector:
    def __init__(self, max_repeats=2, max_no_progress=3):
        self.actions = []
        self.observations = []
        self.max_repeats = max_repeats
        self.max_no_progress = max_no_progress
        self.no_progress = 0

    def check(self, tool_name, args, observation):
        action = (tool_name, json.dumps(args, sort_keys=True, ensure_ascii=False))

        if observation in self.observations:
            self.no_progress += 1
        else:
            self.no_progress = 0

        self.actions.append(action)
        self.observations.append(observation)

        if self.actions.count(action) > self.max_repeats:
            return f"trùng action {tool_name}{action[1]}"
        if self.observations.count(observation) > self.max_repeats:
            return "trùng observation"
        if self.no_progress >= self.max_no_progress:
            return "không tiến triển"
        return None


def run_agent(question, budget=6, log=print):
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": question},
    ]
    detector = LoopDetector()

    for step in range(1, budget + 1):
        reply = chat(messages, tools=TOOL_SCHEMAS)
        calls = reply.tool_calls or []

        assistant_msg = {"role": "assistant", "content": reply.content or ""}
        if calls:
            assistant_msg["tool_calls"] = [c.model_dump() for c in calls]
        messages.append(assistant_msg)

        if not calls:
            log(f"  [bước {step}] trả lời cuối")
            return {
                "answer": reply.content,
                "stop_reason": "final_answer",
                "steps": step,
            }

        for call in calls:
            name = call.function.name
            try:
                args = json.loads(call.function.arguments or "{}")
            except json.JSONDecodeError:
                args = None

            if name not in TOOLS:
                result = {
                    "error": "unknown_tool",
                    "hint": f"Chỉ có các tool: {list(TOOLS)}",
                }
            elif args is None:
                result = {
                    "error": "bad_arguments",
                    "hint": "arguments phải là JSON object hợp lệ",
                }
            else:
                try:
                    result = TOOLS[name](**args)
                except TypeError as e:
                    result = {"error": "bad_arguments", "hint": str(e)}

            observation = json.dumps(result, ensure_ascii=False)
            log(
                f"  [bước {step}] {name}({json.dumps(args, ensure_ascii=False)}) -> {observation}"
            )
            messages.append(
                {"role": "tool", "tool_call_id": call.id, "content": observation}
            )

            reason = detector.check(name, args or {}, observation)
            if reason:
                log(f"  [DỪNG] phát hiện lặp: {reason}")
                return {
                    "answer": HANDOFF,
                    "stop_reason": f"loop_detected ({reason})",
                    "steps": step,
                }

    log(f"  [DỪNG] hết ngân sách {budget} bước")
    return {
        "answer": HANDOFF,
        "stop_reason": f"budget_exhausted ({budget} bước)",
        "steps": budget,
    }
