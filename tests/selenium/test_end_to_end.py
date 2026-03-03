import os
import tempfile
import threading
import unittest

from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from app import create_app
from app.extensions import db
from app.models import Course


def _start_server(app, host="127.0.0.1", port=0):
    from werkzeug.serving import make_server

    server = make_server(host, port, app)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, thread


class EndToEndTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if os.getenv("RUN_SELENIUM") != "1":
            raise unittest.SkipTest("Set RUN_SELENIUM=1 to run Selenium tests.")

        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options
            from selenium.webdriver.chrome.service import Service
            from webdriver_manager.chrome import ChromeDriverManager

            options = Options()
            options.add_argument("--headless=new")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--window-size=1280,900")

            cls._driver = webdriver.Chrome(
                service=Service(ChromeDriverManager().install()),
                options=options,
            )
        except WebDriverException as e:
            raise unittest.SkipTest(f"Chrome driver setup failed: {e}") from e
        except Exception as e:
            raise unittest.SkipTest(f"Selenium setup failed: {e}") from e

    @classmethod
    def tearDownClass(cls):
        if hasattr(cls, "_driver"):
            cls._driver.quit()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()

        class SeleniumConfig:
            TESTING = True
            SECRET_KEY = "selenium-secret"
            SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(self.tmp.name, 'selenium.db')}"
            SQLALCHEMY_TRACK_MODIFICATIONS = False
            WTF_CSRF_ENABLED = True

        self.app = create_app(SeleniumConfig)
        with self.app.app_context():
            db.create_all()
            db.session.add_all(
                [
                    Course(code="CS101", title="Intro to CS", description=""),
                    Course(code="MATH201", title="Calculus I", description=""),
                ]
            )
            db.session.commit()

        self.server, _ = _start_server(self.app)
        self.base_url = f"http://127.0.0.1:{self.server.server_port}"
        self.driver = self._driver
        self.wait = WebDriverWait(self.driver, 10)

    def tearDown(self):
        if hasattr(self, "server"):
            self.server.shutdown()
            self.server.server_close()
        if hasattr(self, "tmp"):
            self.tmp.cleanup()

    def test_register_enroll_view_grades(self):
        self.driver.get(self.base_url + "/auth/register")

        self.wait.until(EC.presence_of_element_located((By.NAME, "name"))).send_keys("Selenium User")
        self.driver.find_element(By.NAME, "email").send_keys("selenium@example.com")
        self.driver.find_element(By.NAME, "password").send_keys("password123")
        self.driver.find_element(By.NAME, "confirm_password").send_keys("password123")
        self.driver.find_element(By.NAME, "submit").click()

        self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "h1")))

        self.driver.get(self.base_url + "/courses")
        self.wait.until(EC.presence_of_element_located((By.XPATH, "//button[contains(., 'Enroll')]"))).click()

        self.wait.until(EC.presence_of_element_located((By.XPATH, "//button[contains(., 'Unenroll')]")))

        self.driver.get(self.base_url + "/grades")
        self.wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(., 'CS101')]")))


if __name__ == "__main__":
    unittest.main()

