"""Playwright UI tests with isolated contexts, retrying assertions and trace evidence."""
import os
import re
import unittest
from pathlib import Path
from urllib.request import Request, urlopen
from playwright.sync_api import sync_playwright, expect


class ShopUI(unittest.TestCase):
    base_url = ''
    page = None
    observations = []
    evidence_dir = Path('qa/results')

    def setUp(self):
        self.observations = []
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

    def text_is(self, tid, expected):
        locator = self.page.get_by_test_id(tid)
        if tid == 'toast-message':
            locator = locator.locator('#toast-text')
        expect(locator).to_have_text(expected)
        self.observations.append(f'{tid}: {locator.inner_text()}')

    def money_is(self, tid, expected):
        locator = self.page.get_by_test_id(tid)
        amount = format(expected, ',').replace(',', '.')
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
        expect(self.el('cart-item-quantity-input-4')).to_have_value('2')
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
