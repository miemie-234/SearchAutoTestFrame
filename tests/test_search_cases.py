import logging
import pytest
from pages.home_page import HomePage
from utils.screenshot import save_screenshot

@pytest.mark.ui
def test_search_cases(driver, settings, screenshot_dir, search_cases):
    base_url = settings["base_url"]
    if not search_cases:
        pytest.skip("No cases provided in data/search_cases.yaml")

    for case in search_cases:
        kw = case["keyword"]
        page = HomePage(driver, settings.get("wait_timeout", 10)).open(base_url).search(kw)
        page.wait_loaded(min_items=5).load_all_results()

        exp = (case.get("expect") or {})
        if exp.get("url_contains"):
            assert exp["url_contains"] in driver.current_url

        tpl = (case.get("screenshot") or "{keyword}") + "_{ts}.png"
        path = save_screenshot(driver, kw, screenshot_dir, filename_tpl=tpl, fullpage=True)
        logging.info("[%s] 整页截图：%s", case.get("id"), path)
