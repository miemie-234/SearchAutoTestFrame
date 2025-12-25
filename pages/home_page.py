from selenium.webdriver.common.by import By
from .base_page import BasePage
from .search_results_page import SearchResultsPage

class HomePage(BasePage):
    # 咸阳市政府网：首页搜索框与按钮
    INPUT = (By.ID, "q")
    BTN   = (By.CSS_SELECTOR, ".xy-search button")

    def search(self, keyword: str) -> SearchResultsPage:
        # 输入关键词并点击
        box = self.visible(self.INPUT)
        box.clear()
        box.send_keys(keyword)

        old_handles = self.driver.window_handles
        self.clickable(self.BTN).click()

        # 等待新窗口并切换
        self.wait.until(lambda d: len(d.window_handles) > len(old_handles))
        self.driver.switch_to.window(self.driver.window_handles[-1])

        # 结果页 URL 通常会带 qt= 查询参数
        self.wait.until(lambda d: "qt=" in d.current_url)
        return SearchResultsPage(self.driver, self.wait._timeout)
