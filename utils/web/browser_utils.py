"""
Utility module for browser-based operations using Selenium WebDriver.
Provides functionality to render HTML files to images using headless Chrome.
"""

# Standard library imports
import os
from time import sleep
import tempfile
import threading

# Third-party imports
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.common.exceptions import WebDriverException
from webdriver_manager.chrome import ChromeDriverManager
from settings.media import BrowserSettings
from utils.media.landscape_fit import LandscapeFitError


# Global lock for browser operations
_browser_lock = threading.Lock()
# Singleton pattern for ChromeDriverManager to prevent multiple downloads
_driver_manager = None
_driver_manager_lock = threading.Lock()


def get_chrome_driver_manager():
    """Get or create a singleton ChromeDriverManager instance."""
    global _driver_manager
    with _driver_manager_lock:
        if _driver_manager is None:
            _driver_manager = ChromeDriverManager()
        return _driver_manager


def build_chrome_options(
    *, width: int, height: int, user_data_dir: str, force_scale_1: bool
) -> Options:
    """Headless Chrome options. Device scale 1 is added only when requested."""
    options = Options()
    options.add_argument('--headless')
    options.add_argument(f'--window-size={width},{height}')
    options.add_argument(f'--user-data-dir={user_data_dir}')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    if force_scale_1:
        options.add_argument('--force-device-scale-factor=1')
    return options


def render_card_to_image(
    html_file: str,
    output_image: str,
    *,
    element_css: str | None = None,
    force_scale_1: bool = False,
    window_width: int | None = None,
    window_height: int | None = None,
) -> None:
    """
    Renders an HTML file to an image using headless Chrome browser.
    Uses a global lock to prevent concurrent ChromeDriver access.

    Args:
        html_file (str): Path to the HTML file to be rendered
        output_image (str): Path where the output image will be saved
        element_css: When set, screenshot this element instead of the window.
        force_scale_1: Add --force-device-scale-factor=1. Shorts leave this false.
        window_width: Chrome window width. Defaults to BrowserSettings.WINDOW_WIDTH.
        window_height: Chrome window height. Defaults to BrowserSettings.WINDOW_HEIGHT.

    Returns:
        None

    Raises:
        FileNotFoundError: If the HTML file doesn't exist
        LandscapeFitError: If ``element_css`` extends past the viewport
        WebDriverException: If there's an issue with the browser
        Exception: For other unexpected errors
    """
    driver = None

    # Use a lock to prevent concurrent ChromeDriver operations
    with _browser_lock:
        try:
            if not os.path.exists(html_file):
                raise FileNotFoundError(f"HTML file not found: {html_file}")

            # Shorts pass neither flag, so they keep save_screenshot, no
            # --force-device-scale-factor=1, and the 820×820 BrowserSettings window.
            # The viewport override below uses these resolved dimensions.
            temp_dir = tempfile.mkdtemp()
            width = (
                BrowserSettings.WINDOW_WIDTH if window_width is None else window_width
            )
            height = (
                BrowserSettings.WINDOW_HEIGHT if window_height is None else window_height
            )
            options = build_chrome_options(
                width=width,
                height=height,
                user_data_dir=temp_dir,
                force_scale_1=force_scale_1,
            )

            # Get the driver path using the singleton manager
            driver_manager = get_chrome_driver_manager()
            driver_path = driver_manager.install()

            # Initialize Chrome WebDriver with the installed driver
            driver = webdriver.Chrome(service=Service(driver_path), options=options)

            # --window-size is the window, not the layout viewport. Chrome 159
            # gives a 1760×820 window a 1760×677 viewport, and element.screenshot
            # still returns a full-size PNG with the bottom unpainted. Force the
            # viewport only for the landscape card. A Short call passes neither
            # flag and keeps today's window and device scale.
            if element_css is not None or force_scale_1:
                driver.execute_cdp_cmd(
                    "Emulation.setDeviceMetricsOverride",
                    {
                        "width": width,
                        "height": height,
                        "deviceScaleFactor": 1,
                        "mobile": False,
                    },
                )

            # Convert local file path to URL format
            file_path = f"file://{os.path.abspath(html_file)}"

            # Load and render the HTML file
            driver.get(file_path)
            sleep(BrowserSettings.BROWSER_WAIT_TIME)  # Wait for the page to render completely

            # Create output directory if it doesn't exist
            os.makedirs(os.path.dirname(output_image), exist_ok=True)

            # Capture the card element, or the full window when no selector is given.
            if element_css is not None:
                element = driver.find_element(By.CSS_SELECTOR, element_css)
                box = driver.execute_script(
                    """
                    const rect = arguments[0].getBoundingClientRect();
                    return {
                        bottom: rect.bottom,
                        right: rect.right,
                        innerWidth: window.innerWidth,
                        innerHeight: window.innerHeight,
                    };
                    """,
                    element,
                )
                if box["bottom"] > box["innerHeight"] or box["right"] > box["innerWidth"]:
                    raise LandscapeFitError("card does not fit the landscape poster")
                element.screenshot(output_image)
            else:
                driver.save_screenshot(output_image)

        except FileNotFoundError as e:
            print(f"File error: {str(e)}")
            raise
        except LandscapeFitError:
            raise
        except WebDriverException as e:
            print(f"Browser error: {str(e)}")
            raise
        except Exception as e:
            print(f"Unexpected error: {str(e)}")
            raise
        finally:
            if driver:
                try:
                    driver.quit()
                except Exception as e:
                    print(f"Error while closing browser: {str(e)}")
