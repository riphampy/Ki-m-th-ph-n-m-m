"""Generate reviewable JMX files; assertions and workload fixed before execution."""
import json
from pathlib import Path
import xml.etree.ElementTree as E

OUT = Path(__file__).resolve().parent / 'jmeter'


def prop(parent, name, value, kind='stringProp'):
    E.SubElement(parent, kind, name=name).text = str(value)


def node(parent, tag, name, gui, **attrs):
    element = E.SubElement(parent, tag, guiclass=gui, testclass=tag, testname=name, enabled='true', **attrs)
    tree = E.SubElement(parent, 'hashTree')
    return element, tree


def plan(name, threads='1', loops='1', ramp='1'):
    root = E.Element('jmeterTestPlan', version='1.2', properties='5.0', jmeter='5.6.3')
    tree = E.SubElement(root, 'hashTree')
    p, tree = node(tree, 'TestPlan', name, 'TestPlanGui')
    prop(p, 'TestPlan.serialize_threadgroups', 'true', 'boolProp')
    args = E.SubElement(p, 'elementProp', name='TestPlan.user_defined_variables', elementType='Arguments', guiclass='ArgumentsPanel', testclass='Arguments', enabled='true')
    E.SubElement(args, 'collectionProp', name='Arguments.arguments')
    group, tree = node(tree, 'ThreadGroup', name, 'ThreadGroupGui')
    prop(group, 'ThreadGroup.on_sample_error', 'continue')
    controller = E.SubElement(group, 'elementProp', name='ThreadGroup.main_controller', elementType='LoopController', guiclass='LoopControlPanel', testclass='LoopController', enabled='true')
    prop(controller, 'LoopController.continue_forever', 'false', 'boolProp')
    prop(controller, 'LoopController.loops', loops)
    prop(group, 'ThreadGroup.num_threads', threads)
    prop(group, 'ThreadGroup.ramp_time', ramp)
    prop(group, 'ThreadGroup.scheduler', 'false', 'boolProp')
    cookie, _ = node(tree, 'CookieManager', 'Session cookie per virtual user', 'CookiePanel')
    E.SubElement(cookie, 'collectionProp', name='CookieManager.cookies')
    prop(cookie, 'CookieManager.clearEachIteration', 'true', 'boolProp')
    headers, _ = node(tree, 'HeaderManager', 'JSON headers', 'HeaderPanel')
    collection = E.SubElement(headers, 'collectionProp', name='HeaderManager.headers')
    entry = E.SubElement(collection, 'elementProp', name='', elementType='Header')
    prop(entry, 'Header.name', 'Content-Type')
    prop(entry, 'Header.value', 'application/json')
    return root, tree


def request(tree, label, method, path, status, checks, body=None):
    sampler, children = node(tree, 'HTTPSamplerProxy', label, 'HttpTestSampleGui')
    args = E.SubElement(sampler, 'elementProp', name='HTTPsampler.Arguments', elementType='Arguments', guiclass='HTTPArgumentsPanel', testclass='Arguments', enabled='true')
    collection = E.SubElement(args, 'collectionProp', name='Arguments.arguments')
    if body is not None:
        arg = E.SubElement(collection, 'elementProp', name='', elementType='HTTPArgument')
        prop(arg, 'HTTPArgument.always_encode', 'false', 'boolProp')
        prop(arg, 'Argument.value', json.dumps(body, ensure_ascii=False))
        prop(arg, 'Argument.metadata', '=')
    for key, value in {'domain': '${__P(host,127.0.0.1)}', 'port': '${__P(port,5001)}', 'protocol': 'http', 'path': path, 'method': method, 'connect_timeout': '10000', 'response_timeout': '15000'}.items():
        prop(sampler, 'HTTPSampler.' + key, value)
    for key, value in {'follow_redirects': 'false', 'auto_redirects': 'false', 'use_keepalive': 'true', 'postBodyRaw': 'true'}.items():
        prop(sampler, 'HTTPSampler.' + key, value, 'boolProp')
    assertion, _ = node(children, 'JSR223Assertion', label + ' assertions', 'TestBeanGUI')
    prop(assertion, 'scriptLanguage', 'groovy')
    prop(assertion, 'cacheKey', 'true')
    prop(assertion, 'script', f'''import groovy.json.JsonSlurper
try {{
    assert prev.getResponseCode() == '{status}' : 'Unexpected HTTP ' + prev.getResponseCode()
    def data = new JsonSlurper().parseText(prev.getResponseDataAsString())
    if (!prev.getSampleLabel().startsWith('TC36')) log.info(prev.getSampleLabel() + ' actual JSON: ' + prev.getResponseDataAsString())
    assert data.success == {str(status < 400).lower()}
    {checks}
    // Expected negative responses are successful test samples after all assertions pass.
    prev.setSuccessful(true)
}} catch (Throwable failure) {{
    AssertionResult.setFailure(true)
    AssertionResult.setFailureMessage(failure.toString())
    prev.setSuccessful(false)
}}
''')


