import pytest
import re
from playwright.sync_api import Page, expect


def clear_history_before_test(page: Page):
    page.goto("/")
    page.on("dialog", lambda dialog: dialog.accept())
    if page.locator(".history-item").count() > 0:
        page.click("button:has-text('Очистить')")
        page.wait_for_timeout(300)


class TestBasicCalculations:
    
    def test_addition_success(self, page: Page):
        page.goto("/")
        page.fill("#num-a", "10")
        page.fill("#num-b", "25")
        page.click("button:has-text('Сложить')")
        result = page.locator("#result")
        expect(result).to_contain_text("35")
        page.wait_for_timeout(300)
        history_item = page.locator(".history-item").first
        expect(history_item).to_contain_text("add")
    
    def test_division_by_zero_error(self, page: Page):
        page.goto("/")
        page.fill("#num-a", "100")
        page.fill("#num-b", "0")
        page.click("button:has-text('Разделить')")
        result = page.locator("#result")
        expect(result).to_contain_text("Ошибка")
        expect(result).to_have_class(re.compile("error"))
    
    def test_square_root_calculation(self, page: Page):
        page.goto("/")
        page.fill("#num-a", "144")
        page.click("button:has-text('Корень')")
        result = page.locator("#result")
        expect(result).to_contain_text("12")
    
    def test_square_root_negative_error(self, page: Page):
        page.goto("/")
        page.fill("#num-a", "-25")
        page.click("button:has-text('Корень')")
        result = page.locator("#result")
        expect(result).to_contain_text("Ошибка")
        expect(result).to_have_class(re.compile("error"))


class TestHistoryManagement:
    
    def test_history_updates_after_calculation(self, page: Page):
        clear_history_before_test(page)
        initial_count = page.locator(".history-item").count()
        page.fill("#num-a", "5")
        page.fill("#num-b", "3")
        page.click("button:has-text('Сложить')")
        page.wait_for_timeout(500)
        new_count = page.locator(".history-item").count()
        assert new_count == initial_count + 1
    
    def test_clear_history(self, page: Page):
        page.goto("/")
        page.fill("#num-a", "7")
        page.fill("#num-b", "8")
        page.click("button:has-text('Сложить')")
        page.wait_for_selector(".history-item")
        page.on("dialog", lambda dialog: dialog.accept())
        page.click("button:has-text('Очистить')")
        page.wait_for_timeout(500)
        empty_message = page.locator(".empty-history")
        expect(empty_message).to_be_visible()
        expect(empty_message).to_contain_text("История пуста")
        total_calc = page.locator("#total-calc")
        expect(total_calc).to_contain_text("0")


class TestStatisticsCalculations:
    
    def test_mean_calculation(self, page: Page):
        page.goto("/")
        page.fill("#numbers-list", "10, 20, 30, 40, 50")
        page.click("button:has-text('Среднее')")
        result = page.locator("#stats-result")
        expect(result).to_contain_text("30")
    
    def test_empty_list_error(self, page: Page):
        page.goto("/")
        page.fill("#numbers-list", "")
        page.click("button:has-text('Среднее')")
        result = page.locator("#stats-result")
        expect(result).to_contain_text("Введите числа")
        expect(result).to_have_class(re.compile("error"))


class TestGeometryAndTrigonometry:
    
    def test_circle_area_calculation(self, page: Page):
        page.goto("/")
        page.fill("#geo-value", "5")
        page.click("button:has-text('Площадь круга')")
        result = page.locator("#geo-result")
        expect(result).to_contain_text("78.5398")
    
    def test_sin_90_degrees(self, page: Page):
        page.goto("/")
        page.fill("#geo-value", "90")
        page.click("button:has-text('sin(x°)')")
        result = page.locator("#geo-result")
        expect(result).to_contain_text("1.0")
    
    def test_cos_0_degrees(self, page: Page):
        page.goto("/")
        page.fill("#geo-value", "0")
        page.click("button:has-text('cos(x°)')")
        result = page.locator("#geo-result")
        expect(result).to_contain_text("1.0")


class TestUserWorkflow:
    
    def test_complete_calculation_workflow(self, page: Page):
        clear_history_before_test(page)
        expect(page).to_have_title("Калькулятор")
        expect(page.locator("h1")).to_contain_text("Калькулятор")
        page.fill("#num-a", "100")
        page.fill("#num-b", "50")
        page.click("button:has-text('Сложить')")
        expect(page.locator("#result")).to_contain_text("150")
        page.fill("#num-a", "150")
        page.fill("#num-b", "30")
        page.click("button:has-text('Вычесть')")
        expect(page.locator("#result")).to_contain_text("120")
        page.fill("#num-a", "120")
        page.fill("#num-b", "0.5")
        page.click("button:has-text('Умножить')")
        expect(page.locator("#result")).to_contain_text("60")
        page.wait_for_timeout(500)
        history_count = page.locator(".history-item").count()
        assert history_count >= 3
    
    def test_ui_elements_visible(self, page: Page):
        page.goto("/")
        expect(page.locator("#num-a")).to_be_visible()
        expect(page.locator("#num-b")).to_be_visible()
        expect(page.locator("#numbers-list")).to_be_visible()
        expect(page.locator("#geo-value")).to_be_visible()
        expect(page.locator("button:has-text('Сложить')")).to_be_visible()
        expect(page.locator("button:has-text('Разделить')")).to_be_visible()
        expect(page.locator("button:has-text('Среднее')")).to_be_visible()
        expect(page.locator("button:has-text('Площадь круга')")).to_be_visible()
        expect(page.locator("button:has-text('Очистить')")).to_be_visible()
        expect(page.locator("#result")).to_be_visible()
        expect(page.locator("#stats-result")).to_be_visible()
        expect(page.locator("#geo-result")).to_be_visible()
