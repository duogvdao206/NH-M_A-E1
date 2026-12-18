# FIT4110 - Buổi 3 - Nhóm E1 (EventHub, Đội A)

Provider: **E1 - Sự kiện**. Consumer: E5 (Màn hình), E3 (Đăng ký).
Lớp CNTT 18-11. Ngày làm: 18/12/2026. Toàn bộ dữ liệu là dữ liệu giả.

## Endpoint đã kiểm chứng
`GET /v1/events`, theo `openapi.yaml` phiên bản **1.2.0**. Kiểm thêm `GET /health` và `POST /v1/events`.

## Hai máy đã thử
- Provider: Đào Văn Dương, máy LAPTOP, IP Radmin 26.203.25.171, cổng 8001.
- Consumer: Nguyễn Bắc Nam (E5), máy "nam", IP Radmin 26.160.69.243, dùng Postman.
- Cùng mạng Radmin "NHÓM E1". Server chạy bind 0.0.0.0.

## Ca thành công
- URL: `http://26.203.25.171:8001/v1/events` (GET), status 200, trả mảng sự kiện.
- X-Request-Id: `buoi3-E1-cross-01`. Log provider lúc 10:52:16 từ 26.160.69.243.
- Ảnh consumer: `evidence/02-endpoint-consumer.png`. Ảnh log: `evidence/03-log-provider.png`.
- Ảnh `/health` qua Radmin: `evidence/02a-health-consumer.png` (ID `buoi3-E1-cross-health`).

## Ca lỗi
- POST thiếu trường `title`, status 400, `{"error":"INVALID_INPUT", ...}`.
- X-Request-Id: `buoi3-E1-err-02`. Log provider lúc 11:08:29.
- Ảnh: `evidence/04-ca-loi.png`, `evidence/04a-ca-loi-headers.png`, `evidence/04b-log-ca-loi.png`.
- Giải thích: body thiếu trường bắt buộc nên bị từ chối, gửi lại y nguyên vẫn 400, phải sửa dữ liệu.
- Ca lỗi phụ chạy tại máy provider (409, 401, 403): `evidence/05-ca-loi-phu.png`.

## Kết quả các lượt thử
| Lượt thử | Kết quả | Bằng chứng |
|---|---|---|
| /health tại provider | 200 | evidence/01-health-provider.png |
| Endpoint v1 tại provider | 200 | evidence/01b-endpoint-provider.png |
| /health từ consumer qua Radmin | 200 | evidence/02a-health-consumer.png |
| Endpoint v1 từ consumer qua Radmin | 200 | evidence/02-endpoint-consumer.png |
| Ca lỗi 400 từ consumer | 400 | evidence/04-ca-loi.png |

## Cách chạy server
```
cd src
$env:PORT='8001'
python server.py
```
Cần Python 3, không cần cài thêm thư viện. Log ghi ra màn hình và file `e1-server.log`.
Token mô phỏng của bài lab: `demo-admin` (tạo được sự kiện), `demo-viewer` (bị 403).

## Cấu trúc thư mục
- `openapi.yaml`: hợp đồng v1.2.0
- `src/server.py`: API chạy thật
- `postman/`: collection và environment mẫu
- `registry.md`: IP, cổng, đường dẫn dùng nội bộ lớp
- `evidence/`: ảnh bằng chứng
- `tickets.md`: lỗi và việc còn lại

## Còn thiếu trước buổi 4
Xem `tickets.md`.
