import time
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException
from .base_page import BasePage

class SearchResultsPage(BasePage):
    # 常见结果容器/条目（多候选，命中其一即可）
    CONTAINER_CANDIDATES = [
        (By.CSS_SELECTOR, ".xy-search, .xy_so, .search, .main, .mainer, .cont, #container, #main"),
    ]
    ITEM_CANDIDATES = [
        (By.CSS_SELECTOR, ".xy-search-list li a"),
        (By.CSS_SELECTOR, ".search-list li a"),
        (By.CSS_SELECTOR, ".list li a"),
        (By.CSS_SELECTOR, ".news-list li a"),
        (By.CSS_SELECTOR, ".result li a"),
        (By.CSS_SELECTOR, "ul li a"),
    ]

    def wait_loaded(self, min_items: int = 3):
        """等待：URL已到搜索页 + 至少出现N个结果条目 + 文档ready"""
        self.wait.until(lambda d: "qt=" in d.current_url)

        # 容器出现（任一）
        for by, sel in self.CONTAINER_CANDIDATES:
            try:
                self.visible((by, sel))
                break
            except TimeoutException:
                continue  # 尝试下一个容器

        # 至少 N 个结果项（任一候选选择器）
        def _has_enough_items(d):
            for by, sel in self.ITEM_CANDIDATES:
                if len(d.find_elements(by, sel)) >= min_items:
                    return True
            return False

        self.wait.until(_has_enough_items)
        self.wait.until(lambda d: d.execute_script("return document.readyState") == "complete")
        return self

    def load_all_results(self, max_scrolls: int = 20, pause: float = 0.6):
        """向下滚动触发更多结果/懒加载，直到高度不再增长或达到上限"""
        last_h = 0
        for _ in range(max_scrolls):
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(pause)
            h = self.driver.execute_script("return document.body.scrollHeight")
            if h == last_h:
                break
            last_h = h
        return self

    def loaded(self) -> bool:
        return ("qt=" in self.driver.current_url) and bool(self.driver.title)
