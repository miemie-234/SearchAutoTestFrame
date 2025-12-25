import os
import base64
from datetime import datetime
from .helpers import safe_name

def _fullpage_screenshot_chromium(driver) -> bytes:
    """
    使用 Chrome DevTools Protocol 获取整页截图（Chrome/Edge）。
    返回 PNG 二进制。
    """
    # 1) 获取页面布局尺寸
    metrics = driver.execute_cdp_cmd("Page.getLayoutMetrics", {})
    width = int(metrics["contentSize"]["width"])
    height = int(metrics["contentSize"]["height"])

    # 2) 设置虚拟视口，保证能截到全部内容
    driver.execute_cdp_cmd("Emulation.setDeviceMetricsOverride", {
        "mobile": False,
        "width": width,
        "height": height,
        "deviceScaleFactor": 1,
        "screenOrientation": {"type": "portraitPrimary", "angle": 0},
    })

    # 3) 截图（beyond viewport）
    result = driver.execute_cdp_cmd("Page.captureScreenshot", {
        "fromSurface": True,
        "captureBeyondViewport": True
    })
    return base64.b64decode(result["data"])

def _fullpage_screenshot_firefox(driver, path: str) -> bool:
    """
    Firefox 提供了全页截图 API（部分版本支持）。
    返回是否成功。
    """
    try:
        return driver.get_full_page_screenshot_as_file(path)
    except Exception:
        return False

def save_screenshot(driver, keyword: str, out_dir: str, filename_tpl: str = "{keyword}_{ts}.png", fullpage: bool = False) -> str:
    """
    保存截图：
      - filename_tpl 支持 {keyword}（已文件名安全化）、{ts}
      - fullpage=True 时尝试整页截图（优先 CDP；Firefox 尝试内置 API；否则退化为可视区域）
    """
    os.makedirs(out_dir, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    fname = filename_tpl.format(keyword=safe_name(keyword), ts=ts)
    path = os.path.join(out_dir, fname)

    if fullpage:
        # 先尝试 Chromium 的 CDP
        try:
            png = _fullpage_screenshot_chromium(driver)
            with open(path, "wb") as f:
                f.write(png)
            return os.path.abspath(path)
        except Exception:
            # 再尝试 Firefox 的原生全页接口
            if _fullpage_screenshot_firefox(driver, path):
                return os.path.abspath(path)
            # 最后退化为普通截图
    driver.save_screenshot(path)
    return os.path.abspath(path)
