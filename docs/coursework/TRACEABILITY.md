# Liên kết yêu cầu và kiểm thử

Quy tắc trong [BUSINESS_RULES.md](../BUSINESS_RULES.md); kết quả/ảnh/trace/đối chiếu từng TC ở [RESULTS.md](RESULTS.md).

| TC | SC | BR/UI/NFR | Công cụ | Mã tự động hóa |
|---|---|---|---|---|
| TC01 | SC01 | BR08 BR10 | Playwright | [test_TC01_*](../../qa/playwright_suite.py) |
| TC02 | SC01 | BR10 | Playwright | [test_TC02_*](../../qa/playwright_suite.py) |
| TC03 | SC01 | BR08 | Playwright | [test_TC03_*](../../qa/playwright_suite.py) |
| TC04 | SC01 | BR03 BR04 BR05 BR06 BR07 | Playwright | [test_TC04_*](../../qa/playwright_suite.py) |
| TC05 | SC01 | BR04 | Playwright | [test_TC05_*](../../qa/playwright_suite.py) |
| TC06 | SC01 | BR06 | Playwright | [test_TC06_*](../../qa/playwright_suite.py) |
| TC07 | SC02 | BR02 BR10 | Playwright | [test_TC07_*](../../qa/playwright_suite.py) |
| TC08 | SC03 | BR18 | Playwright | [test_TC08_*](../../qa/playwright_suite.py) |
| TC09 | SC03 | BR18 | Playwright | [test_TC09_*](../../qa/playwright_suite.py) |
| TC10 | SC03 | BR18 BR19 UI01 UI02 | Playwright | [test_TC10_*](../../qa/playwright_suite.py) |
| TC11 | SC03 | BR18 UI02 | Playwright | [test_TC11_*](../../qa/playwright_suite.py) |
| TC12 | SC04 | BR21 BR22 | Playwright | [test_TC12_*](../../qa/playwright_suite.py) |
| TC13 | SC04 | BR22 | Playwright | [test_TC13_*](../../qa/playwright_suite.py) |
| TC14 | SC04 | BR22 | Playwright | [test_TC14_*](../../qa/playwright_suite.py) |
| TC15 | SC04 | BR22 | Playwright | [test_TC15_*](../../qa/playwright_suite.py) |
| TC16 | SC04 | BR23 | Playwright | [test_TC16_*](../../qa/playwright_suite.py) |
| TC17 | SC05 | BR24 BR25 BR28 | Playwright | [test_TC17_*](../../qa/playwright_suite.py) |
| TC18 | SC06 | BR11 | Playwright | [test_TC18_*](../../qa/playwright_suite.py) |
| TC19 | SC07 | BR13 BR14 BR15 | Playwright | [test_TC19_*](../../qa/playwright_suite.py) |
| TC20 | SC07 | BR14 | Playwright | [test_TC20_*](../../qa/playwright_suite.py) |
| TC21 | SC07 | BR17 | Playwright | [test_TC21_*](../../qa/playwright_suite.py) |
| TC22 | SC07 | BR14 | Playwright | [test_TC22_*](../../qa/playwright_suite.py) |
| TC23 | SC08 | BR32 | Playwright | [test_TC23_*](../../qa/playwright_suite.py) |
| TC24 | SC09 | BR38 BR39 | Playwright | [test_TC24_*](../../qa/playwright_suite.py) |
| TC25 | SC10 | BR09 | Playwright | [test_TC25_*](../../qa/playwright_suite.py) |
| TC26 | SC02 | BR02 BR10 | JMeter | [TC26](../../qa/jmeter/functional.jmx) |
| TC27 | SC11 | BR02 BR20 | JMeter | [TC27](../../qa/jmeter/functional.jmx) |
| TC28 | SC02 | BR02 BR10 | JMeter | [TC28](../../qa/jmeter/functional.jmx) |
| TC29 | SC11 | BR22 | JMeter | [TC29](../../qa/jmeter/functional.jmx) |
| TC30 | SC04 | BR21 BR22 | JMeter | [TC30](../../qa/jmeter/functional.jmx) |
| TC31 | SC05 | BR24 BR25 | JMeter | [TC31](../../qa/jmeter/functional.jmx) |
| TC32 | SC05 | BR26 | JMeter | [TC32](../../qa/jmeter/functional.jmx) |
| TC33 | SC05 | BR27 | JMeter | [TC33](../../qa/jmeter/functional.jmx) |
| TC34 | SC05 | BR29 BR30 | JMeter | [TC34](../../qa/jmeter/functional.jmx) |
| TC35 | SC09 | BR38 BR39 | JMeter | [TC35](../../qa/jmeter/functional.jmx) |
| TC36 | SC12 | BR17 BR20 NFR01 | JMeter | [TC36](../../qa/jmeter/catalog-load.jmx) |
| TC37 | SC13 | BR35 BR37 | Playwright | [test_TC37_*](../../qa/playwright_suite.py) |
| TC38 | SC13 | BR35 | Playwright | [test_TC38_*](../../qa/playwright_suite.py) |
| TC39 | SC13 | BR35 BR26 | Playwright | [test_TC39_*](../../qa/playwright_suite.py) |
| TC40 | SC13 | BR35 BR28 | Playwright | [test_TC40_*](../../qa/playwright_suite.py) |
| TC41 | SC13 | BR35 | Playwright | [test_TC41_*](../../qa/playwright_suite.py) |
| TC42 | SC13 | BR35 | Playwright | [test_TC42_*](../../qa/playwright_suite.py) |
| TC43 | SC13 | BR35 BR36 | Playwright | [test_TC43_*](../../qa/playwright_suite.py) |
| TC44 | SC13 | BR35 BR36 BR37 | Playwright | [test_TC44_*](../../qa/playwright_suite.py) |
| TC45 | SC13 | BR35 BR36 | Playwright | [test_TC45_*](../../qa/playwright_suite.py) |
| TC46 | SC13 | BR35 BR37 | Playwright | [test_TC46_*](../../qa/playwright_suite.py) |
| TC47 | SC04 | BR21 BR22 | Playwright | [test_TC47_*](../../qa/playwright_suite.py) |
| TC48 | SC04 | BR22 BR24 BR25 | Playwright | [test_TC48_*](../../qa/playwright_suite.py) |
| TC49 | SC04 | BR22 | Playwright | [test_TC49_*](../../qa/playwright_suite.py) |
| TC50 | SC03 | UI04 | Playwright | [test_TC50_*](../../qa/playwright_suite.py) |
| TC51 | SC03 | BR20 UI03 | Playwright | [test_TC51_*](../../qa/playwright_suite.py) |
| TC52 | SC07 | BR18 UI01 UI05 | Playwright | [test_TC52_*](../../qa/playwright_suite.py) |
| TC53 | SC07 | BR18 UI05 | Playwright | [test_TC53_*](../../qa/playwright_suite.py) |
| TC54 | SC07 | UI05 | Playwright | [test_TC54_*](../../qa/playwright_suite.py) |
