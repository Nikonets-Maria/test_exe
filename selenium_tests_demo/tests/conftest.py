import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from pytest_html import extras
import base64

@pytest.fixture(scope="function")  
def driver():
    chrome_options = Options()
    chrome_options.add_argument("--headless")  
    chrome_options.add_argument("--proxy-bypass-list=<-loopback>") 
    chrome_options.add_argument("--proxy-server='direct://'") 
    chrome_options.add_argument("--no-proxy-server")  
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--ignore-ssl-errors=yes")
    chrome_options.add_argument("--ignore-certificate-errors")
    chrome_options.add_argument("--disable-web-security")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--proxy-server='direct://'")
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    driver.implicitly_wait(10)
    yield driver
    driver.quit()

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    driver = item.funcargs.get('driver')
    if driver and rep.when == "call" and rep.failed:
        screenshot = driver.get_screenshot_as_png()
        screenshot_base64 = base64.b64encode(screenshot).decode('utf-8')
        extra = getattr(rep, "extra", [])
        extra.append(extras.image(screenshot, "Screenshot on failure", mime_type="image/png"))
        rep.extra = extra
        rep.extra.append(extras.html(f'<p>Результат: FAILED. Описание дефекта: {str(call.excinfo.value)[:200]}...</p>'))  