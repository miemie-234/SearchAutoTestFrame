import os
import re
import yaml
import pytest
from datetime import datetime
from selenium import webdriver

# ---------- 命令行参数 ----------
def pytest_addoption(parser):
    parser.addoption("--browser", action="store", default=None, help="chrome/firefox/edge")
    parser.addoption("--headless", action="store_true", help="Run in headless mode")
    # 新增：只跑 keywords 或 cases
    parser.addoption("--dataset", action="store", choices=["keywords", "cases", "all"], default="all",
                     help="Choose which dataset tests to run: keywords | cases | all")

# ---------- 配置 ----------
@pytest.fixture(scope="session")
def settings(pytestconfig):
    with open(os.path.join("config", "config.yaml"), "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}
    # CLI 覆盖
    if pytestconfig.getoption("--browser"):
        cfg["browser"] = pytestconfig.getoption("--browser")
    if pytestconfig.getoption("--headless"):
        cfg["headless"] = True
    return cfg

@pytest.fixture(scope="session")
def screenshot_dir(settings):
    out = settings.get("screenshot_dir", "screenshots")
    os.makedirs(out, exist_ok=True)
    return out

# ---------- 驱动 ----------
def _make_driver(settings):
    browser = settings.get("browser", "chrome").lower()
    headless = settings.get("headless", False)

    options = webdriver.ChromeOptions()
    if headless:
        options.add_argument("--headless=new")
    return webdriver.Chrome(options=options)

    # if browser == "chrome":
    #     options = webdriver.ChromeOptions()
    #     if headless:
    #         options.add_argument("--headless=new")
    #     return webdriver.Chrome(options=options)
    #
    # if browser == "edge":
    #     from selenium.webdriver.edge.options import Options
    #     options = Options()
    #     if headless:
    #         options.add_argument("--headless=new")
    #     return webdriver.Edge(options=options)
    #
    # if browser == "firefox":
    #     from selenium.webdriver.firefox.options import Options
    #     options = Options()
    #     if headless:
    #         options.add_argument("-headless")
    #     return webdriver.Firefox(options=options)

    raise RuntimeError(f"Unsupported browser: {browser}")

@pytest.fixture
def driver(settings):
    d = _make_driver(settings)
    d.set_page_load_timeout(settings.get("page_load_timeout", 30))
    yield d
    d.quit()

# ---------- 数据层 ----------
@pytest.fixture(scope="session")
def keywords_data():
    with open(os.path.join("data", "keywords.yaml"), "r", encoding="utf-8") as f:
        obj = yaml.safe_load(f) or {}
    return obj.get("keywords", [])

@pytest.fixture(scope="session")
def search_cases():
    with open(os.path.join("data", "search_cases.yaml"), "r", encoding="utf-8") as f:
        obj = yaml.safe_load(f) or {}
    return obj.get("cases", [])

# ---------- 工具 ----------
def safe_name(s: str) -> str:
    return re.sub(r'[\\/:*?"<>|]+', "_", s).strip()[:60] or "keyword"

def save_screenshot(driver, out_dir, keyword, tpl="{keyword}_{ts}.png"):
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    fname = tpl.format(keyword=safe_name(keyword), ts=ts)
    path = os.path.join(out_dir, fname)
    driver.save_screenshot(path)
    return os.path.abspath(path)

# ---------- 失败自动截图 ----------
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    if rep.failed and "driver" in item.fixturenames:
        driver = item.funcargs["driver"]
        out_dir = item.funcargs.get("screenshot_dir", "screenshots")
        os.makedirs(out_dir, exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(out_dir, f"FAILED_{item.name}_{ts}.png")
        try:
            driver.save_screenshot(path)
            rep.extra = getattr(rep, "extra", []) + [("screenshot", path)]
            print(f"\n[失败截图] {path}")
        except Exception as e:
            print(f"\n[失败截图失败] {e}")

# ---------- 测试用例筛选 ----------
def pytest_collection_modifyitems(config, items):
    """根据 --dataset 选择性保留测试，跑完自动结束"""
    dataset = config.getoption("--dataset")
    if dataset == "all":
        return

    keep = []
    deselected = []
    for item in items:
        node = item.nodeid
        if dataset == "keywords":
            if "test_search_keywords.py" in node:
                keep.append(item)
            else:
                deselected.append(item)
        elif dataset == "cases":
            if "test_search_cases.py" in node:
                keep.append(item)
            else:
                deselected.append(item)

    if deselected:
        config.hook.pytest_deselected(items=deselected)
        items[:] = keep  # 仅保留需要跑的用例

