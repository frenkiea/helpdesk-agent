# Helpdesk Agent · Nhà sách AGC

Helpdesk Agent trả lời khách hàng cho **Nhà sách AGC**, một nhà sách online (doanh nghiệp hư cấu).
Bán sách văn học, kỹ năng, thiếu nhi; giao hàng toàn quốc. Mã đơn có dạng `AGC` + 4 chữ số (ví dụ `AGC1024`).

## 5 loại yêu cầu khách hay gửi

| # | Intent | Ví dụ |
|---|--------|-------|
| 1 | `tra_don_hang` | "Đơn AGC1024 của mình giao tới đâu rồi?" |
| 2 | `tra_ton_kho` | "Shop còn cuốn Nhà Giả Kim không?" |
| 3 | `doi_tra` | "Sách mình nhận bị rách trang, đổi được không?" |
| 4 | `hoi_chinh_sach` | "Đơn bao nhiêu thì được freeship?" |
| 5 | `khieu_nai` | "Giao trễ cả tuần mà không ai báo!" |

Câu không thuộc loại nào được xếp vào `khac`.

## Cài đặt

    python -m venv .venv
    pip install -r requirements.txt