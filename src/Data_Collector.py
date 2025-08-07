from Driver_Initiator import DriverInitiate
from bs4 import BeautifulSoup
import re
import traceback as tr
import json
import pandas as pd
from datetime import date
import os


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
        self.csv_file_name = ''
        self.xlsx_file_name = ''

    def driver_circle(self, identifier_list: list):
        """
        A loop that runs a driver and collects information
        from each page of the site in turn

        Parameters
        ----------
        identifier_list : list
            List of vacancies ID.
        """
        driver = self.init_webdriver(2, incognito_mode=True)
        for el in identifier_list:
            try:
                driver.execute_script(
                    f"window.location.href = 'https://kaliningrad.hh.ru/vacancy/{el}?query=python"
                    f"&hhtmFrom=vacancy_search_list';")
                driver.get(f"https://kaliningrad.hh.ru/vacancy/{el}?query=python&hhtmFrom=vacancy_search_list")
                self.scrolldown(driver, 50)
                search_page_html = BeautifulSoup(driver.page_source, "html.parser")
                print(self.get_current_job_info(search_page_html, el))
            except Exception as exception:
                print(f'[MISTAKE] {el} {exception} \n {tr.format_exc()}')
                self.need_registration_list.append(el)

        driver.quit()

    def get_current_job_info(self, search_page_html, identifier: str):
        """
        Func gets page html and takes all info about vacancy
        Parameters
        ----------
        search_page_html :
            HTML of the current page.
        identifier :
            Vacancy ID.
        """
        content = search_page_html.find("div", {"class": "HH-MainContent HH-Supernova-MainContent"})
        content = content.find('div')
        job_name = content.find('div', {'class': 'vacancy-title'}).find('h1').text
        # Extracting a row with salary information
        try:
            job_payment = content.find('div', {'class': 'vacancy-title'}).find_all('div')[-1].text
            vacancy_payment, vacancy_payment_time = self.wallet_exchanger(job_payment)
        except AttributeError:
            job_payment, vacancy_payment, vacancy_payment_time = None, None, None

        job_settlement = content.find('div', {'class': 'magritte-v-spacing-container___mkW1c_2-0-58'})
        if job_settlement is None:
            raise AttributeError(f"Vacancy location info have been changed")

        # Extracting a row with required work experience information
        required_work_experience = self.html_data_searcher(job_settlement, 'work-experience-text')
        if required_work_experience is not None and required_work_experience != '':
            required_work_experience = required_work_experience.split(':')[-1]

        # Extracting a row with work schedule information
        work_schedule = self.html_data_searcher(job_settlement, 'work-schedule-by-days-text')
        if work_schedule is not None and work_schedule != '':
            work_schedule = work_schedule.strip('График: ')

        # Extracting a row with work hours information
        work_hours = self.html_data_searcher(job_settlement, 'working-hours-text')
        if work_hours is not None and any(char.isdigit() for char in work_hours):
            work_hours = max([int(el) for el in filter(lambda text: re.findall(r'\d+', text), work_hours)])

        # Extracting a row with work hours information
        work_format = self.html_data_searcher(job_settlement, 'work-formats-text')
        if work_format is not None and work_format != '':
            work_format = work_format.replace('\xa0', ' ').strip('Формат работы: ')

        # Extracting a row with company name information
        company_name = content.find(
            'span', {'class': 'magritte-text___pbpft_4-1-0 magritte-text_style-primary___AQ7MW_4-1-0 '
                              'magritte-text_typography-title-5-semibold___Y-owC_4-1-0'}
        ).text.replace('\xa0', ' ')

        # Extracting a row with key skills information
        try:
            key_skills = content.find('ul', {'class': 'vacancy-skill-list--JsTYRZ5o6dsoavK7'})\
                .find_all('li', {'data-qa': 'skills-element'})
            key_skills = [el.text for el in key_skills]
        except AttributeError:
            key_skills = None
        # Extracting a row with vacancy description information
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
        """
        Excepts string and redacts info to
        pd elements

        Parameters
        ----------
        payment_info: str
         string with vacancy payment info

        Returns
        -------
        vacancy_payment: int
            money you will receive
        vacancy_payment_time: str
            the period of time for which
            the money will be issued
        """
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
            directory = './src/cache/'
            file_name = f'Data_{vacancy_name}_vacancy_{str(date.today())[5:]}.csv'
            self.csv_file_name = os.path.join(directory, file_name)
            # Create a directory if not exist.
            if not os.path.exists(directory):
                os.makedirs(directory)
            self.data_frame.to_csv(self.csv_file_name, index=False)
            print('Data have been saved in csv')
        except Exception as e:
            print(f'something wnt wrong {e} \n {tr.format_exc()}')
        try:
            directory = './src/personal_data_XL/'
            file_name = f'Data_{vacancy_name}_vacancy_{str(date.today())[5:]}.xlsx'
            # Create a directory if not exist.
            if not os.path.exists(directory):
                os.makedirs(directory)
            self.xlsx_file_name = os.path.join(directory, file_name)
            self.data_frame.to_excel(self.xlsx_file_name, sheet_name='Лист1', index=False)
            print('Data have been saved excel')
        except Exception as e:
            print(f'something wnt wrong {e} \n {tr.format_exc()}')
