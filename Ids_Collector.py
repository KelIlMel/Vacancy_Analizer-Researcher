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


class IdCollector:
    def __init__(self, search_vacancy: str):
        self.search_vacancy = search_vacancy
        self.jobs_vacancies = []
        self.ids_vacancies = []
        self.pages_count = 0

    def get_searchpage_info(self, search_page_html):
        # init_driver = DriverInitiate()
        # driver = init_driver.driver_starter(url, 1)
        # init_driver.scrolldown(driver, 50)
        # search_page_html = BeautifulSoup(driver.page_source, "html.parser")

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
        init_driver = DriverInitiate()
        driver = init_driver.driver_starter(url, 1)
        jobs_vacancies = []
        while True:
            try:
                main_page = driver.current_url
                driver.get(main_page)
                init_driver.scrolldown(driver, 50)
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
        with open(f'{self.search_vacancy}_vacancies_ids_{str(date.today())[5:]}.txt', "a") as File:
            for i in jobs_vacancies:
                File.write(f'{i}\n')
                self.pages_count += 1
            print('Saving jobs is done)) {}'.format(self.pages_count))

    @staticmethod
    def get_id_from_url(url):
        parsed_url = urlparse(url)
        path_parts = parsed_url.path.split('/')

        if path_parts and path_parts[-1]:
            return path_parts[-1]
        else:
            return None


if __name__ == "__main__":
    search_list = "python"
    test_start_driver = IdCollector(search_list)

    url_search = ['https://kaliningrad.hh.ru/search/vacancy?ored_clusters=true&hhtmFrom=vacancy_search_list&hhtmFromLabel=vacancy_search_line&search_field=name&search_field=company_name&search_field=description&work_format=REMOTE&text={}&enable_snippets=false',
                  'https://kaliningrad.hh.ru/search/vacancy?ored_clusters=true&hhtmFrom=vacancy_search_list&hhtmFromLabel=vacancy_search_line&enable_snippets=false&search_field=name&search_field=company_name&search_field=description&work_format=HYBRID&text={}',
                  'https://kaliningrad.hh.ru/search/vacancy?ored_clusters=true&hhtmFrom=vacancy_search_list&hhtmFromLabel=vacancy_search_line&enable_snippets=false&search_field=name&search_field=company_name&search_field=description&work_format=ON_SITE&text={}'
                  ]

    for search_tag in url_search:
        # url_search = f"https://kaliningrad.hh.ru/search/vacancy?hhtmFrom=main&hhtmFromLabel=vacancy_search_" \
        #              f"line&search_field=name&search_field=company_name&search_field=description&text={search_tag}&" \ы
        #              f"enable_snippets=false&L_save_area=true"

        try:
            # print(test_start_driver.get_searchpage_info(url_search))
            test_start_driver.move_to_next_page(search_tag.format(search_list))
        except Exception as s:
            print(f"Я упал на {search_tag} \n{s} \n {tr.format_exc()}")
