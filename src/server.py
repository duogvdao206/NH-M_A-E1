"""
E1 - Event Service (Provider) - EventHub, Doi A
Chay that theo hop dong openapi.yaml v1.2.0. Chi dung thu vien chuan cua Python.

Chay (PowerShell):
    $env:PORT='8001'
    python server.py
Phai thay dong: Serving E1-EventService on 0.0.0.0:8001
Du lieu la du lieu gia, luu trong bo nho (tat server la mat).
"""
import json
import os
import threading
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

PORT = int(os.environ.get("PORT", "8001"))
LOG_FILE = os.environ.get("LOG_FILE", "e1-server.log")

TOKENS = {"demo-admin": "ADMIN", "demo-viewer": "VIEWER"}  # token mo phong, khong phai JWT

LOCK = threading.Lock()
EVENTS = [
    {"id": "evt_001", "title": "Tech Talk: Kien truc Microservices",
     "description": "Chia se kinh nghiem thiet ke he thong phan tan (du lieu gia).",
     "startTime": "2026-12-20T08:30:00Z", "location": "Hoi truong Tang 5",
     "capacity": 150, "availableSeats": 120, "status": "OPEN"},
    {"id": "evt_002", "title": "Workshop Docker (da ket thuc)",
     "description": "Du lieu gia.",
     "startTime": "2026-12-01T08:00:00Z", "location": "Phong Lab 2",
     "capacity": 40, "availableSeats": 0, "status": "CLOSED"},
]
NEXT_ID = [3]


def parse_time(value):
    """Doc chuoi date-time ISO 8601; khong co mui gio thi coi la UTC."""
    if not isinstance(value, str):
        raise ValueError("startTime phai la chuoi")
    dt = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


class Handler(BaseHTTPRequestHandler):
    server_version = "E1-EventService/1.2.0"
    protocol_version = "HTTP/1.1"
    req_id = "-"
    body = b""

    # ---------- tien ich ----------
    def _send(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Request-Id", self.req_id)
        if self.close_connection:
            self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)
        self._log(status)

    def _error(self, status, code, message):
        self._send(status, {"error": code, "message": message})

    def _log(self, status):
        line = "{} | {} | {} {} | status={} | X-Request-Id={}".format(
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            self.client_address[0], self.command, self.path, status, self.req_id)
        print(line, flush=True)
        try:
            with open(LOG_FILE, "a", encoding="utf-8") as f:
                f.write(line + "\n")
        except OSError:
            pass

    def log_message(self, *args):  # tat log mac dinh, dung _log
        pass

    def _begin(self):
        self.req_id = self.headers.get("X-Request-Id") or "srv-" + uuid.uuid4().hex[:8]
        # Luon doc het body (ke ca GET) de khong lam hong request ke tiep tren cung ket noi
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = 0
        self.body = self.rfile.read(length) if length > 0 else b""

    def send_error(self, code, message=None, explain=None):
        """Moi loi do thu vien sinh ra (request hong, method la...) cung tra JSON dung hop dong."""
        self.req_id = self.headers.get("X-Request-Id", "") if getattr(self, "headers", None) else ""
        self.req_id = self.req_id or "srv-" + uuid.uuid4().hex[:8]
        self.close_connection = True
        names = {400: "INVALID_INPUT", 404: "NOT_FOUND", 405: "METHOD_NOT_ALLOWED",
                 501: "NOT_IMPLEMENTED"}
        self.command = getattr(self, "command", None) or "-"
        self.path = getattr(self, "path", "-")
        self._send(code, {"error": names.get(code, "BAD_REQUEST"),
                          "message": "Yêu cầu không hợp lệ hoặc không được hỗ trợ"})

    def _dispatch(self, handler):
        self._begin()
        try:
            handler()
        except Exception as exc:  # 500 dung hop dong
            print("LOI NOI BO:", repr(exc), flush=True)
            self._error(500, "INTERNAL_ERROR", "Lỗi máy chủ nội bộ")

    # ---------- GET ----------
    def do_GET(self):
        self._dispatch(self._get)

    def _get(self):
        url = urlparse(self.path)
        if url.path == "/health":
            return self._send(200, {"status": "UP", "service": "E1-EventService"})
        if url.path == "/v1/events":
            status = parse_qs(url.query).get("status", [None])[0]
            if status is not None and status not in ("OPEN", "CLOSED"):
                return self._error(400, "INVALID_QUERY",
                                   "Tham số status chỉ chấp nhận OPEN hoặc CLOSED")
            with LOCK:
                items = [e for e in EVENTS if status is None or e["status"] == status]
            if not items:
                return self._error(404, "NOT_FOUND", "Không tìm thấy sự kiện phù hợp")
            return self._send(200, items)
        return self._error(404, "NOT_FOUND", "Đường dẫn không tồn tại")

    # ---------- POST ----------
    def do_POST(self):
        self._dispatch(self._post)

    def _post(self):
        raw = self.body
        if urlparse(self.path).path != "/v1/events":
            return self._error(404, "NOT_FOUND", "Đường dẫn không tồn tại")

        # 1) xac thuc / phan quyen
        auth = self.headers.get("Authorization", "")
        token = auth[7:].strip() if auth.lower().startswith("bearer ") else ""
        if token not in TOKENS:
            return self._error(401, "UNAUTHORIZED", "Vui lòng đăng nhập để tạo sự kiện")
        if TOKENS[token] != "ADMIN":
            return self._error(403, "FORBIDDEN", "Chỉ ban tổ chức mới có quyền tạo sự kiện mới")

        # 2) dinh dang du lieu
        if "application/json" not in (self.headers.get("Content-Type") or "").lower():
            return self._error(415, "UNSUPPORTED_MEDIA_TYPE", "Content-Type phải là application/json")

        # 3) kiem tra body
        invalid = lambda: self._error(400, "INVALID_INPUT",
                                      "Thiếu thông tin bắt buộc hoặc dữ liệu sai định dạng")
        try:
            body = json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return invalid()
        if not isinstance(body, dict):
            return invalid()
        title, location = body.get("title"), body.get("location")
        capacity, start_raw = body.get("capacity"), body.get("startTime")
        desc = body.get("description")
        if not (isinstance(title, str) and title.strip() and isinstance(location, str) and location.strip()):
            return invalid()
        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 1:
            return invalid()
        if desc is not None and not isinstance(desc, str):
            return invalid()
        try:
            start = parse_time(start_raw)
        except (ValueError, TypeError):
            return invalid()

        # 4) quy tac nghiep vu
        if start <= datetime.now(timezone.utc):
            return self._error(422, "UNPROCESSABLE_ENTITY",
                               "Thời gian bắt đầu sự kiện phải ở tương lai")
        with LOCK:
            for e in EVENTS:
                if e["title"].strip().lower() == title.strip().lower() \
                        and parse_time(e["startTime"]) == start:
                    return self._error(409, "EVENT_CONFLICT", "Sự kiện đã tồn tại vào khung giờ này")
            event = {"id": "evt_{:03d}".format(NEXT_ID[0]), "title": title.strip(),
                     "description": desc or "", "startTime": start_raw,
                     "location": location.strip(), "capacity": capacity,
                     "availableSeats": capacity, "status": "OPEN"}
            NEXT_ID[0] += 1
            EVENTS.append(event)
        return self._send(201, event)


if __name__ == "__main__":
    srv = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print("Serving E1-EventService on 0.0.0.0:{}".format(PORT), flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("Dung server.")
