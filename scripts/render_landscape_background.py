"""Screenshot the landscape news poster once, at device scale 1."""

import sys
import tempfile
from pathlib import Path
from time import sleep

from selenium import webdriver
from selenium.webdriver.chrome.service import Service

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from settings.media import BrowserSettings
from settings.paths import PathSettings
from utils.media.landscape_fit import assert_landscape_background
from utils.web.browser_utils import build_chrome_options, get_chrome_driver_manager

SOURCE_HTML = ROOT / "assets" / "images" / "bg_landscape_source.html"

# Chrome 159's screenshot is 143px shorter than the --window-size height.
# A 1223px window produces a 1920x1080 PNG. Do not crop or scale the file.
CHROME_WINDOW_WIDTH = 1920
CHROME_WINDOW_HEIGHT = 1223


def render_landscape_background() -> str:
    """Write assets/images/bg_image_landscape.png and require a 1920x1080 IHDR."""
    output_image = ROOT / PathSettings.get_landscape_background()
    driver = None
    with tempfile.TemporaryDirectory() as temp_dir:
        options = build_chrome_options(
            width=CHROME_WINDOW_WIDTH,
            height=CHROME_WINDOW_HEIGHT,
            user_data_dir=temp_dir,
            force_scale_1=True,
        )
        driver_path = get_chrome_driver_manager().install()
        try:
            driver = webdriver.Chrome(service=Service(driver_path), options=options)
            driver.get(SOURCE_HTML.resolve().as_uri())
            sleep(BrowserSettings.BROWSER_WAIT_TIME)
            output_image.parent.mkdir(parents=True, exist_ok=True)
            driver.save_screenshot(str(output_image))
        finally:
            if driver is not None:
                driver.quit()

    assert_landscape_background(str(output_image))
    return str(output_image)


if __name__ == "__main__":
    print(render_landscape_background())
