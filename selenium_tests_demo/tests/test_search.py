import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pytest_html import extras

class TestSearch:
    @pytest.mark.parametrize("query, expected_result", [
        ("Selenium Ruby", "product"),
        ("nonexistentitemxyz", "no_results"),
    ])
    def test_search(self, driver, query, expected_result):
        """Тестирование функциональности поиска:
        - Поиск по ключевым словам возвращает правильные результаты.
        - Отсутствие результатов показывает сообщение."""
        try:
            driver.get("https://practice.automationtesting.in/shop/")
            WebDriverWait(driver, 30).until(EC.visibility_of_element_located((By.NAME, "s")))
            print(f"Search box found for query: {query}")

            search_box = driver.find_element(By.NAME, "s")
            search_box.clear()
            search_box.send_keys(query)
            driver.find_element(By.CSS_SELECTOR, "input[type='submit']").click()


            WebDriverWait(driver, 30).until(lambda d: d.execute_script("return document.readyState") == "complete")
            if expected_result == "product":
                WebDriverWait(driver, 30).until(EC.presence_of_element_located((By.XPATH, f"//h3[contains(text(), '{query}')]")))
                assert query in driver.page_source
                print(f"Success: Found {query}")
                pytest_html = getattr(pytest, "html", None)
                if pytest_html:
                    pytest_temp_values = getattr(pytest, "temp", {})
                    extra = getattr(pytest_temp_values, "extras", [])
                    extra.append(extras.html('<p>Сценарий: Поиск существующих товаров. Результат: PASSED</p>'))
            else:

                WebDriverWait(driver, 30).until(EC.presence_of_element_located((By.CSS_SELECTOR, ".woocommerce-info")))  
                products = driver.find_elements(By.CLASS_NAME, "woocommerce-loop-product")
                assert len(products) == 0
                page_text = driver.page_source.lower()
                assert "no products were found" in page_text or "matching your selection" in page_text
                print(f"Success: No results for {query} (products count: {len(products)})")
                pytest_html = getattr(pytest, "html", None)
                if pytest_html:
                    pytest_temp_values = getattr(pytest, "temp", {})
                    extra = getattr(pytest_temp_values, "extras", [])
                    extra.append(extras.html('<p>Сценарий: Поиск несуществующих товаров. Результат: PASSED</p>'))
        except Exception as e:
            screenshot = driver.get_screenshot_as_png()
            with open(f'screenshot_search_{query.replace(" ", "_")}_failure.png', 'wb') as f:
                f.write(screenshot)
            print(f"Search test for '{query}' failed: {str(e)} (Дефект: Slow load or missing element)")
            raise e