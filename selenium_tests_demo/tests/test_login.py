import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pytest_html import extras 

class TestLogin:
    def test_page_load(self, driver):
        """Простой тест: проверка загрузки страницы My Account (для диагностики)"""
        try:
            driver.get("https://practice.automationtesting.in/my-account/")
            WebDriverWait(driver, 30).until(EC.title_contains("My Account"))
            assert "My Account" in driver.title
            print("Page loaded successfully, title:", driver.title)
            with open('screenshot_page_load.png', 'wb') as f:
                f.write(driver.get_screenshot_as_png())
            pytest_html = getattr(pytest, "html", None)
            if pytest_html:
                pytest_temp_values = getattr(pytest, "temp", {})
                extra = []
                extra.append(extras.html('<p>Сценарий: Проверка загрузки страницы My Account. Результат: PASSED</p>'))
                pytest_temp_values["extras"] = extra
        except Exception as e:
            screenshot = driver.get_screenshot_as_png()
            with open('screenshot_page_load_failure.png', 'wb') as f:
                f.write(screenshot)
            print(f"Page load failed: {str(e)}")
            raise e

    @pytest.mark.parametrize("username, password, expected_result", [
        ("testautomation@email.com", "TestPass123!", "success"),
        ("wrong@email.com", "wrongpass", "failure"),
        ("testautomation@email.com", "wrongpass", "failure"),
    ])
    def test_login(self, driver, username, password, expected_result):
        """Тестирование функциональности входа в систему:
        - Успешный вход с корректными учетными данными.
        - Вход с некорректными данными (логин/пароль).
        Ожидания: Проверка успеха по ссылке 'Logout', ошибки по сообщению в ul.woocommerce-error."""
        try:
            driver.get("https://practice.automationtesting.in/my-account/")
            print("Page got, waiting for form...")
            WebDriverWait(driver, 30).until(EC.visibility_of_element_located((By.ID, "username")))
            print("Username field found, proceeding with login...")

            driver.find_element(By.ID, "username").clear()
            driver.find_element(By.ID, "username").send_keys(username)
            driver.find_element(By.ID, "password").clear()
            driver.find_element(By.ID, "password").send_keys(password)
            driver.find_element(By.XPATH, "//input[@name='login']").click()

            if expected_result == "success":
                WebDriverWait(driver, 30).until(EC.presence_of_element_located((By.LINK_TEXT, "Logout")))
                assert "Logout" in driver.page_source
                print(f"Success: Logged in as {username}")
                pytest_html = getattr(pytest, "html", None)
                if pytest_html:
                    pytest_temp_values = getattr(pytest, "temp", {})
                    extra = getattr(pytest_temp_values, "extras", [])
                    extra.append(extras.html('<p>Сценарий: Успешный вход в систему с правильными данными. Результат: PASSED</p>'))
            else:
                WebDriverWait(driver, 30).until(EC.presence_of_element_located((By.XPATH, "//ul[@class='woocommerce-error']//li")))
                error_text = driver.find_element(By.XPATH, "//ul[@class='woocommerce-error']//li").text
                assert "could not be found" in error_text.lower() or "invalid" in error_text.lower() or "error" in error_text.lower()
                print(f"Expected failure: Error message - {error_text}")
                pytest_html = getattr(pytest, "html", None)
                if pytest_html:
                    pytest_temp_values = getattr(pytest, "temp", {})
                    extra = getattr(pytest_temp_values, "extras", [])
                    extra.append(extras.html(f'<p>Сценарий: Вход с некорректными данными ({username}/{password}). Результат: PASSED (Ошибка найдена: {error_text})</p>'))
        except Exception as e:
            screenshot = driver.get_screenshot_as_png()
            with open(f'screenshot_login_{username.replace("@", "_")}_failure.png', 'wb') as f:
                f.write(screenshot)
            print(f"Login test for {username}:{password} failed: {str(e)}")
            raise e