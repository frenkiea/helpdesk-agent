import argparse
from datetime import datetime
from pathlib import Path

from helpdesk.agent import run_agent
from helpdesk.llm import MODEL
from helpdesk.schemas import classify

QUESTIONS = [
    "đơn 1024 của mình tới đâu rồi, sđt 0901 234 567",
    "Shop còn Đắc Nhân Tâm không? Nếu hết thì Nhà Giả Kim giá bao nhiêu?",
    "Kiểm tra giúp mình đơn AGC9999",
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--budget", type=int, default=6)
    parser.add_argument("--out", default="runs/buoi1.txt")
    args = parser.parse_args()

    lines = []

    def log(s=""):
        print(s)
        lines.append(s)

    log(
        f"# Helpdesk Agent · Nhà sách AGC · model={MODEL} · budget={args.budget} · {datetime.now():%Y-%m-%d %H:%M}"
    )
    for i, q in enumerate(QUESTIONS, 1):
        log(f"\n=== Câu {i}: {q}")
        try:
            log(f"  [phân loại] {classify(q).model_dump_json()}")
        except ValueError as e:
            log(f"  [phân loại] lỗi: {e}")
        result = run_agent(q, budget=args.budget, log=log)
        log(f"  [stop_reason] {result['stop_reason']} · steps={result['steps']}")
        log(f"  [trả lời] {result['answer']}")

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nĐã lưu {args.out}")


if __name__ == "__main__":
    main()
