# Tickets - Nhóm E1

| Mã | Bước tái hiện | Kỳ vọng → thực tế | Bằng chứng, ID | Người xử lý, hạn | Đã xác nhận |
|---|---|---|---|---|---|
| T-01 | So `openapi.yaml` 1.1.0 với 1.2.0 | Hợp đồng đổi (thêm mã lỗi 400/401/404 cho GET, 401/403/415/422 cho POST, 503 cho health, thêm bearerAuth, sửa IP servers, GET không bắt buộc token) nhưng số phiên bản vẫn 1.1.0 → đã nâng lên 1.2.0. E5 và E3 phải gửi `Authorization: Bearer demo-admin` khi POST | `openapi.yaml` | Nhóm E1, trước buổi 4 | ☐ Chưa |
| T-02 | Postman: gửi GET kèm body JSON, rồi POST trên cùng kết nối | Kỳ vọng: POST trả JSON 400 `INVALID_INPUT` → thực tế (server cũ): trang HTML "Bad request syntax", không có dòng log `buoi3-E1-err-01`. Nguyên nhân: server không đọc hết body của GET. Đã sửa: luôn đọc hết body, mọi lỗi trả JSON; gọi lại thành công với `buoi3-E1-err-02` | log 10:59:46, 11:01:27, 11:08:29 | Nhóm E1, đã sửa trong `src/server.py` | ☐ Chưa |
| T-03 | `GET /v1/events?status=...` khi không có sự kiện phù hợp | Hợp đồng quy định 404 `NOT_FOUND`; danh sách rỗng thông thường nên là 200 với mảng rỗng. Cần E5 và E3 thống nhất có đổi hợp đồng không | `openapi.yaml` (GET /v1/events, 404) | Nhóm E1 + E5 + E3, trước buổi 4 | ☐ Chưa |
