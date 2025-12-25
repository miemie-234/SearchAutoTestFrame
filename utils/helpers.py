# utils/helpers.py
import re
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

def safe_name(s: str) -> str:
    s = re.sub(r'[\\/:*?"<>|]+', "_", s)
    return s.strip()[:60] or "keyword"

def wait_for_full_render(driver, timeout=20):
    """
    等待搜索结果页“基本稳定”：DOM ready、URL含qt=、常见loading消失，
    并向下滚动直到页面高度稳定（处理懒加载）。
    """
    wait = WebDriverWait(driver, timeout)

    # 1) DOM 完成
    wait.until(lambda d: d.execute_script("return document.readyState") == "complete")

    # 2) 结果页 URL（你的站点搜索会带 qt= 参数）
    wait.until(lambda d: "qt=" in d.current_url)

    # 3) 常见 loading 遮罩消失（若站点名称不同，不会报错，只是跳过）
    spinner_selectors = [
        ".loading", ".el-loading-mask", ".el-loading-spinner",
        ".layui-layer-loading", ".weui-loading", ".ant-spin-spinning"
    ]
    def no_spinner(d):
        try:
            for s in spinner_selectors:
                if d.find_elements(By.CSS_SELECTOR, s):
                    return False
            return True
        except Exception:
            return True
    wait.until(no_spinner)

    # 4) 循环滚动到底并等待高度稳定（懒加载）
    stable_rounds_needed = 2           # 连续 N 次高度不变才算稳定
    stable_rounds = 0
    last_h = 0
    for _ in range(40):                # 最多滚 40 次，足够绝大多数页面
        h = driver.execute_script(
            "return Math.max(document.body.scrollHeight, document.documentElement.scrollHeight);"
        )
        if h == last_h:
            stable_rounds += 1
            if stable_rounds >= stable_rounds_needed:
                break
        else:
            stable_rounds = 0
            last_h = h
        driver.execute_script("window.scrollTo(0, arguments[0]);", h)
        time.sleep(0.35)  # 给懒加载一点渲染时间
