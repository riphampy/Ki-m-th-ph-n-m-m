"""UI tests: real clicks, explicit waits, assertions, isolated server supplied by runner."""
import os
import re
import unittest
from pathlib import Path
from urllib.request import Request, urlopen
from selenium import webdriver
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC


class ShopUI(unittest.TestCase):
    base_url = ''
    driver = None
    observations = []
    evidence_dir = Path('qa/results')

    def setUp(self):
        self.observations = []
        self.driver = None
        with urlopen(Request(self.base_url + '/api/test/reset', method='POST'), timeout=10) as r:
            self.assertEqual(r.status, 200)
        options = webdriver.ChromeOptions()
        if os.environ.get('HEADLESS', '1') != '0':
            options.add_argument('--headless=new')
        options.add_argument('--window-size=1440,1000')
        options.add_experimental_option('prefs', {
            'credentials_enable_service': False,
            'profile.password_manager_enabled': False,
            'profile.password_manager_leak_detection': False,
        })
        if os.environ.get('CHROME_BINARY'):
            options.binary_location = os.environ['CHROME_BINARY']
        self.driver = webdriver.Chrome(options=options)
        type(self).browser_version = self.driver.capabilities['browserVersion']
        type(self).driver_version = self.driver.capabilities['chrome']['chromedriverVersion']
        self.addCleanup(self.driver.quit)
        self.wait = WebDriverWait(self.driver, 12, ignored_exceptions=(StaleElementReferenceException,))

    def tearDown(self):
        if self.driver:
            case = self._testMethodName.split('_')[1]
            self.driver.save_screenshot(str(self.evidence_dir / f'{case}.png'))
            (self.evidence_dir / f'{case}.html').write_text(self.driver.page_source, encoding='utf-8')

    def el(self, tid):
        return self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, f'[data-testid="{tid}"]')))

    def go(self, path):
        self.driver.get(self.base_url + path)

    def click(self, tid):
        self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, f'[data-testid="{tid}"]'))).click()

    def fill(self, tid, value):
        element = self.el(tid)
        element.click()
        element.clear()
        element.send_keys(str(value))
        self.assertEqual(element.get_attribute('value'), str(value), f'Input not set: {tid}')

    def text_is(self, tid, expected):
        def read():
            element = self.el(tid)
            return element.find_element(By.ID, 'toast-text').text if tid == 'toast-message' else element.text
        self.wait.until(lambda _: read() == expected)
        actual = read()
        self.assertEqual(actual, expected)
        self.observations.append(f'{tid}: {actual}')

    def money_is(self, tid, expected):
        def amount():
            return int(re.sub(r'\D', '', self.el(tid).text) or '0')
        self.wait.until(lambda _: amount() == expected)
        self.assertEqual(amount(), expected)
        self.observations.append(f'{tid}: {expected} VND')

    def login(self, admin=False, email=None, password=None):
        self.go('/login.html')
        self.fill('login-email-input', email or ('admin@test.com' if admin else 'customer1@test.com'))
        self.fill('login-password-input', password or ('Admin@123' if admin else 'Customer@123'))
        self.click('login-submit-button')
        self.wait.until(EC.url_contains('/admin/index.html' if admin else '/index.html'))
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
        for key, value in dict(name='CPU Selenium QA', brand='QA', price=1000, stock=10).items():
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
        self.assertTrue(self.driver.current_url.endswith('/login.html'))

    def test_TC04_register_valid(self):
        self.register_form()
        self.wait.until(EC.url_contains('/login.html'))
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
        self.assertEqual(self.driver.find_elements(By.CSS_SELECTOR, '[data-testid="admin-product-add-button"]'), [])

    def test_TC08_search(self):
        self.go('/index.html')
        self.fill('search-input', 'i5-12400f')
        self.click('search-button')
        self.text_is('product-card-name-4', 'Intel Core i5-12400F')
        self.wait.until(lambda _: len(self.driver.find_elements(By.CSS_SELECTOR, '[data-testid^="product-card-name-"]')) == 1)
        self.assertEqual(len(self.driver.find_elements(By.CSS_SELECTOR, '[data-testid^="product-card-name-"]')), 1)

    def test_TC09_search_empty(self):
        self.go('/index.html')
        self.fill('search-input', 'NO_SUCH_PART_QA')
        self.click('search-button')
        self.text_is('index-empty-message', 'Không tìm thấy sản phẩm phù hợp')
        self.assertEqual(self.driver.find_elements(By.CSS_SELECTOR, '[data-testid^="product-card-name-"]'), [])

    def test_TC10_price_filter(self):
        self.go('/index.html')
        Select(self.el('filter-category-select')).select_by_value('1')
        Select(self.el('filter-brand-select')).select_by_value('Intel')
        self.fill('filter-min-price-input', 3000000)
        self.fill('filter-max-price-input', 3400000)
        Select(self.el('sort-select')).select_by_value('price_asc')
        self.click('filter-apply-button')
        self.wait.until(lambda _: len(self.driver.find_elements(By.CSS_SELECTOR, '[data-testid^="product-card-name-"]')) == 2)
        names = [x.text for x in self.driver.find_elements(By.CSS_SELECTOR, '[data-testid^="product-card-name-"]')]
        self.assertEqual(names, ['Intel Core i5-12400F', 'Intel Core i5-12500'])
        self.money_is('product-card-price-4', 3000000)
        self.money_is('product-card-price-5', 3400000)

    def test_TC11_filter_invalid(self):
        self.go('/index.html')
        self.fill('filter-min-price-input', 2000)
        self.fill('filter-max-price-input', 1000)
        self.click('filter-apply-button')
        self.text_is('filter-min-price-error', 'Giá tối thiểu không được lớn hơn giá tối đa')

    def test_TC12_cart_update(self):
        self.login()
        self.add()
        self.go('/cart.html')
        self.fill('cart-item-quantity-input-4', 2)
        self.click('cart-item-update-button-4')
        self.money_is('cart-item-subtotal-4', 6000000)
        self.money_is('cart-total-amount', 6000000)
        self.driver.refresh()
        self.assertEqual(self.el('cart-item-quantity-input-4').get_attribute('value'), '2')
        self.money_is('cart-total-amount', 6000000)

    def test_TC13_cart_quantity_zero(self):
        self.login()
        self.add()
        self.go('/cart.html')
        self.fill('cart-item-quantity-input-4', 0)
        self.click('cart-item-update-button-4')
        self.text_is('cart-item-4-quantity-error', 'quantity phải là số nguyên từ 1 đến 10')
        self.driver.refresh()
        self.assertEqual(self.el('cart-item-quantity-input-4').get_attribute('value'), '1')
        self.money_is('cart-total-amount', 3000000)

    def test_TC14_cart_quantity_ten(self):
        self.login()
        self.add(10)
        self.go('/cart.html')
        self.assertEqual(self.el('cart-item-quantity-input-4').get_attribute('value'), '10')
        self.money_is('cart-total-amount', 30000000)

    def test_TC15_cart_quantity_eleven(self):
        self.login()
        self.go('/product.html?id=4')
        self.fill('product-quantity-input', 11)
        self.click('product-add-to-cart-button-4')
        self.text_is('product-quantity-error', 'quantity phải là số nguyên từ 1 đến 10')
        self.go('/cart.html')
        self.money_is('cart-total-amount', 0)

    def test_TC16_cart_delete(self):
        self.login()
        self.add()
        self.go('/cart.html')
        self.click('cart-item-remove-button-4')
        self.click('confirm-dialog-yes-button')
        self.money_is('cart-total-amount', 0)
        self.assertEqual(self.driver.find_elements(By.CSS_SELECTOR, '[data-testid="cart-item-row-4"]'), [])

    def test_TC17_checkout_cancel(self):
        self.login()
        self.add(2)
        self.go('/checkout.html')
        self.money_is('checkout-total-amount', 6000000)
        self.click('checkout-submit-button')
        self.wait.until(EC.url_contains('/order-detail.html?id=11'))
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
        self.driver.refresh()
        self.assertEqual(self.el('profile-name-input').get_attribute('value'), 'Khách QA cập nhật')

    def test_TC19_product_create(self):
        self.product_form()
        self.click('admin-product-submit-button')
        self.text_is('admin-product-name-101', 'CPU Selenium QA')
        self.money_is('admin-product-price-101', 1000)
        self.text_is('admin-product-stock-101', '10')
        self.go('/product.html?id=101')
        self.text_is('product-name-text', 'CPU Selenium QA')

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
        self.text_is('admin-product-price-error', 'price phải là số nguyên từ 1000 đến 500000000')

    def test_TC23_receipt(self):
        self.login(admin=True)
        self.go('/admin/inventory.html')
        Select(self.el('admin-inventory-product-id-select')).select_by_value('4')
        self.fill('admin-inventory-quantity-input', 3)
        self.fill('admin-inventory-unit-cost-input', 1000)
        self.click('admin-inventory-submit-button')
        self.text_is('admin-inventory-quantity-1', '3')
        self.money_is('admin-inventory-cost-1', 1000)
        self.go('/product.html?id=4')
        self.text_is('product-stock-quantity', 'Còn 106 sản phẩm')

    def test_TC24_revenue(self):
        self.login(admin=True)
        # Native date input typing depends on browser locale; set only form inputs.
        for key, value in [('from', '2026-01-01'), ('to', '2026-03-31')]:
            self.driver.execute_script('arguments[0].value = arguments[1]', self.el(f'admin-report-{key}-input'), value)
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
        self.wait.until(EC.url_contains('/index.html'))
        self.el('nav-login-link')
        self.login()
        self.text_is('nav-user-name', 'Khách hàng 1')
