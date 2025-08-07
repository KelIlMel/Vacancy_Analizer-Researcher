from Driver_Initiator import DriverInitiate
from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException, WebDriverException
from urllib.parse import urlparse
import traceback as tr
from datetime import date
import time
from pathlib import Path


class IdCollector(DriverInitiate):
    """Class for searching and collecting vacancies ID"""
    def __init__(self, search_vacancy: str):
        self.search_vacancy = search_vacancy
        self.vacancies_ids_file_name = ''
        self.jobs_vacancies = []
        self.ids_vacancies = []
        self.pages_count = 0

    def get_searchpage_info(self, search_page_html):
        """
        Read vacancies links on page and collect ID from https
        Parameters
        ----------
        search_page_html :
            full html page code
        """
        tag = search_page_html.find_all('div', {"class": "magritte-redesign"})
        tag = tag[0]
        tag = tag.find_all("div", {"class": "vacancy-info--ieHKDTkezpEj0Gsx"})
        end_id_list = []
        try:
            for el in tag:
                end_tag = [a["href"] for a in el.find_all('a', href=True)][0]
                end_id_list.append(end_tag)
        except Exception as mistake:
            print(f'went wrong {mistake} \n {tr.format_exc()}')
        try:
            self.save_info([self.get_id_from_url(ids) for ids in end_id_list if self.get_id_from_url(ids)
                            is not None and self.get_id_from_url(ids).isdigit() is True])
        except Exception as mistake:
            print(f'Saving gone wrong {mistake} \n {tr.format_exc()}')

    def move_to_next_page(self, url):
        """
        Creates driver and goes through all pages
        Parameters
        ----------
        url :
            link to search page
        """

        driver = self.init_webdriver(1)
        driver.get(url)
        while True:
            try:
                main_page = driver.current_url
                driver.get(main_page)
                self.scrolldown(driver, 50)
                search_page_html = BeautifulSoup(driver.page_source, "html.parser")
                self.get_searchpage_info(search_page_html)

                driver.execute_script("return arguments[0].scrollIntoView(true);", WebDriverWait(driver, 20).until(
                    ec.element_to_be_clickable((By.XPATH, '/html/body/div[5]/div/div[1]/div[5]/div[1]/div[1]/div/div[3]'
                                                          '/div[2]/div[1]/div/div/main/div[4]/div[2]/nav/'
                                                          'ul/li[11]/div/a'))))
                # old_height = driver.execute_script("return document.body.scrollHeight")
                driver.find_element(By.XPATH, '/html/body/div[5]/div/div[1]/div[5]/div[1]/div[1]/div/div[3]/div[2]/div[1]/div/div/main/div[4]/div[2]/nav/ul/li[11]/div/a').click()
                time.sleep(2)
                # print(f"Navigating to Next Page {old_height}")
            except (TimeoutException, WebDriverException) as e:
                print(f"Last page reached {e} \n {tr.format_exc()}")
                break
        driver.quit()

    def save_info(self, jobs_vacancies):
        cache_dir = Path("./src/cache")
        filepath = cache_dir / f"{self.search_vacancy}_vacancies_ids_{str(date.today())[5:]}.txt"

        cache_dir.mkdir(parents=True, exist_ok=True)
        with open(filepath, "a") as File:
            for i in jobs_vacancies:
                File.write(f'{i}\n')
                self.pages_count += 1
            print('Saving jobs is done)) {}'.format(self.pages_count))
        self.vacancies_ids_file_name = filepath

    @staticmethod
    def get_id_from_url(url):
        parsed_url = urlparse(url)
        path_parts = parsed_url.path.split('/')

        if path_parts and path_parts[-1]:
            return path_parts[-1]
        else:
            return None
