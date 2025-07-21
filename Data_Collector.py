from Driver_Initiator import DriverInitiate
from bs4 import BeautifulSoup
# from typing import Optional, Dict
import re
import traceback as tr
import json
import pandas as pd
# import time
# import pyarrow as pa
# import pyarrow.parquet as pq


class VacancyDataCollector(DriverInitiate):
    def __init__(self):
        self.need_registration_list = []
        self.data_frame = pd.DataFrame(columns={"ID": str,
                                                'company_name': str,
                                                'vacancy_name': str,
                                                'vacancy_payment': int,
                                                'vacancy_payment_time': str,
                                                'required_work_experience': str,
                                                'work_schedule': str,
                                                'work_hours': int,
                                                'work_format': str,
                                                'key_skills': list,
                                                'short_requirements': list,
                                                'vacancy_description': str
                                                })

    def driver_circle(self, identifier_list):
        driver = self.init_webdriver(1, incognito_mode=True)
        # self.registration_starter(driver, '9114782641')
        for el in identifier_list:
            try:
                driver.execute_script(
                    f"window.location.href = 'https://kaliningrad.hh.ru/vacancy/{el}?query=python&hhtmFrom=vacancy_search_list';")
                driver.get(f"https://kaliningrad.hh.ru/vacancy/{el}?query=python&hhtmFrom=vacancy_search_list")
                self.scrolldown(driver, 50)
                search_page_html = BeautifulSoup(driver.page_source, "html.parser")
                print(self.get_current_job_info(search_page_html, el))
            except Exception as exception:
                print(f'[MISTAKE] {el} {exception} \n {tr.format_exc()}')
                self.need_registration_list.append(el)

        driver.quit()

    def get_current_job_info(self, search_page_html, identifier):
        content = search_page_html.find("div", {"class": "HH-MainContent HH-Supernova-MainContent"})
        content = content.find('div')
        job_name = content.find('div', {'class': 'vacancy-title'}).find('h1').text

        try:
            job_payment = content.find('div', {'class': 'vacancy-title'}).find_all('div')[-1].text
            vacancy_payment, vacancy_payment_time = self.wallet_exchanger(job_payment)
        except AttributeError:
            job_payment, vacancy_payment, vacancy_payment_time = None, None, None

        job_settlement = content.find('div', {'class': 'magritte-v-spacing-container___mkW1c_2-0-57'})
        if job_settlement is None:
            raise AttributeError(f"Vacancy location info have been changed")

        required_work_experience = self.html_data_searcher(job_settlement, 'work-experience-text')
        if required_work_experience is not None and required_work_experience != '':
            required_work_experience = required_work_experience.split(':')[-1]

        work_schedule = self.html_data_searcher(job_settlement, 'work-schedule-by-days-text')
        if work_schedule is not None and work_schedule != '':
            work_schedule = work_schedule.strip('График: ')

        work_hours = self.html_data_searcher(job_settlement, 'working-hours-text')
        if work_hours is not None and any(char.isdigit() for char in work_hours):
            work_hours = max([int(el) for el in filter(lambda text: re.findall(r'\d+', text), work_hours)])

        work_format = self.html_data_searcher(job_settlement, 'work-formats-text')
        if work_format is not None and work_format != '':
            work_format = work_format.replace('\xa0', ' ').strip('Формат работы: ')

        company_name = content.find('span', {'class': 'magritte-text___pbpft_4-0-0 magritte-text_style-'
                                                      'primary___AQ7MW_4-0-0 magritte-text_typography-title-5-semibold'
                                                      '___Y-owC_4-0-0'}).text.replace('\xa0', ' ')

        try:
            key_skills = content.find('ul', {'class': 'vacancy-skill-list--JsTYRZ5o6dsoavK7'})\
                .find_all('li', {'data-qa': 'skills-element'})
            key_skills = [el.text for el in key_skills]
        except AttributeError:
            key_skills = None
        try:
            vacancy_description = content.find('div', {'class': 'vacancy-branded-user-content'}).text
            eng_words = re.compile('[a-zA-Z]+')
            short_requirements = [el for el in set(eng_words.findall(vacancy_description.replace(' ', ''))) if
                                  len(el) >= 2]
        except AttributeError:
            try:
                vacancy_description = content.find('div', {'class': 'g-user-content'}).text
                eng_words = re.compile('[a-zA-Z]+')
                short_requirements = [el for el in set(eng_words.findall(vacancy_description.replace(' ', ''))) if
                                      len(el) >= 2]
            except AttributeError:
                vacancy_description = None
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
                         'key_skills': key_skills,
                         'short_requirements': short_requirements,
                         'vacancy_description': vacancy_description
                         }

        self.data_frame = self.data_frame._append(job_full_info, ignore_index=True)
        return job_full_info, self.data_frame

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
    def wallet_exchanger(payment_info: str):
        payment_time_types = ["месяц", "сутки", "час", "смену", "услугу"]
        payment_currency_types = {"₽": "RUR", "$": "USD", "€": "EUR", "¥": "UAH"}
        with open("./settings.json", "r") as cfg:
            data = json.load(cfg)
        rates = data["rates"]
        nums = re.compile('[0-9]+')

        if payment_info is not None and payment_info != '':
            vacancy_payment = payment_info.replace('\xa0', '')
            vacancy_payment = min([int(el) for el in nums.findall(vacancy_payment)])
            vacancy_payment_time = ''.join(el for el in payment_time_types if el in payment_info)

            for el in payment_info:
                for key in payment_currency_types:
                    if key == el:
                        if vacancy_payment != '':
                            vacancy_payment = int(vacancy_payment / float(rates[payment_currency_types[key]]))
                        else:
                            vacancy_payment = None
            return vacancy_payment, vacancy_payment_time
        else:
            return None, None

    def save_pq_file(self, vacancy_name: str):
        try:
            self.data_frame.to_csv(f'Data_{vacancy_name}_vacancy.csv')
            print('Data have been saved in csv')
        except Exception as e:
            print(f'something wnt wrong {e} \n {tr.format_exc()}')
        try:
            self.data_frame.to_excel(f'Data_{vacancy_name}_vacancy.xlsx', sheet_name='Лист1', index=False)
            print('Data have been saved excel')
        except Exception as e:
            print(f'something wnt wrong {e} \n {tr.format_exc()}')


if __name__ == "__main__":
    test_start_driver = VacancyDataCollector()
    with open('jobs.txt', 'r') as file:
        jobs = file.read()
        vacancy_list = jobs.split('\n')

    search_list = ['122195132', '122019845', '122222992', '109201400', '119334987', '121424507',
                   '122207927', '122024960', '121489939', '121308372', '121807209']
    testing = ['121933393']
    try:
        print(test_start_driver.driver_circle(vacancy_list))
    finally:
        test_start_driver.save_pq_file('python')
        with open('registration.txt', 'w') as file:
            file.write('\n'.join(ids for ids in test_start_driver.need_registration_list))

    # try:
    #     print(test_start_driver.driver_circle(testing))
    #     # test_start_driver.save_pq_file('python')
    #
    # except Exception as s:
    #     print(f"Я упал на {s} \n {tr.format_exc()}")
