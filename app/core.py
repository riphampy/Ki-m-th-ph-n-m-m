import re
from functools import wraps
from flask import request, session, g, jsonify
from .models import db, User

FIELD_LABELS = {
    "name": "Tên", "email": "Email", "password": "Mật khẩu",
    "old_password": "Mật khẩu cũ", "new_password": "Mật khẩu mới",
    "phone": "Số điện thoại", "address": "Địa chỉ", "recipient_name": "Tên người nhận",
    "product_id": "Mã sản phẩm", "category_id": "Danh mục", "brand": "Hãng",
    "description": "Mô tả", "price": "Giá", "stock": "Tồn kho", "quantity": "Số lượng",
    "unit_cost": "Giá nhập", "note": "Ghi chú", "rating": "Điểm đánh giá",
    "comment": "Nội dung đánh giá", "is_locked": "Trạng thái khóa", "status": "Trạng thái",
    "payment_method": "Phương thức thanh toán", "count": "Số đơn mẫu",
    "page": "Trang", "page_size": "Số phần tử mỗi trang", "search": "Từ khóa tìm kiếm",
    "min_price": "Giá tối thiểu", "max_price": "Giá tối đa", "sort": "Thứ tự sắp xếp",
    "threshold": "Ngưỡng tồn kho", "from": "Ngày bắt đầu", "to": "Ngày kết thúc",
    "group_by": "Cách nhóm báo cáo", "role": "Vai trò", "body": "Nội dung yêu cầu",
}

def field_label(key):
    return FIELD_LABELS.get(key, "Trường dữ liệu")

class ApiError(Exception):
    def __init__(self, message, status=400, errors=None):
        self.message, self.status, self.errors = message, status, errors or {}

def fail(field, message, status=400):
    raise ApiError(message, status, {field: message})

def ok(data=None, message="Thành công", status=200):
    return jsonify(success=True, data=data, message=message), status

def body(allowed):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        fail("body", "Nội dung yêu cầu phải là một đối tượng JSON")
    extra = set(data) - set(allowed.split())
    if extra:
        fail(sorted(extra)[0], "Yêu cầu chứa trường dữ liệu không được hỗ trợ")
    return data

def string(data, key, low, high, optional=False, strip=True):
    if optional and key not in data:
        return None
    value = data.get(key)
    if not isinstance(value, str):
        fail(key, f"{field_label(key)} phải là chuỗi ký tự")
    value = value.strip() if strip else value
    if not low <= len(value) <= high:
        fail(key, f"{field_label(key)} phải dài từ {low} đến {high} ký tự")
    return value

def integer(data, key, low, high, default=None, query=False):
    value = data.get(key, default)
    if query and isinstance(value, str) and re.fullmatch(r"[0-9]+", value):
        digits = value.lstrip('0') or '0'
        # Reject out-of-range input before Python's integer-string size limit.
        if len(digits) <= len(str(high)):
            value = int(digits)
    if type(value) is not int or not low <= value <= high:
        fail(key, f"{field_label(key)} phải là số nguyên từ {low} đến {high}")
    return value

def email(data):
    value = string(data, "email", 3, 100).casefold()
    local = r"[a-z0-9!#$%&'*+/=?^_`{|}~-]+"
    domain = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
    if not re.fullmatch(local + r"(?:\." + local + r")*@(?:" + domain + r"\.)+[a-z]{2,63}", value):
        fail("email", "Email không đúng định dạng")
    return value

def password(data, key="password"):
    value = data.get(key)
    if not isinstance(value, str) or not 8 <= len(value) <= 32:
        fail(key, "Mật khẩu phải có từ 8 đến 32 ký tự")
    for pattern, label in [(r"[A-Z]", "chữ hoa"), (r"[a-z]", "chữ thường"), (r"[0-9]", "chữ số"), (r"(?:[^\w\s]|_)", "ký tự đặc biệt")]:
        if not re.search(pattern, value):
            fail(key, "Mật khẩu phải có ít nhất 1 " + label)
    return value

def phone(data):
    value = data.get("phone")
    if not isinstance(value, str) or not re.fullmatch(r"0[35789][0-9]{8}", value):
        fail("phone", "Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 03, 05, 07, 08 hoặc 09")
    return value

def auth(role=None):
    def decorate(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            user = db.session.get(User, session.get("user_id")) if session.get("user_id") else None
            if user is None:
                raise ApiError("Bạn chưa đăng nhập", 401)
            if user.is_locked:
                raise ApiError("Tài khoản đã bị khóa", 403)
            if role and user.role != role:
                raise ApiError("Bạn không có quyền thực hiện chức năng này", 403)
            g.user = user
            return fn(*args, **kwargs)
        return wrapped
    return decorate

def serialize(obj):
    result = {}
    for column in obj.__table__.columns:
        if column.name in ("password_hash", "name_key"):
            continue
        value = getattr(obj, column.name)
        result[column.name] = value.isoformat() if hasattr(value, "isoformat") else value
    return result

def paginate(query, serializer=serialize):
    page = integer(request.args, "page", 1, 1000000, 1, True)
    size = integer(request.args, "page_size", 1, 50, 12, True)
    total = query.order_by(None).count()
    return {"items": [serializer(x) for x in query.offset((page-1)*size).limit(size)], "page": page, "page_size": size, "total": total}

def get_or_404(model, id):
    obj = db.session.get(model, id)
    if obj is None or getattr(obj, "is_active", True) is False:
        raise ApiError("Không tìm thấy dữ liệu hoặc sản phẩm đã bị xóa", 404)
    return obj
