from src.Ids_Collector import IdCollector
from src.Data_Collector import VacancyDataCollector
from src.exchange import Exchanger
from src.Data_Analizer import DataAnalyzer
from src.Automatic_Response_to_Vacancy import AutomaticResponse
import traceback as tr
import json


class VacancyResearcher:
    """Main class for searching vacancies and analyze them."""

    def __init__(self, vacancy_name: str, config_path: str):
        self.vacancy_name = vacancy_name
        self.vacancies_ids_file_name = ''
        self.config_path = config_path

        self.id_collector = IdCollector(vacancy_name.replace('+', '_'))
        self.vacancy_info_collector = VacancyDataCollector()
        self.exchanger = Exchanger(config_path)
        self.analyzer = DataAnalyzer()

        self.auto_response = AutomaticResponse(vacancy_name)

    def initiate_id_collector(self):
        url_search = [f'https://kaliningrad.hh.ru/search/vacancy?text={self.vacancy_name}&from=suggest_post&'
                      f'salary=&ored_clusters=true&experience=between1And3&hhtmFrom=vacancy_search_list&hhtmFrom'
                      f'Label=vacancy_search_line',
                      f'https://kaliningrad.hh.ru/search/vacancy?from=suggest_post&ored_clusters=true&hhtmFrom=vacancy_'
                      f'search_list&hhtmFromLabel=vacancy_search_line&experience=noExperience&search_field=name&search_'
                      f'field=company_name&search_field=description&text={self.vacancy_name}&enable_snippets=false']
        for links in url_search:
            try:
                self.id_collector.move_to_next_page(links)
                print(self.id_collector.vacancies_ids_file_name)
            except Exception as s:
                print(f"Searching vacancy ID went wrong \n{s} \n {tr.format_exc()}")

        self.vacancies_ids_file_name = self.id_collector.vacancies_ids_file_name
        self.refresh_settings('IDs', self.id_collector.vacancies_ids_file_name)

    def refresh_wallet_exchange(self):
        _default = {"RUB": None, "USD": None, "EUR": None, "UAH": None}
        self.exchanger.update_exchange_rates(_default)
        self.exchanger.save_rates(_default)
        print('Mallet currency have been updated')

    def initiate_vacancy_info_collector(self):
        with open(self.config_path, "r") as cfg:
            data = json.load(cfg)

        self.vacancies_ids_file_name = data["IDs"]

        with open(self.vacancies_ids_file_name, 'r') as file:
            jobs = file.read()
            vacancy_list = jobs.split('\n')

        try:
            print(self.vacancy_info_collector.driver_circle(vacancy_list))
        finally:
            self.vacancy_info_collector.save_pq_file(self.vacancy_name.replace('+', '_'))
            self.refresh_settings('Vacancy_info_XLSX', self.vacancy_info_collector.xlsx_file_name)
            self.refresh_settings('Vacancy_info_CSV', self.vacancy_info_collector.csv_file_name)
            with open('./src/cache/Blocked_IDs.txt', 'w') as file:
                file.write('\n'.join(ids for ids in self.vacancy_info_collector.need_registration_list))
            self.refresh_settings('Blocked_IDs', './src/cache/Blocked_IDs.txt')
            print('!!!!!ALL DATA have been saved!!!!!')

    def initiate_data_analyze(self):
        with open(self.config_path, "r") as cfg:
            data = json.load(cfg)

        csv_file_name = data['Vacancy_info_CSV']
        
        self.analyzer.open_csv_file(csv_file_name)
        self.analyzer.analyze_df()

    def refresh_settings(self, json_loc: str, input_info: str):
        with open(self.config_path, "r") as cfg:
            data = json.load(cfg)

        data[json_loc] = input_info.replace('/', '\\')

        with open(self.config_path, "w") as cfg:
            json.dump(data, cfg, indent=2)

    def automatic_response(self):
        try:
            self.auto_response.driver_response_circle()
        except Exception as exception:
            print(f'[MISTAKE]{exception} \n ................ \n {tr.format_exc()}')
        finally:
            print(self.auto_response.applied_vacancies)
            print(f'\n\tYou have been applied on: {len(self.auto_response.applied_vacancies)} vacancies')


if __name__ == "__main__":
    # vacancy_search = input('\n\tPlease enter the title of the vacancy you want to apply for '
    #                        '\n\t(only English words are allowed): ')
    # vacancy_search = '+'.join(vacancy_search.split(' '))
    vacancy_search = 'Python+developer'
    vacancy_researcher = VacancyResearcher(vacancy_search, "./settings.json")
    # vacancy_researcher.initiate_id_collector()
    vacancy_researcher.initiate_vacancy_info_collector()
