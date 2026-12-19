import os
import time
from selenium import webdriver
from selenium.common import NoSuchElementException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
# from webdriver_manager.chrome import ChromeDriverManager
# from selenium.webdriver.chrome.service import Service
# from selenium.common.exceptions import WebDriverException


class SeleniumUtils:
    def __init__(self):
        # self.driver = self.initialize_chrome_webdriver()
        self.driver = self.initialize_chrome_webdriver()

    def initialize_chrome_webdriver(self):
        try:
            print(f"Initializing webdriver: chrome")

            options = webdriver.ChromeOptions()
            options.add_argument("--maximize")
            options.add_argument("--disable-gpu")
            options.add_argument("--enable-software-rendering")
            options.add_argument("--disable-blink-features=AutomationControlled")
            options.add_argument("--enable-webgl")
            options.add_argument("--enable-webrtc")
            # options.add_argument("--disable-sync")  # Prevents the sign-in prompt
            options.add_argument("--disable-popup-blocking")  # Blocks unexpected popups
            options.add_argument("--disable-features=SignInInterceptBubbleV2")
            # # options.add_argument("--headless=new")
            # options.add_argument("--disable-infobars")
            # options.add_argument("--disable-session-crashed-bubble")
            options.add_argument("--remote-debugging-port=9222")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_experimental_option("detach", True)  # keep Chrome open after script
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option("useAutomationExtension", False)
            options.add_argument("--disable-blink-features=AutomationControlled")
            # 🔹 Use your local Chrome profile
            # options.add_argument(f"--profile-directory=Default")
            options.add_argument(
                "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/139.0.0.0 Safari/537.36"
            )

            driver = webdriver.Chrome(options=options)

            if driver.session_id:
                print(f"Initialized webdriver: chrome")
                return driver

        except Exception as e:
            print(f"Error initializing Chrome WebDriver: {e}")
            return None

    def initialize_chrome_webdriver_with_extension(self, extension_directory=""):
        try:
            print(f"Initializing webdriver: chrome")

            options = webdriver.ChromeOptions()
            options.add_argument("--window-size=1920,1080")
            options.add_argument("--disable-gpu")
            options.add_argument("--enable-software-rendering")
            options.add_argument("--disable-blink-features=AutomationControlled")
            options.add_argument("--enable-webgl")
            options.add_argument("--enable-webrtc")
            options.add_argument("--disable-sync")  # Prevents the sign-in prompt
            options.add_argument("--disable-popup-blocking")  # Blocks unexpected popups
            options.add_argument("--disable-features=SignInInterceptBubbleV2")
            # options.add_argument("--headless=new")
            extension_directory = os.getcwd() + "/phantom"
            options.add_extension(extension_directory + ".crx")  # load the extension using the crx file
            options.add_argument(f"--load-extension={extension_directory}")
            driver = webdriver.Chrome(options=options)
            driver.execute_script("window.open = function() {};")
            driver.execute_script("window.setTimeout = function() {};")

            user_agent_array = [
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36",
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/107.0.0.0 Safari/537.36", ]
            for i in range(len(user_agent_array)):
                driver.execute_cdp_cmd("Network.setUserAgentOverride", {"userAgent": user_agent_array[i]})
                print(driver.execute_script("return navigator.userAgent;"))

            driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {"source": """ Object.defineProperty(navigator, 'webdriver', { get: () => undefined }); """})

            if driver.session_id:
                print(f"Initialized webdriver: chrome")
                return driver

        except Exception as error:
            print(f"initialize_chrome_webdriver() error: {error}")

    def go_to_url(self, url):
        try:
            print("navigating_to_URL start")
            self.driver.get(url)
            print("navigating_to_URL end")
        except Exception as e:
            print("URL not found error: ", url)

    def wait_for_element_presence(self, xpath, wait_secs=60, By=By.XPATH):
        try:
            print("wait_for_element_presence start")
            WebDriverWait(self.driver, wait_secs).until(EC.presence_of_element_located((By, xpath)))
            print("wait_for_element_presence end")
        except Exception as e:
            print(f"wait_for_element_presence Failed {e} XPath :: {xpath}")

    def wait_for_loading_to_finish(self, xpath, wait_secs=60, By=By.XPATH):
        try:
            print("wait_for_loading_to_finish start")
            element = WebDriverWait(self.driver, wait_secs).until(EC.invisibility_of_element_located((By, xpath)))
            print(f"wait_for_loading_to_finish end")
        except Exception as e:
            print(f"wait_for_loading_to_finish Failed {e} XPath :: {xpath}")

    def wait_for_element_intractable(self, xpath, wait_secs="", By=By.XPATH):
        if wait_secs == "":
            wait_secs = 60
        try:
            print("wait_for_element_intractable start")
            element = WebDriverWait(self.driver, wait_secs).until(EC.visibility_of_element_located((By, xpath)))
            print(f"wait_for_element_intractable end")
        except Exception as e:
            # print(f"wait_for_element_intractable Failed {e} XPath :: {xpath}")
            print(f"wait_for_element_intractable Failed XPath :: {xpath}")

    def click_element(self, xpath, By=By.XPATH):
        try:
            element = self.get_element(xpath)
            if element is not False:
                element.click()
        except Exception as e:
            print(f"Click Failed:: Error {e} XPath :: {xpath}")

    def get_element(self, xpath, By=By.XPATH):
        try:
            element = self.driver.find_element(By, xpath)
            if element not in [False, None]:
                return element
        except Exception as e:
            print(f"get_element Failed:: Error {e} XPath:: {xpath}")
            return False

    def get_element_text(self, xpath, By=By.XPATH):
        try:
            element_text = self.get_element(xpath).text
            if element_text not in ["", None, False]:
                return element_text
        except Exception as e:
            print(f"get_element_text Failed:: Error {e} XPath:: {xpath}")

    def fill_keys_value(self, xpath, keys_value, By=By.XPATH):
        try:
            element = self.get_element(xpath)
            element.send_keys(keys_value)
            time.sleep(0.5)
        except Exception as e:
            print(f"fill_keys_value Failed:: Error {e} XPath:: {xpath}")

    def isElementPresent(self, xpath, By=By.XPATH):
        try:
            element = self.driver.find_element(By, xpath)
            if element not in [False, None]:
                return True
            else:
                return False
        except NoSuchElementException:
            return False
        except Exception as e:
            print(f"isElementPresent Failed:: Error {e} XPath:: {xpath}")
            return False

    def close_session(self):
        self.driver.quit()

    def take_screenshot_with_directory(self, directory, filename):
        # Ensure the directory exists
        if not os.path.exists(directory):
            os.makedirs(directory)

        # Construct the full path
        filepath = os.path.join(directory, filename + ".png")

        # Take the screenshot and save it to the specified path
        self.driver.save_screenshot(filepath)
        print(f"Screenshot saved at: {filepath}")


    def scroll_to_element(self, xpath, By=By.XPATH):
        try:
            element = self.get_element(xpath)
            self.driver.execute_script("arguments[0].scrollIntoView();", element)
            time.sleep(0.1)
        except Exception as e:
            print(f"scroll_to_element Failed:: Error {e} XPath:: {xpath}")

    def get_text_list(self, xpath, By=By.XPATH):
        try:
            print("get_text_list start.")
            element_text_data_list = []
            elements = self.driver.find_elements(By, xpath)
            if elements and len(elements) > 0:
                for element in elements:
                    element_text_data = element.text
                    element_text_data_list.append(element_text_data)
                print("get_text_list end.")
                return element_text_data_list
            return False
        except Exception as error:
            print(f"get_text_list Error: {error}")
            return False

    def get_elements_list(self, xpath, By=By.XPATH):
        try:
            elements = self.driver.find_elements(By, xpath)
            if elements not in [False, None]:
                return elements
            return []
        except Exception as error:
            print(f"get_elements_list Error: {error}")
            return False

