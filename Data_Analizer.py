import re
from typing import Dict, List

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import ast


class DataAnalizer:
    def __init__(self, csv_file_loc: str):
        self.vacancies_data_frame = self.open_csv_file(csv_file_loc)

    @staticmethod
    def open_csv_file(file_name: str) -> pd.DataFrame:
        df = pd.read_csv(f'{file_name}.csv')
        return df

    def find_top_words_from_keys(self, column_name: str) -> pd.Series:
        data_list = self.vacancies_data_frame[column_name].dropna()
        keys_list = data_list.explode().to_list()
        keys_list = [ast.literal_eval(el) for el in keys_list]
        # Create a list of keys for all vacancies
        lst_keys = []
        for keys_elem in keys_list:
            for el in keys_elem:
                if el != "":
                    lst_keys.append(el)

        # Unique keys and their counter
        set_keys = set(lst_keys)
        # Dict: {Key: Count}
        dct_keys = {el: lst_keys.count(el) for el in set_keys}
        # Sorted dict
        srt_keys = dict(sorted(dct_keys.items(), key=lambda x: x[1], reverse=True))
        # Return pandas series
        return pd.Series(srt_keys, name="Keys")

    def analyze_df(self):
        """Load data frame and analyze results

        """
        df = self.vacancies_data_frame
        sns.set()
        # with pd.option_context('display.max_rows', None, 'display.max_columns', None):
        print(df["vacancy_payment"].dropna()[0:7])

        print("\nNumber of vacancies: {}".format(df["ID"].count()))
        print("Describe salary series:")
        print("Min    : %d" % df['vacancy_payment'].min())
        print("Max    : %d" % df['vacancy_payment'].max())
        print("Mean   : %d" % df['vacancy_payment'].mean())
        print("Median : %d" % df['vacancy_payment'].median())

        print("\n[INFO]: Describe salary data frame")
        df[["vacancy_payment"]] = df[["vacancy_payment"]].fillna(0)
        df_stat = df[["vacancy_payment"]].describe().map(np.int32)
        print(df_stat.iloc[list(range(4)) + [-1]])

        # print('\n[INFO]: Average statistics (filter for "From"-"To" parameters):')
        # comb_ft = np.nanmean(df[df["vacancy_payment"]].to_numpy(), axis=1)
        # print("Describe salary series:")
        # print("Min    : %d" % np.min(comb_ft))
        # print("Max    : %d" % np.max(comb_ft))
        # print("Mean   : %d" % np.mean(comb_ft))
        # print("Median : %d" % np.median(comb_ft))

        print("\nMost frequently used words [Keywords]:")
        most_keys = self.find_top_words_from_keys("key_skills")
        print(most_keys[:12])

        print("\nMost frequently used words [Description]:")
        most_words = self.find_top_words_from_keys("short_requirements")
        print(most_words[:12])

        print("\n[INFO]: Plot results. Close figure box to continue...")
        fz = plt.figure("Salary plots", figsize=(12, 8))
        fz.add_subplot(2, 2, 1)
        plt.title("From / To: Boxplot")
        sns.boxplot(data=df[["vacancy_payment"]].dropna() / 1000, width=0.4)
        plt.ylabel("Salary x 1000 [RUB]")
        fz.add_subplot(2, 2, 2)
        plt.title("From / To: Swarmplot")
        sns.swarmplot(data=df[["vacancy_payment"]].dropna() / 1000, size=6)

        fz.add_subplot(2, 2, 3)
        plt.title("From: Distribution ")
        sns.histplot(df["vacancy_payment"].dropna() / 1000, bins=14, color="C0", kde=True)
        plt.grid(True)
        plt.xlabel("Salary x 1000 [RUB]")
        plt.xlim([-50, df["vacancy_payment"].max() / 1000])
        plt.yticks([], [])

        fz.add_subplot(2, 2, 4)
        plt.title("To: Distribution")
        sns.histplot(df["vacancy_payment"].dropna() / 1000, bins=14, color="C1", kde=True)
        plt.grid(True)
        plt.xlim([-50, df["vacancy_payment"].max() / 1000])
        plt.xlabel("Salary x 1000 [RUB]")
        plt.yticks([], [])
        plt.tight_layout()
        plt.show()


if __name__ == "__main__":
    test_start_driver = DataAnalizer('Data_python_vacancy')
    # print(test_start_driver.find_top_words_from_keys('key_skills'))
    # print(test_start_driver.find_top_words_from_keys('short_requirements'))
    test_start_driver.analyze_df()