def save(root, filename):
    OUT.mkdir(exist_ok=True)
    E.indent(root)
    E.ElementTree(root).write(OUT / filename, encoding='UTF-8', xml_declaration=True)


def main():
    root, tree = plan('API functional checks - one user')
    request(tree, 'SETUP reset isolated QA DB', 'POST', '/api/test/reset', 200, 'assert data.data.products == 100')
    request(tree, 'TC26 guest admin forbidden', 'GET', '/api/admin/users', 401, "assert data.message == 'Bạn chưa đăng nhập'")
    request(tree, 'TC27 pagination huge integer', 'GET', '/api/products?page=' + '9'*5000, 400, "assert data.errors.page == 'Trang phải là số nguyên từ 1 đến 1000000'")
    request(tree, 'SETUP customer login', 'POST', '/api/auth/login', 200, "assert data.data.role == 'CUSTOMER'", {'email': 'customer1@test.com', 'password': 'Customer@123'})
    request(tree, 'TC28 customer admin forbidden', 'GET', '/api/admin/users', 403, "assert data.message == 'Bạn không có quyền thực hiện chức năng này'")
    request(tree, 'TC29 cart quantity type', 'POST', '/api/cart/items', 400, "assert data.errors.quantity == 'Số lượng phải là số nguyên từ 1 trở lên'", {'product_id': 4, 'quantity': True})
    request(tree, 'TC30 cart add totals', 'POST', '/api/cart/items', 201, 'assert data.data.items.size() == 1; assert data.data.items[0].quantity == 2; assert data.data.items[0].subtotal == 6000000; assert data.data.total == 6000000', {'product_id': 4, 'quantity': 2})
    request(tree, 'TC31 checkout COD', 'POST', '/api/orders', 201, "assert data.data.status == 'PENDING'; assert data.data.total == 6000000; assert data.data.id == 11", {'recipient_name': 'Khách JMeter', 'phone': '0912345678', 'address': '123 Nguyễn Trãi, Hà Nội'})
    request(tree, 'TC31 checkout clears cart', 'GET', '/api/cart', 200, 'assert data.data.items.size() == 0; assert data.data.total == 0')
    request(tree, 'SETUP admin login', 'POST', '/api/auth/login', 200, "assert data.data.role == 'ADMIN'", {'email': 'admin@test.com', 'password': 'Admin@123'})
    request(tree, 'TC32 reject skipped status', 'PUT', '/api/admin/orders/11/status', 409, "assert data.errors.status == 'Không thể chuyển từ Chờ xác nhận sang Đang giao'", {'status': 'SHIPPING'})
    request(tree, 'TC32 status unchanged', 'GET', '/api/orders/11', 200, "assert data.data.status == 'PENDING'")
    request(tree, 'TC33 confirm order', 'PUT', '/api/admin/orders/11/status', 200, "assert data.data.status == 'CONFIRMED'", {'status': 'CONFIRMED'})
    request(tree, 'TC33 stock decremented', 'GET', '/api/products/4', 200, 'assert data.data.stock == 101')
    request(tree, 'TC34 cancel confirmed', 'PUT', '/api/orders/11/cancel', 200, "assert data.data.status == 'CANCELLED'")
    request(tree, 'TC34 stock restored', 'GET', '/api/products/4', 200, 'assert data.data.stock == 103')
    request(tree, 'TC34 repeated cancel rejected', 'PUT', '/api/orders/11/cancel', 409, "assert data.errors.status == 'Không được hủy đơn ở trạng thái Đã hủy'")
    request(tree, 'TC34 stock restored once', 'GET', '/api/products/4', 200, 'assert data.data.stock == 103')
    request(tree, 'TC35 revenue seed oracle', 'GET', '/api/admin/reports/revenue?from=2026-01-01&to=2026-03-31', 200, "assert data.data == [[order_count:1, period:'2026-01-06', revenue:4200000], [order_count:1, period:'2026-01-11', revenue:18600000]]")
    save(root, 'functional.jmx')
    root, tree = plan('TC36 catalog read load', '${__P(users,10)}', '${__P(loops,10)}', '${__P(ramp,5)}')
    request(tree, 'TC36 catalog read', 'GET', '/api/products?page_size=12', 200, 'assert data.data.total == 100; assert data.data.items.size() == 12; assert data.data.items.every { it.is_active && it.price >= 1000 }')
    save(root, 'catalog-load.jmx')


if __name__ == '__main__':
    main()
