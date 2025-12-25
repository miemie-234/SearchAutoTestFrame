import logging
import pytest
from pages.home_page import HomePage
from utils.screenshot import save_screenshot

@pytest.mark.ui
def test_search_keywords(driver, settings, screenshot_dir, keywords_data):
    base_url = settings["base_url"]
    if not keywords_data:
        pytest.skip("No keywords provided")

    for kw in keywords_data:
        page = HomePage(driver, settings.get("wait_timeout", 10)).open(base_url).search(kw)
        page.wait_loaded(min_items=3).load_all_results()     # <== 关键：等出来再截
        path = save_screenshot(driver, kw, screenshot_dir, filename_tpl="{keyword}_{ts}.png", fullpage=True)
        logging.info("整页截图：%s", path)
