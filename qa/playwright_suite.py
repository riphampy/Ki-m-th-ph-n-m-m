"""Playwright UI tests with isolated contexts, retrying assertions and trace evidence."""
import os
import json
import re
import unittest
from contextlib import contextmanager
from pathlib import Path
from urllib.request import Request, urlopen
from playwright.sync_api import sync_playwright, expect
from app.models import db, Review


class ShopUI(unittest.TestCase):
    base_url = ''
    page = None
    observations = []
    evidence_dir = Path('qa/results')

    def setUp(self):
        self.observations = []
        self.checks = []
        self.page = None
        with urlopen(Request(self.base_url + '/api/test/reset', method='POST'), timeout=10) as response:
            self.assertEqual(response.status, 200)
        self.playwright = sync_playwright().start()
        self.addCleanup(self.playwright.stop)
        self.browser = self.playwright.chromium.launch(headless=os.environ.get('HEADLESS', '1') != '0')
        self.addCleanup(self.browser.close)
        type(self).browser_version = self.browser.version
        self.context = self.browser.new_context(viewport={'width': 1440, 'height': 1000}, locale='vi-VN')
        self.addCleanup(self.context.close)
        self.context.tracing.start(screenshots=True, snapshots=True, sources=True)
        self.page = self.context.new_page()
        self.page.set_default_timeout(12000)
        expect.set_options(timeout=12000)

    def tearDown(self):
        if self.page:
            case = self._testMethodName.split('_')[1]
            (self.evidence_dir / f'{case}-checks.json').write_text(json.dumps(self.checks, ensure_ascii=False, indent=2), encoding='utf-8')
            try:
                self.page.screenshot(path=str(self.evidence_dir / f'{case}.png'), full_page=True)
                (self.evidence_dir / f'{case}.html').write_text(self.page.content(), encoding='utf-8')
            finally:
                self.context.tracing.stop(path=str(self.evidence_dir / f'{case}-trace.zip'))

    def el(self, tid):
        locator = self.page.get_by_test_id(tid)
        expect(locator).to_be_visible()
        return locator

    def go(self, path):
        self.page.goto(self.base_url + path)

    def click(self, tid):
        self.page.get_by_test_id(tid).click()

    def fill(self, tid, value):
        locator = self.page.get_by_test_id(tid)
        locator.fill(str(value))
        expect(locator).to_have_value(str(value))

    def fill_price(self, tid, value):
        locator = self.page.get_by_test_id(tid)
        locator.fill(str(value))
        expect(locator).to_have_value(format(value, ','))

    @contextmanager
    def ui_check(self, label, expected, read_actual):
        record = {'label': label, 'expected': expected, 'actual': None, 'result': 'Blocked'}
        try:
            yield
            record['result'] = 'Pass'
        except AssertionError as error:
            record['result'] = 'Fail'
            record['detail'] = str(error)
            raise
        except Exception as error:
            record['detail'] = str(error)
            raise
        finally:
            # Reading evidence must not hide the original assertion failure.
            try:
                record['actual'] = read_actual()
            except Exception as error:
                record['actual_unavailable'] = str(error)
            self.checks.append(record)

    def value_is(self, tid, expected, label=None):
        locator = self.page.get_by_test_id(tid)
        with self.ui_check(label or f'Giá trị ô {tid}', str(expected), lambda: locator.input_value(timeout=1000)):
            expect(locator).to_have_value(str(expected))

    def text_is(self, tid, expected):
        locator = self.page.get_by_test_id(tid)
        if tid == 'toast-message':
            locator = locator.locator('#toast-text')
        with self.ui_check(f'Nội dung {tid}', expected, lambda: locator.inner_text(timeout=1000)):
            expect(locator).to_have_text(expected)
        self.observations.append(f'{tid}: {locator.inner_text()}')

    def money_is(self, tid, expected):
        locator = self.page.get_by_test_id(tid)
        amount = format(expected, ',').replace(',', '.')
        with self.ui_check(f'Số tiền {tid} (VND)', expected,
                           lambda: int(re.sub(r'\D', '', locator.inner_text(timeout=1000)))):
            expect(locator).to_have_text(re.compile(r'^(?:Tổng cộng: )?' + re.escape(amount) + r'\s*₫$'))
            self.assertEqual(int(re.sub(r'\D', '', locator.inner_text())), expected)
        self.observations.append(f'{tid}: {expected} VND')

    def login(self, admin=False, email=None, password=None):
        self.go('/login.html')
        self.fill('login-email-input', email or ('admin@test.com' if admin else 'customer1@test.com'))
        self.fill('login-password-input', password or ('Admin@123' if admin else 'Customer@123'))
        self.click('login-submit-button')
        self.page.wait_for_url(self.base_url + ('/admin/index.html' if admin else '/index.html'))
        self.el('nav-user-name')

    def add(self, quantity=1):
        self.go('/product.html?id=4')
        self.fill('product-quantity-input', quantity)
        self.click('product-add-to-cart-button-4')
        self.text_is('toast-message', 'Đã thêm sản phẩm vào giỏ')

    def register_form(self, **changes):
        self.go('/register.html')
        data = dict(name='Người kiểm thử', email='ui.qa@test.com', password='Testing@123', phone='0912345678', address='123 Nguyễn Trãi, Hà Nội')
        data.update(changes)
        for key, value in data.items():
            self.fill(f'register-{key}-' + ('textarea' if key == 'address' else 'input'), value)
        self.click('register-submit-button')

    def product_form(self):
        self.login(admin=True)
        self.go('/admin/products.html')
        self.click('admin-product-add-button')
        for key, value in dict(name='CPU Playwright QA', brand='QA', price=1000, stock=10).items():
            self.fill(f'admin-product-{key}-input', value)

    def search_admin(self, term):
        self.fill('admin-product-search-input', term)
        self.click('admin-product-search-button')

    def check(self, label, actual, expected):
        self.checks.append({'label': label, 'actual': actual, 'expected': expected})
        self.assertEqual(actual, expected, label)
        self.observations.append(f'{label}: {actual}')

    def api_call(self, client, method, path, data=None, status=200):
        response = client.fetch(self.base_url + '/api' + path, method=method, **({'data': data} if data is not None else {}))
        body = response.json()
        self.checks.append({'method': method, 'path': path, 'status': response.status, 'expected_status': status, 'response': body})
        self.assertEqual(response.status, status, body)
        self.assertEqual(body['success'], status < 400, body)
        return body['data'] if status < 400 else body

    def api_client(self, admin=False, email=None):
        client = self.playwright.request.new_context()
        self.addCleanup(client.dispose)
        self.api_call(client, 'POST', '/auth/login', {'email': email or ('admin@test.com' if admin else 'customer1@test.com'), 'password': 'Admin@123' if admin else 'Customer@123'})
        return client

    def prepare_order(self, customer, product_id=5, status='COMPLETED'):
        self.api_call(customer, 'POST', '/cart/items', {'product_id': product_id, 'quantity': 1}, 201)
        order = self.api_call(customer, 'POST', '/orders', {'recipient_name': 'Khách kiểm thử', 'phone': '0912345678', 'address': '123 Nguyễn Trãi, Hà Nội'}, 201)
        if status == 'CANCELLED':
            self.api_call(customer, 'PUT', f"/orders/{order['id']}/cancel")
        elif status != 'PENDING':
            admin = self.api_client(admin=True)
            for target in ('CONFIRMED', 'SHIPPING', 'COMPLETED'):
                self.api_call(admin, 'PUT', f"/admin/orders/{order['id']}/status", {'status': target})
                if target == status:
                    break
        return order

    def review_denied(self, product_id=5):
        self.go(f'/product.html?id={product_id}')
        expect(self.el('product-review-purchase-required')).to_contain_text('đơn hàng hoàn thành')
        expect(self.page.get_by_test_id('product-review-submit-button')).to_have_count(0)
        result = self.api_call(self.context.request, 'POST', f'/products/{product_id}/reviews', {'rating': 5, 'comment': 'Sản phẩm hoạt động rất tốt'}, 403)
        self.check('Thông báo từ chối', result['message'], 'Bạn chỉ có thể đánh giá sản phẩm đã mua trong đơn hàng hoàn thành')
        self.check('Quyền đánh giá', self.api_call(self.context.request, 'GET', f'/products/{product_id}')['can_review'], False)
        self.check('Số đánh giá sau khi bị từ chối', self.api_call(self.context.request, 'GET', f'/products/{product_id}/reviews')['total'], 0)

    def legacy_review(self, user_id=2):
        # Explicit legacy fixture only in this runner's temporary DB; no production reset or test API.
        with self.qa_app.app_context():
            review = Review(user_id=user_id, product_id=5, rating=1, comment='Đánh giá cũ chưa có đơn mua hợp lệ')
            db.session.add(review)
            db.session.commit()
            review_id = review.id
        self.checks.append({'fixture': 'legacy_review', 'database': 'isolated temporary DB', 'id': review_id, 'user_id': user_id, 'product_id': 5, 'rating': 1})
        return review_id

    def admin_filter(self, category='1', minimum=3000000, maximum=3400000, search='i5-12'):
        self.fill('admin-product-search-input', search)
        self.el('admin-product-filter-category-id-select').select_option(category)
        self.fill_price('admin-product-filter-min-price-input', minimum)
        self.fill_price('admin-product-filter-max-price-input', maximum)
        with self.page.expect_response(lambda r: '/api/products?' in r.url) as response:
            self.click('admin-product-search-button')
        self.assertEqual(response.value.status, 200)

    def test_TC01_login_customer(self):
        self.login()
        self.text_is('nav-user-name', 'Khách hàng 1')
        self.el('nav-cart-link')

    def test_TC02_login_admin(self):
        self.login(admin=True)
        self.el('admin-nav-products-link')
        self.text_is('nav-user-name', 'Quản trị viên')

    def test_TC03_login_wrong(self):
        self.go('/login.html')
        self.fill('login-email-input', 'customer1@test.com')
        self.fill('login-password-input', 'wrong')
        self.click('login-submit-button')
        self.text_is('login-error-message', 'Email hoặc mật khẩu không đúng')
        self.assertTrue(self.page.url.endswith('/login.html'))

    def test_TC04_register_valid(self):
        self.register_form()
        self.page.wait_for_url(self.base_url + ('/login.html'))
        self.text_is('toast-message', 'Đăng ký thành công')
        self.login(email='ui.qa@test.com', password='Testing@123')
        self.text_is('nav-user-name', 'Người kiểm thử')

    def test_TC05_register_duplicate(self):
        self.register_form(email='CUSTOMER1@TEST.COM')
        self.text_is('register-email-error', 'Email đã được sử dụng')

    def test_TC06_register_password_short(self):
        self.register_form(password='Abcd1!a')
        self.text_is('register-password-error', 'Mật khẩu phải có từ 8 đến 32 ký tự')

    def test_TC07_customer_admin_denied(self):
        self.login()
        self.go('/admin/products.html')
        self.text_is('access-denied-message', 'Bạn không có quyền truy cập')
        expect(self.page.locator('[data-testid="admin-product-add-button"]')).to_have_count(0)

    def test_TC08_search(self):
        self.go('/index.html')
        self.fill('search-input', 'i5-12400f')
        self.click('search-button')
        self.text_is('product-card-name-4', 'Intel Core i5-12400F')
        expect(self.page.locator('[data-testid^="product-card-name-"]')).to_have_count(1)

    def test_TC09_search_empty(self):
        self.go('/index.html')
        self.fill('search-input', 'NO_SUCH_PART_QA')
        self.click('search-button')
        self.text_is('index-empty-message', 'Không tìm thấy sản phẩm phù hợp')
        expect(self.page.locator('[data-testid^="product-card-name-"]')).to_have_count(0)

    def test_TC10_price_filter(self):
        self.go('/index.html')
        self.el('filter-category-select').select_option('1')
        self.el('filter-brand-select').select_option('Intel')
        self.fill_price('filter-min-price-input', 3000000)
        self.fill_price('filter-max-price-input', 3400000)
        with self.page.expect_response(lambda response: '/api/products?' in response.url) as response:
            self.el('sort-select').select_option('price_asc')
        self.assertNotIn('min_price=', response.value.url)
        self.assertNotIn('category_id=', response.value.url)
        self.text_is('home-results-count', '100 sản phẩm')
        self.click('pagination-next-button')
        self.text_is('pagination-current-page', 'Trang 2 / 9')
        self.text_is('home-results-count', '100 sản phẩm')
        self.click('filter-apply-button')
        expect(self.page.locator('[data-testid^="product-card-name-"]')).to_have_count(2)
        expect(self.page.locator('[data-testid^="product-card-name-"]')).to_have_text(['Intel Core i5-12400F', 'Intel Core i5-12500'])
        self.money_is('product-card-price-4', 3000000)
        self.money_is('product-card-price-5', 3400000)
        self.fill_price('filter-min-price-input', 8000000)
        self.el('filter-category-select').select_option('3')
        self.click('search-button')
        self.text_is('home-results-count', '2 sản phẩm')
        self.el('sort-select').select_option('price_desc')
        expect(self.page.locator('[data-testid^="product-card-name-"]')).to_have_text(['Intel Core i5-12500', 'Intel Core i5-12400F'])
        self.click('filter-reset-button')
        self.text_is('home-results-count', '100 sản phẩm')
        expect(self.el('filter-min-price-input')).to_have_value('')

    def test_TC11_filter_invalid(self):
        self.go('/index.html')
        self.fill_price('filter-min-price-input', 2000)
        self.fill_price('filter-max-price-input', 1000)
        self.click('filter-apply-button')
        self.text_is('filter-min-price-error', 'Giá tối thiểu không được lớn hơn giá tối đa')
        with self.page.expect_response(lambda response: '/api/products?' in response.url) as response:
            self.el('sort-select').select_option('price_asc')
        self.assertEqual(response.value.status, 200)
        self.assertNotIn('min_price=', response.value.url)
        self.text_is('home-results-count', '100 sản phẩm')

    def test_TC12_cart_update(self):
        self.login()
        self.add()
        self.go('/cart.html')
        self.fill('cart-item-quantity-input-4', 2)
        self.click('cart-item-update-button-4')
        self.money_is('cart-item-subtotal-4', 6000000)
        self.money_is('cart-total-amount', 6000000)
        self.page.reload()
        self.value_is('cart-item-quantity-input-4', '2', 'Số lượng giỏ hàng sau khi tải lại trang')
        self.money_is('cart-total-amount', 6000000)

    def test_TC13_cart_quantity_zero(self):
        self.login()
        self.add()
        self.go('/cart.html')
        quantity = self.el('cart-item-quantity-input-4')
        expect(quantity).to_have_attribute('min', '1')
        for value in ('0', '-1'):
            quantity.fill(value)
            expect(quantity).to_have_value('1')
        quantity.press('ArrowDown')
        expect(quantity).to_have_value('1')
        self.click('cart-item-update-button-4')
        self.money_is('cart-total-amount', 3000000)
        self.page.reload()
        expect(self.el('cart-item-quantity-input-4')).to_have_value('1')
        self.money_is('cart-total-amount', 3000000)

    def test_TC14_cart_quantity_stock_limit(self):
        self.login()
        self.add(103)
        self.go('/cart.html')
        quantity = self.el('cart-item-quantity-input-4')
        expect(quantity).to_have_value('103')
        expect(quantity).to_have_attribute('max', '103')
        quantity.press('ArrowUp')
        expect(quantity).to_have_value('103')
        self.money_is('cart-total-amount', 309000000)

    def test_TC15_cart_quantity_above_stock(self):
        self.login()
        self.go('/product.html?id=4')
        expect(self.page.get_by_test_id('product-back-link')).to_have_count(0)
        quantity = self.el('product-quantity-input')
        expect(quantity).to_have_attribute('min', '1')
        expect(quantity).to_have_attribute('max', '103')
        quantity.fill('104')
        expect(quantity).to_have_value('103')
        quantity.press('ArrowUp')
        expect(quantity).to_have_value('103')
        self.click('product-add-to-cart-button-4')
        self.text_is('toast-message', 'Đã thêm sản phẩm vào giỏ')
        self.go('/cart.html')
        expect(self.el('cart-item-quantity-input-4')).to_have_value('103')
        self.money_is('cart-total-amount', 309000000)

    def test_TC16_cart_delete(self):
        self.login()
        self.add()
        self.go('/cart.html')
        self.click('cart-item-remove-button-4')
        self.click('confirm-dialog-yes-button')
        self.money_is('cart-total-amount', 0)
        expect(self.page.locator('[data-testid="cart-item-row-4"]')).to_have_count(0)

    def test_TC17_checkout_cancel(self):
        self.login()
        self.add(2)
        self.go('/checkout.html')
        self.money_is('checkout-total-amount', 6000000)
        self.click('checkout-submit-button')
        self.page.wait_for_url(self.base_url + ('/order-detail.html?id=11'))
        self.text_is('order-status-11', 'Chờ xác nhận')
        self.text_is('order-detail-quantity-4', '2')
        self.money_is('order-detail-total-amount', 6000000)
        self.click('order-cancel-button-11')
        self.click('confirm-dialog-yes-button')
        self.text_is('order-status-11', 'Đã hủy')
        self.go('/cart.html')
        self.money_is('cart-total-amount', 0)

    def test_TC18_profile_update(self):
        self.login()
        self.go('/profile.html')
        self.fill('profile-name-input', 'Khách QA cập nhật')
        self.click('profile-submit-button')
        self.text_is('nav-user-name', 'Khách QA cập nhật')
        self.page.reload()
        expect(self.el('profile-name-input')).to_have_value('Khách QA cập nhật')

    def test_TC19_product_create(self):
        self.product_form()
        self.click('admin-product-submit-button')
        self.text_is('admin-product-name-101', 'CPU Playwright QA')
        self.money_is('admin-product-price-101', 1000)
        self.text_is('admin-product-stock-101', '10')
        self.go('/product.html?id=101')
        self.text_is('product-name-text', 'CPU Playwright QA')

    def test_TC20_product_edit(self):
        self.login(admin=True)
        self.go('/admin/products.html')
        self.search_admin('i5-12400f')
        self.click('admin-product-edit-button-4')
        self.fill('admin-product-price-input', 4500000)
        self.click('admin-product-submit-button')
        self.money_is('admin-product-price-4', 4500000)
        self.go('/product.html?id=4')
        self.money_is('product-price-amount', 4500000)

    def test_TC21_product_delete(self):
        self.login(admin=True)
        self.go('/admin/products.html')
        self.search_admin('i5-12400f')
        self.click('admin-product-delete-button-4')
        self.click('confirm-dialog-yes-button')
        self.text_is('admin-products-count', '0 sản phẩm đang bán')
        self.go('/product.html?id=4')
        self.text_is('product-page-error-message', 'Không tìm thấy dữ liệu hoặc sản phẩm đã bị xóa')

    def test_TC22_product_invalid_price(self):
        self.product_form()
        self.fill('admin-product-price-input', 999)
        self.click('admin-product-submit-button')
        self.text_is('admin-product-price-error', 'Giá phải là số nguyên từ 1000 đến 500000000')

    def test_TC23_receipt(self):
        self.login(admin=True)
        self.go('/admin/inventory.html')
        self.el('admin-inventory-product-id-select').select_option('4')
        self.fill('admin-inventory-quantity-input', 3)
        self.fill('admin-inventory-unit-cost-input', 1000)
        self.click('admin-inventory-submit-button')
        self.text_is('admin-inventory-quantity-1', '3')
        self.money_is('admin-inventory-cost-1', 1000)
        self.go('/product.html?id=4')
        self.text_is('product-stock-quantity', 'Còn 106 sản phẩm')

    def test_TC24_revenue(self):
        self.login(admin=True)
        # Playwright fills native date inputs using ISO dates.
        for key, value in [('from', '2026-01-01'), ('to', '2026-03-31')]:
            self.fill(f'admin-report-{key}-input', value)
        self.click('admin-report-submit-button')
        self.money_is('admin-report-total-amount', 22800000)
        self.money_is('admin-report-revenue-amount-2026-01-06', 4200000)
        self.money_is('admin-report-revenue-amount-2026-01-11', 18600000)
        self.text_is('admin-report-order-count-2026-01-06', '1')
        self.text_is('admin-report-order-count-2026-01-11', '1')

    def test_TC25_user_lock_unlock(self):
        self.login(admin=True)
        self.go('/admin/users.html')
        self.click('admin-user-lock-button-2')
        self.click('confirm-dialog-yes-button')
        self.text_is('admin-user-status-2', 'Đã khóa')
        self.click('admin-user-unlock-button-2')
        self.text_is('admin-user-status-2', 'Đang hoạt động')
        self.click('nav-logout-button')
        self.page.wait_for_url(self.base_url + ('/index.html'))
        self.el('nav-login-link')
        self.login()
        self.text_is('nav-user-name', 'Khách hàng 1')

    def test_TC37_review_completed_purchase(self):
        self.login()
        self.prepare_order(self.context.request)
        self.go('/product.html?id=5')
        self.check('Quyền đánh giá', self.api_call(self.context.request, 'GET', '/products/5')['can_review'], True)
        self.fill('product-review-comment-textarea', 'Sản phẩm đã mua và sử dụng rất tốt')
        with self.page.expect_response(lambda r: '/api/products/5/reviews' in r.url and r.request.method == 'POST') as response:
            self.click('product-review-submit-button')
        self.check('HTTP tạo đánh giá', response.value.status, 201)
        result = response.value.json()
        self.check('JSON thành công', result['success'], True)
        review = result['data']
        self.check('Dữ liệu đánh giá', [review['user_id'], review['product_id'], review['rating'], review['comment']], [2, 5, 5, 'Sản phẩm đã mua và sử dụng rất tốt'])
        self.text_is(f"product-review-comment-{review['id']}", 'Sản phẩm đã mua và sử dụng rất tốt')
        self.page.reload()
        self.text_is(f"product-review-comment-{review['id']}", 'Sản phẩm đã mua và sử dụng rất tốt')
        self.text_is('product-rating-value', 'Điểm đánh giá: 5/5')

    def test_TC38_review_without_purchase(self):
        self.login()
        self.review_denied()

    def test_TC39_review_unfinished_order(self):
        self.login()
        order = self.prepare_order(self.context.request, status='PENDING')
        admin = self.api_client(admin=True)
        for status in ('PENDING', 'CONFIRMED', 'SHIPPING'):
            if status != 'PENDING':
                self.api_call(admin, 'PUT', f"/admin/orders/{order['id']}/status", {'status': status})
            self.check('Trạng thái đơn đang kiểm tra', self.api_call(self.context.request, 'GET', f"/orders/{order['id']}")['status'], status)
            self.review_denied()

    def test_TC40_review_cancelled_order(self):
        self.login()
        order = self.prepare_order(self.context.request, status='CANCELLED')
        self.check('Trạng thái đơn', self.api_call(self.context.request, 'GET', f"/orders/{order['id']}")['status'], 'CANCELLED')
        self.review_denied()

    def test_TC41_review_other_customer_purchase(self):
        buyer = self.api_client()
        self.prepare_order(buyer)
        self.login(email='customer2@test.com')
        self.review_denied()

    def test_TC42_review_other_product(self):
        self.login()
        self.prepare_order(self.context.request, product_id=5)
        self.review_denied(product_id=6)

    def test_TC43_review_duplicate(self):
        self.login()
        self.prepare_order(self.context.request)
        data = {'rating': 5, 'comment': 'Sản phẩm hoạt động rất tốt'}
        self.api_call(self.context.request, 'POST', '/products/5/reviews', data, 201)
        error = self.api_call(self.context.request, 'POST', '/products/5/reviews', {'rating': 1, 'comment': 'Nội dung đánh giá gửi trùng'}, 409)
        self.check('Thông báo trùng', error['message'], 'Bạn đã đánh giá sản phẩm này')
        reviews = self.api_call(self.context.request, 'GET', '/products/5/reviews')
        self.check('Số đánh giá', reviews['total'], 1)
        self.check('Đánh giá ban đầu giữ nguyên', [reviews['items'][0]['rating'], reviews['items'][0]['comment']], [5, data['comment']])
        self.go('/product.html?id=5')
        self.text_is('product-rating-value', 'Điểm đánh giá: 5/5')

    def test_TC44_review_edit_verified(self):
        self.login()
        self.prepare_order(self.context.request)
        review = self.api_call(self.context.request, 'POST', '/products/5/reviews', {'rating': 5, 'comment': 'Sản phẩm hoạt động rất tốt'}, 201)
        self.go('/product.html?id=5')
        self.click(f"product-review-edit-button-{review['id']}")
        prefix = f"review-edit-{review['id']}"
        self.el(prefix + '-rating-select').select_option('1')
        self.fill(prefix + '-comment-textarea', 'Nội dung cập nhật sau khi sử dụng')
        with self.page.expect_response(lambda r: f"/api/reviews/{review['id']}" in r.url and r.request.method == 'PUT') as response:
            self.click(prefix + '-submit-button')
        self.check('HTTP sửa đánh giá', response.value.status, 200)
        self.page.reload()
        self.text_is(f"product-review-comment-{review['id']}", 'Nội dung cập nhật sau khi sử dụng')
        self.text_is('product-rating-value', 'Điểm đánh giá: 1/5')
        saved = self.api_call(self.context.request, 'GET', '/products/5/reviews')
        self.check('Đánh giá lưu sau sửa', [saved['total'], saved['items'][0]['rating'], saved['items'][0]['comment']], [1, 1, 'Nội dung cập nhật sau khi sử dụng'])

    def test_TC45_review_edit_without_purchase(self):
        self.login()
        review_id = self.legacy_review()
        error = self.api_call(self.context.request, 'PUT', f'/reviews/{review_id}', {'rating': 5, 'comment': 'Nội dung không được phép lưu'}, 403)
        self.check('Thông báo từ chối sửa', error['message'], 'Bạn chỉ có thể đánh giá sản phẩm đã mua trong đơn hàng hoàn thành')
        with self.qa_app.app_context():
            saved = db.session.get(Review, review_id)
            self.check('Đánh giá cũ không bị sửa', [saved.rating, saved.comment], [1, 'Đánh giá cũ chưa có đơn mua hợp lệ'])
        self.go('/product.html?id=5')
        expect(self.page.get_by_test_id(f'product-review-edit-button-{review_id}')).to_have_count(0)
        expect(self.el('product-review-purchase-required')).to_be_visible()

    def test_TC46_rating_excludes_legacy_review(self):
        self.login()
        self.prepare_order(self.context.request)
        valid = self.api_call(self.context.request, 'POST', '/products/5/reviews', {'rating': 5, 'comment': 'Sản phẩm hoạt động rất tốt'}, 201)
        legacy_id = self.legacy_review(user_id=3)
        reviews = self.api_call(self.context.request, 'GET', '/products/5/reviews')
        self.check('Số đánh giá công khai', reviews['total'], 1)
        self.check('Chỉ hiển thị người mua hợp lệ', [r['id'] for r in reviews['items']], [valid['id']])
        self.check('Điểm trung bình hợp lệ', self.api_call(self.context.request, 'GET', '/products/5')['average_rating'], 5)
        with self.qa_app.app_context():
            self.check('Dữ liệu cũ được giữ', Review.query.filter_by(product_id=5).count(), 2)
        self.go('/product.html?id=5')
        self.text_is('product-rating-value', 'Điểm đánh giá: 5/5')
        expect(self.page.get_by_test_id(f'product-review-item-{legacy_id}')).to_have_count(0)
        expect(self.el(f"product-review-item-{valid['id']}")).to_be_visible()

    def test_TC47_cart_cumulative_stock(self):
        self.login()
        admin = self.api_client(admin=True)
        self.api_call(admin, 'PUT', '/admin/products/4', {'stock': 20})
        first = self.api_call(self.context.request, 'POST', '/cart/items', {'product_id': 4, 'quantity': 11}, 201)
        self.check('Sau thêm 11', [first['items'][0]['quantity'], first['total']], [11, 33000000])
        second = self.api_call(self.context.request, 'POST', '/cart/items', {'product_id': 4, 'quantity': 9}, 201)
        self.check('Sau thêm tiếp 9', [len(second['items']), second['items'][0]['quantity'], second['total']], [1, 20, 60000000])
        error = self.api_call(self.context.request, 'POST', '/cart/items', {'product_id': 4, 'quantity': 1}, 409)
        self.check('Thông báo vượt kho', error['message'], 'Sản phẩm Intel Core i5-12400F chỉ còn 20 trong kho')
        after = self.api_call(self.context.request, 'GET', '/cart')
        self.assertEqual(after, second)
        self.check('Giỏ sau từ chối', [after['items'][0]['quantity'], after['total']], [20, 60000000])
        self.go('/cart.html')
        expect(self.el('cart-item-quantity-input-4')).to_have_value('20')
        self.money_is('cart-total-amount', 60000000)

    def test_TC48_checkout_stock_decreased(self):
        self.login()
        admin = self.api_client(admin=True)
        self.api_call(admin, 'PUT', '/admin/products/4', {'stock': 20})
        self.api_call(self.context.request, 'POST', '/cart/items', {'product_id': 4, 'quantity': 20}, 201)
        before = self.api_call(self.context.request, 'GET', '/orders')['total']
        self.api_call(admin, 'PUT', '/admin/products/4', {'stock': 19})
        self.go('/checkout.html')
        with self.page.expect_response(lambda r: r.url.endswith('/api/orders') and r.request.method == 'POST') as response:
            self.click('checkout-submit-button')
        self.check('HTTP đặt hàng thiếu kho', response.value.status, 409)
        self.text_is('toast-message', 'Sản phẩm Intel Core i5-12400F chỉ còn 19 trong kho')
        self.check('Không tạo đơn mới', self.api_call(self.context.request, 'GET', '/orders')['total'], before)
        cart = self.api_call(self.context.request, 'GET', '/cart')
        self.check('Giữ nguyên giỏ', [cart['items'][0]['quantity'], cart['total']], [20, 60000000])
        self.check('Không trừ kho', self.api_call(self.context.request, 'GET', '/products/4')['stock'], 19)

    def test_TC49_out_of_stock(self):
        self.login()
        self.go('/product.html?id=1')
        expect(self.el('product-quantity-input')).to_be_disabled()
        expect(self.el('product-add-to-cart-button-1')).to_be_disabled()
        self.text_is('product-stock-quantity', 'Hết hàng')
        result = self.api_call(self.context.request, 'POST', '/cart/items', {'product_id': 1, 'quantity': 1}, 409)
        self.check('Thông báo hết kho', result['message'], 'Sản phẩm Intel Core i3-12100F chỉ còn 0 trong kho')
        self.check('Giỏ không có sản phẩm', self.api_call(self.context.request, 'GET', '/cart')['items'], [])
        self.check('Tổng tiền giỏ rỗng', self.api_call(self.context.request, 'GET', '/cart')['total'], 0)

    def test_TC50_category_illustration(self):
        self.go('/index.html')
        for category in (1, 2, 3, 4):
            self.click(f'home-category-link-{category}')
            expect(self.el('filter-category-select')).to_have_value(str(category))
            self.page.wait_for_load_state('networkidle')
            expected = self.page.evaluate("async id => { const box=document.createElement('div');box.innerHTML=(await import('/js/ui.js')).art(id);return box.innerHTML; }", category)
            self.check(f'Hình nút danh mục {category}', self.page.locator('.hero-visual').inner_html() == expected, True)
            other = category % 4 + 1
            self.el('filter-category-select').select_option(str(other))
            expected = self.page.evaluate("async id => { const box=document.createElement('div');box.innerHTML=(await import('/js/ui.js')).art(id);return box.innerHTML; }", other)
            self.check(f'Hình danh mục chọn {other}', self.page.locator('.hero-visual').inner_html() == expected, True)

    def test_TC51_pagination_scroll_top(self):
        self.go('/index.html')
        for button, label, ids in [('pagination-next-button', 'Trang 2 / 9', list(range(88, 76, -1))), ('pagination-previous-button', 'Trang 1 / 9', list(range(100, 88, -1)))]:
            self.el(button).scroll_into_view_if_needed()
            self.assertGreater(self.page.evaluate('window.scrollY'), 0)
            self.click(button)
            self.text_is('pagination-current-page', label)
            self.page.wait_for_function('window.scrollY === 0')
            actual = self.page.locator('[data-testid^="product-card-name-"]').evaluate_all("items => items.map(item => Number(item.dataset.testid.split('-').pop()))")
            self.check('Sản phẩm đúng trang', actual, ids)
            self.check('Vị trí cuộn sau chuyển trang', self.page.evaluate('window.scrollY'), 0)

    def test_TC52_admin_combined_filters(self):
        self.login(admin=True)
        self.go('/admin/products.html')
        self.admin_filter()
        self.text_is('admin-products-count', '2 sản phẩm đang bán')
        expect(self.page.locator('[data-testid^="admin-product-name-"]')).to_have_text(['Intel Core i5-12500', 'Intel Core i5-12400F'])
        self.money_is('admin-product-price-4', 3000000)
        self.money_is('admin-product-price-5', 3400000)
        self.check('Danh mục đúng', self.page.locator('#product-results tbody tr td:nth-child(2)').all_text_contents(), ['CPU', 'CPU'])

    def test_TC53_admin_invalid_filter_keeps_applied(self):
        self.login(admin=True)
        self.go('/admin/products.html')
        self.admin_filter(minimum=0, maximum=500000000, search='')
        self.text_is('admin-products-count', '25 sản phẩm đang bán')
        self.fill_price('admin-product-filter-min-price-input', 4000000)
        self.fill_price('admin-product-filter-max-price-input', 3000000)
        with self.page.expect_response(lambda r: '/api/products?' in r.url) as response:
            self.click('admin-product-search-button')
        self.check('HTTP bộ lọc sai', response.value.status, 400)
        self.text_is('admin-product-filter-min-price-error', 'Giá tối thiểu không được lớn hơn giá tối đa')
        self.text_is('admin-products-count', '25 sản phẩm đang bán')
        with self.page.expect_response(lambda r: '/api/products?' in r.url) as response:
            self.click('pagination-next-button')
        self.check('HTTP chuyển trang với bộ lọc cũ', response.value.status, 200)
        self.assertIn('min_price=0', response.value.url)
        self.assertIn('max_price=500000000', response.value.url)
        self.text_is('pagination-current-page', 'Trang 2 / 3')
        self.check('Danh mục giữ nguyên', self.page.locator('#product-results tbody tr td:nth-child(2)').all_text_contents(), ['CPU'] * 12)

    def test_TC54_admin_reset_filters(self):
        self.login(admin=True)
        self.go('/admin/products.html')
        self.admin_filter(minimum=0, maximum=500000000, search='')
        self.click('pagination-next-button')
        self.text_is('pagination-current-page', 'Trang 2 / 3')
        self.fill('admin-product-search-input', 'draft')
        self.el('admin-product-filter-category-id-select').select_option('3')
        self.click('admin-product-filter-reset-button')
        self.text_is('admin-products-count', '100 sản phẩm đang bán')
        self.text_is('pagination-current-page', 'Trang 1 / 9')
        for tid in ('admin-product-search-input', 'admin-product-filter-category-id-select', 'admin-product-filter-min-price-input', 'admin-product-filter-max-price-input'):
            expect(self.el(tid)).to_have_value('')
        self.check('Các ô lọc đã xóa', [self.el(tid).input_value() for tid in ('admin-product-search-input', 'admin-product-filter-category-id-select', 'admin-product-filter-min-price-input', 'admin-product-filter-max-price-input')], ['', '', '', ''])
