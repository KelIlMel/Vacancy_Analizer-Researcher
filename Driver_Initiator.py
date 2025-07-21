import time
from selenium import webdriver
from selenium_stealth import stealth
import os
from fake_useragent import UserAgent
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By


class DriverInitiate:

    @staticmethod
    def scrolldown(driver, deep: int):
        for _ in range(deep):
            driver.execute_script('window.scrollBy(0, 500)')
            time.sleep(0.1)

    @staticmethod
    def get_random_chrome_user_agent():
        user_agent = UserAgent(browsers='chrome', os='windows', platforms='pc')
        return user_agent.random

    def init_webdriver(self, user_id: int, incognito_mode: bool = False):
        options = Options()
        options.add_argument("start-maximized")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)

        script_dir = os.path.dirname(os.path.abspath(__file__))
        base_directory = os.path.join(script_dir, 'users')
        user_directory = os.path.join(base_directory, f'user_{user_id}')

        options.add_argument(f'user-data-dir={user_directory}')
        options.add_argument('--disable-gpu')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument("--disable-notifications")
        options.add_argument("--disable-popup-blocking")
        options.add_argument('--no-sandbox')
        if incognito_mode is True:
            options.add_argument("--incognito")

        driver = webdriver.Chrome(options=options)
        ua = self.get_random_chrome_user_agent()
        stealth(driver=driver,
                user_agent=ua,
                languages=["ru-RU", "ru"],
                vendor="Google Inc.",
                platform="Win32",
                webgl_vendor="Intel Inc.",
                renderer="Intel Iris OpenGL Engine",
                fix_hairline=True,
                run_on_insecure_origins=True
                )

        driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
            'source': '''
                delete window.cdc_adoQpoasnfa76pfcZLmcfl_Array;
                delete window.cdc_adoQpoasnfa76pfcZLmcfl_Promise;
                delete window.cdc_adoQpoasnfa76pfcZLmcfl_Symbol;
          '''
        })
        return driver

    def driver_starter(self, url: str, user_id: int):
        driver = self.init_webdriver(user_id)
        driver.get(url)
        # self.scrolldown(driver, 50)
        # time.sleep(15)
        # driver.quit()
        return driver

    def registration_starter(self, driver, login: str, ):
        driver.get(f"https://kaliningrad.hh.ru/account/login?role=applicant&backurl=%2F&hhtmFrom=main")
        time.sleep(2)
        # Click the button 'I`m in search for job'
        driver.find_element(By.XPATH, '//*[@id="HH-React-Root"]/div/div[1]/div/div/div[1]/div/div/div/div/div/div[1]'
                                      '/div/div/form/div/div[2]/div/label[1]/div').click()
        # Click the button 'Login'
        driver.find_element(By.XPATH, '//*[@id="HH-React-Root"]/div/div[1]/div/div/div[1]/div/div/div/div/div/div'
                                      '[1]/div/div/form/div/div[3]/button[1]').click()
        # Click the button to input email or phone number
        if login.isdigit() is not True:
            driver.find_element(By.XPATH,
                                '//*[@id="HH-React-Root"]/div/div[1]/div/div/div[1]/div/div/div/div/div/div[1]'
                                '/div/div/form/div/div/div[2]/div/label[2]/div').click()
            input_box = driver.find_element(By.XPATH, '/html/body/div[2]/div/div/div[1]/div/div/div[1]'
                                                      '/div/div/div/div/div/div[1]/div/div/form/div/div'
                                                      '/div[3]/div[1]/div/div[2]/div[2]/input')
        else:
            input_box = driver.find_element(By.XPATH,
                                             '/html/body/div[2]/div/div/div[1]/div/div/div[1]/div/div/div/div/div/'
                                             'div[1]/div/div/form/div/div/div[3]/div[1]/div[2]'
                                             '/div/div/div[2]/div[2]/input')

        current_value = input_box.get_attribute("value")
        if len(current_value) == 0:
            input_box.send_keys(login)

        time.sleep(2)
        # Click the button to initiate checking sistem
        driver.find_element(By.XPATH, '//*[@id="HH-React-Root"]/div/div[1]/div/div/div[1]/div/div/div/div/div/div[1]'
                                      '/div/div/form/div/div/div[6]/button[1]').click()
        checking_number = input('Hello! Please enter your code from email or phone: ')
        time.sleep(10)
        driver.find_element(By.XPATH, '/html/body/div[2]/div/div/div[1]/div/div/div[1]/div/div/div/div/div/div[1]'
                                      '/div/div/form/div/div[2]/div/div/div[2]/div[2]/input').send_keys(checking_number)


def save_info(jobs_vacancies):
    with open('jobs.txt', "a") as File:
        for i in jobs_vacancies:
            File.write(f'{i}\n')
        print('Saving jobs is done))')


if __name__ == "__main__":
    test_start_driver = DriverInitiate()

    search_list = ["python"]

    for search_tag in search_list:
        url_search = f"https://kaliningrad.hh.ru/search/vacancy?hhtmFrom=main&hhtmFromLabel=vacancy_search_" \
                     f"line&search_field=name&search_field=company_name&search_field=description&text={search_tag}&" \
                     f"enable_snippets=false&L_save_area=true"
        try:
            test_start_driver.driver_starter(url_search, 1)
        except Exception as s:
            print(f"Я упал на {search_tag} \n{s}")
