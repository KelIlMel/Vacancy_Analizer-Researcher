from Driver_Initiator import DriverInitiate
from bs4 import BeautifulSoup
# from typing import Optional
import re
import traceback as tr
import json
import pandas as pd
import time


class VacancyDataCollector:
    def __init__(self):
        # self.ids_list = ids_list
        self.data_frame = pd.DataFrame(columns={"ID": str,
                                                'company_name': str,
                                                'vacancy_name': str,
                                                'vacancy_payment': int,
                                                'vacancy_payment_time': str,
                                                'required_work_experience': str,
                                                'work_schedule': str,
                                                'work_hours': int,
                                                'work_format': str,
                                                'short_requirements': str,
                                                'full_requirements': str
                                                })

    def driver_circle(self, identifier_list):
        init_driver = DriverInitiate()
        driver = init_driver.init_webdriver(1)
        for el in identifier_list:
            driver.get(f"https://kaliningrad.hh.ru/vacancy/{el}?query=python&hhtmFrom=vacancy_search_list")
            init_driver.scrolldown(driver, 50)
            search_page_html = BeautifulSoup(driver.page_source, "html.parser")
            print(self.get_current_job_info(search_page_html, el))
            time.sleep(3)

        driver.quit()

    def get_current_job_info(self, search_page_html, identifier):

        try:
            content = search_page_html.find("div", {"class": "HH-MainContent HH-Supernova-MainContent"})
            content = content.find('div')
            job_name = content.find('div', {'class': 'vacancy-title'}).find('h1').text

            try:
                job_payment = content.find('div', {'class': 'vacancy-title'}).find_all('div')[-1].text
                vacancy_payment, vacancy_payment_time = self.wallet_exchanger(job_payment)
            except AttributeError:
                job_payment, vacancy_payment, vacancy_payment_time = None, None, None

            job_settlement = content.find('div', {'class': 'magritte-v-spacing-container___mkW1c_2-0-53'})

            required_work_experience = self.html_data_searcher(job_settlement, 'work-experience-text')
            if required_work_experience is not None:
                required_work_experience = required_work_experience.strip('Опыт работы: ')

            work_schedule = self.html_data_searcher(job_settlement, 'work-schedule-by-days-text')
            if work_schedule is not None:
                work_schedule = work_schedule.strip('График: ')

            work_hours = self.html_data_searcher(job_settlement, 'working-hours-text')
            if work_hours is not None:
                work_hours = int(''.join(el if el.isdigit() is True else '' for el in work_hours))

            work_format = self.html_data_searcher(job_settlement, 'work-formats-text')
            if work_format is not None:
                work_format = work_format.replace('\xa0', ' ').strip('Формат работы: ')

            company_name = content.find('span', {'class': 'magritte-text___pbpft_3-0-47 magritte-text_style-primary___'
                                                          'AQ7MW_3-0-47 magritte-text_typography-title-5-semibold___'
                                                          'Y-owC_3-0-47'}).text.replace('\xa0', ' ')

            try:
                full_requirements = content.find('div', {'class': 'g-user-content'}).text
                en = re.compile('[a-zA-Z]+')
                example_disc = full_requirements.replace(' ', '')
                short_requirements = en.findall(example_disc)
            except AttributeError:
                full_requirements = None
                short_requirements = None

            job_full_info = {'ID': identifier,
                             'company_name': company_name,
                             'vacancy_name': job_name,
                             'vacancy_payment': vacancy_payment,
                             'vacancy_payment_time': vacancy_payment_time,
                             'required_work_experience': required_work_experience,
                             'work_schedule': work_schedule,
                             'work_hours': work_hours,
                             'work_format': work_format,
                             'short_requirements': short_requirements,
                             'full_requirements': full_requirements
                             }
            self.data_frame = self.data_frame._append(job_full_info, ignore_index=True)
            return self.data_frame
        except Exception as e:
            print(f'taking info from page went wrong {e} \n {tr.format_exc()}')

    @staticmethod
    def html_data_searcher(place_to_search, required_data_place: str) -> str:
        try:
            required_data = place_to_search.find('p', {'data-qa': f'{required_data_place}'}).text
        except AttributeError:
            try:
                required_data = place_to_search.find('div', {'data-qa': f'{required_data_place}'}).text
            except AttributeError:
                required_data = None
        return required_data

    @staticmethod
    def wallet_exchanger(payment_list: str):
        payment_time_types = ["месяц", "сутки", "час", "смену", "услугу"]
        payment_currency_types = {"₽": "RUR", "$": "USD", "€": "EUR", "¥": "UAH"}
        with open("./settings.json", "r") as cfg:
            data = json.load(cfg)
        rates = data["rates"]

        if payment_list is not None:
            vacancy_payment = ''.join(el for el in payment_list if el.isdigit() is True)
            vacancy_payment_time = ''.join(el for el in payment_time_types if el in payment_list)
            for el in payment_list:
                for key in payment_currency_types:
                    if key == el:
                        if vacancy_payment != '':
                            vacancy_payment = int(int(vacancy_payment) / float(rates[payment_currency_types[key]]))
                        else:
                            vacancy_payment = None
            return vacancy_payment, vacancy_payment_time
        else:
            return None, None


if __name__ == "__main__":
    test_start_driver = VacancyDataCollector()

    search_list = ['122195132', '122019845', '122222992', '109201400', '119334987', '121424507',
                   '122207927', '122024960', '121489939', '121308372', '121807209',
                   '121234057', '121778378', '80736556', '121805328', '122221526',
                   '121994575', '122221501', '122221458', '121288554', '122221383',
                   '122220017', '121803936', '122218275', '107620766', '122224196', '122154153', '122127628', '122127629', '120314795', '122213772', '120238834', '121271415', '122223083', '121028152', '122208077', '122206192', '122204706', '122221379', '122221380', '115878755', '122201525', '122220193', '121484485', '122200570', '121304275', '122199782', '121783208', '120496662', '122197369', '122017759', '118807107', '122223303', '122188977', '122188768', '121998686', '122188011', '122187978', '120308107', '120308106', '120469419', '120469418', '122208720', '121986121', '120680962', '121423136', '122221163', '122006289', '121403092', '122223566', '122177341', '121962143', '122201267', '122140368', '121671168', '119603259', '121797732', '121462302', '120802613', '121129513', '119244063', '122193621', '122193622', '98313774', '120870818']

    try:
        print(test_start_driver.driver_circle(search_list))

    except Exception as s:
        print(f"Я упал на {s} \n {tr.format_exc()}")
