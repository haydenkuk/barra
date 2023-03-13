import pandas as pd
import matplotlib.pyplot as plt
import re
import numpy as np
import matplotlib as mpl
from tabulate import tabulate
import os, random
from os import listdir
from os.path import isfile, join
import seaborn as sns
import tkinter as tk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.ticker import FuncFormatter
import traceback
from tkinter import filedialog
import openpyxl
import xlrd
from datetime import datetime

mpl.rcParams['font.family'] = 'Malgun Gothic'
mpl.rcParams['font.size'] = 7
mpl.rcParams['ytick.major.pad'] = '8'
pd.set_option('display.float_format', lambda x: '%.f' % x)
sns.set_style('darkgrid')
sns.set(font='Malgun Gothic')

PIVOT_HEADERS = {
    'count': '빈도',
    'mean': '평균',
    'std': '표준편차',
    'min': '최소',
    'max': '최대',
    'sum': '합계',
}

CAT_NAMES = {
    'cat1': '대분류',
    'cat2': '중분류',
    'cat3': '소분류',
    'cat4': '세분류',
}

class Analyst:
    def __init__(self) -> None:
        self.path_db = 'db/db.xlsx'
        self.read_data()
        pd.to_datetime(self.db['주문일자'])
        self.extract_dates()
    
    def read_data(self):
        file_path = filedialog.askopenfilename()
        self.db = pd.read_excel(file_path, header=0, sheet_name='db')
    
    def extract_dates(self):
        year = sorted(list(self.db['year'].unique()))
        month = sorted(list(self.db['month'].unique()))
        day = sorted(list(self.db['day'].unique()))

        self.datetimes = {
            'year': year,
            'month': month,
            'day': day
        }

        print(year)
        print(month)
        print(day)

    def plot_analytics(self, canvas:tk.Canvas, packet:dict, row_idx:int, col_idx:int) -> pd.DataFrame:
        pck = self.get_sub_db(packet)
        if len(pck['data']) > 0 or len(pck['data']) != None:
            try:
                print(pck['data'], len(pck['data']))
                fig, axes = plt.subplot_mosaic("AABB;DDDD;EFGH", width_ratios=[1,1,1,1], height_ratios=[1,1,1], figsize=(9,9), constrained_layout=True)
                figure_canvas = FigureCanvasTkAgg(fig, master=canvas)
                self.graph_pie(pck, axes['A'], packet)
                self.graph_by_country(pck, axes['B'])
                self.graph_stacked(pck, axes['D'])
                self.table_keywords(pck, [axes['E'], axes['F'], axes['G'], axes['H']])
                plt.tight_layout()
                figure_canvas.draw()
                figure_canvas.get_tk_widget().grid(row=row_idx, column=col_idx)
                return pck['data']
            except:
                print(traceback.format_exc())
                print('empty df')
                pass
        else:
            print('empty df')
            pass

    def test_plot(self, canvas:tk.Canvas):
        packet = {
            'cat1': '스포츠/레저',
            'cat2': '골프',
            'cat3': '',
            'cat4': '',
            'keywords': '',
        }
        packet = self.get_sub_db(packet)
        
        if len(packet['data']) > 0 or len(packet['data']) != None:
            print(packet['data'], packet['stop'])
            fig, axes = plt.subplot_mosaic("AABB;DDDD;EFGH", width_ratios=[1,1,1,1], height_ratios=[1,1,1], figsize=(7,7), constrained_layout=True)
            figure_canvas = FigureCanvasTkAgg(fig, master=canvas)
            self.graph_pie(packet, axes['A'])
            self.graph_by_country(packet, axes['B'])
            self.graph_stacked(packet, axes['D'])
            self.table_keywords(packet, [axes['E'], axes['F'], axes['G'], axes['H']])
            plt.tight_layout()
            figure_canvas.draw()
            figure_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, side=tk.TOP)
        else:
            print('empty')

    def get_sample(self):
        self.db.sample(frac=0.1, replace=True, random_state=1).to_excel('test_data.xlsx', index=False, sheet_name='db')
    
    def multiply(self):
        for index, row in self.db.iterrows():
            self.db.loc[index, '지불총액'] = int(row['수량']) * int(row['상품가'])
            print(self.db.iloc[index])
        self.db.to_excel('container20230220.xlsx', index=False, sheet_name='db')

    def get_random_color() -> list:
        r = random.randint(0, 1)
        g = random.randint(0, 1)
        b = random.randint(0, 1)
        
        return [r,g,b]

    def plot_selected(self, packets:list):
        spreadsheet_data = pd.DataFrame()
        for packet in packets:
            pck = self.get_sub_db(packet)
            spreadsheet_data = pd.concat([spreadsheet_data, pck['data']], ignore_index=True)

    def get_sub_db(self, input:dict) -> dict:
        stop_level = self.select_filter_level(input)
        sub_db = self.db
        for i in range(1, stop_level):
            cat_key = f'cat{i}'
            sub_db = sub_db[sub_db[cat_key] == input[cat_key]]
        keywords = str(input['keywords']).replace("['", '').replace("']", '').replace(r'\s', '').replace("'", '')
        keywords = keywords.split(',')
        if len(keywords) > 0:
            for i in range(0, len(keywords)):
                keywords[i].strip()
        print(f'keywords after split:{keywords}')
        keywords = list(filter(None, keywords))
        print(f'keywords:{keywords}, {len(keywords)}')
        output_arr = []

        empty_dates = 0
        start_date = None
        end_date = None
        start_vars = []
        end_vars = []
        packet_start_date = input['start']
        packet_end_date = input['end']

        for k in packet_start_date.keys():
            if (packet_end_date[k] == '' or packet_end_date [k] == None) and (packet_start_date[k] == '' or packet_start_date[k] == None):
                empty_dates = 1
                break
            else:
                start_vars.append(int(packet_start_date[k]))
                end_vars.append(int(packet_end_date[k]))
        
        if empty_dates == 0:
            start_date = datetime(start_vars[0], start_vars[1], start_vars[2])
            end_date = datetime(end_vars[0], end_vars[1], end_vars[2])
            sub_db = sub_db.loc[(sub_db['주문일자'] >= start_date) & (sub_db['주문일자'] <= end_date)]
            print(start_date, end_date)
            print(sub_db)
                    
        try:
            if len(keywords) > 0:
                print('len(keywords) > 0')
                for index, row in sub_db.iterrows():
                    item_name = row['item_name']
                    keyword_score = 0
                    for kw in keywords:
                        if kw.strip() in item_name:
                            keyword_score += 1
                    if len(keywords) == keyword_score:
                        output_arr.append(row.values)
                output_db = pd.DataFrame(data=output_arr, columns=list(sub_db.columns))
                level_data = {
                    'stop': f'cat{stop_level}',
                    'data': output_db
                }
                print(level_data)
                return level_data
            print('len(keywords) == 0')
            level_data = {
            'stop': f'cat{stop_level}',
            'data': sub_db
            }
            print(level_data)
            return level_data
        except:
            print(traceback.format_exc())
            level_data = {
                'stop': f'cat{stop_level}',
                'data': sub_db
            }
            print(level_data)

            return level_data

    def graph_by_country(self, level_data:dict, ax:plt.Axes):
        data = level_data['data']
        val = '지불총액'
        pivot = pd.pivot_table(data, values=val, columns=['국가'], fill_value=0, aggfunc={
            val: np.sum
        })
        print(pivot)
        wedges, texts, autotexts = ax.pie(pivot.loc[val, :], labels=list(pivot.columns),
        explode=[0.01 + (i*0.02) for i in range(0, len(pivot.columns))],
        shadow=True, autopct=lambda pct: self.func(pct), startangle=180)
        ax.set_title(f'국가별 백분율')
        threshold = 5
        for label, pct_label in zip(texts, autotexts):
            pct_value = pct_label.get_text().rstrip('%')
            if float(pct_value) < threshold:
                label.set_text('')
                pct_label.set_text('')

    def graph_pie(self, level_data:dict, ax:plt.Axes, packet:dict):
        level = level_data['stop']
        data = level_data['data']
        val = '지불총액'
        pivot = pd.pivot_table(data, values=val, columns=[level], fill_value=0, aggfunc={
            val: np.sum
        })
        print(pivot)
        wedges, texts, autotexts = ax.pie(pivot.loc[val, :], labels=list(pivot.columns),
        explode=[0.01 + (i*0.02) for i in range(0, len(pivot.columns))],
        shadow=True, autopct=lambda pct: self.func(pct), startangle=180)
        title_string = ''
        keys = ['cat1', 'cat2', 'cat3', 'cat4']
        for key in keys:
            val = packet[key]
            if val != '' and val != None:
                title_string = title_string + packet[key] + ' > '
        title_string = title_string + '\n' + f'{CAT_NAMES[level]}별 백분율'
        ax.set_title(title_string)
        threshold = 5
        for label, pct_label in zip(texts, autotexts):
            pct_value = pct_label.get_text().rstrip('%')
            if float(pct_value) < threshold:
                label.set_text('')
                pct_label.set_text('')

    def graph_stacked(self, level_data:dict, ax:plt.Axes):
        level = level_data['stop']
        data = level_data['data']
        val = '지불총액'
        months = data['month'].unique()
        pivot = pd.pivot_table(data, values=val, columns=[level], index=['month'], fill_value=0, aggfunc={
            val: np.sum
        })
        
        pivot.plot.bar(stacked=True, ax=ax,)
        ax.set_xticklabels(months, rotation=0)
        ax.legend(pivot.columns, loc='best',fontsize=8)
        ax.get_yaxis().set_major_formatter(
            FuncFormatter(lambda x, p: format(int(x), ','))
        )
        ax.set_ylabel('매출총액', size=10)
        ax.set_xlabel('월', size=10)

    def table_keywords(self, level_data:dict, tables:list):
        db_to_plot = level_data['data']
        df_words = pd.DataFrame(columns=['keyword'])
        for index, row in db_to_plot.iterrows():
            item_name = pd.DataFrame(data=str(row['상품명']).split(' '), columns=['keyword'])
            df_words = pd.concat([df_words, item_name], ignore_index=True)
        unique_words = df_words['keyword'].value_counts()
        step = 10
        num_tables = 4
        unique_words = unique_words.iloc[0:step*num_tables]
        sub_words =[pd.DataFrame(unique_words.iloc[i:i+step]) for i in range(0, len(unique_words), step)]
        for i in range(0, len(tables)):
            table = tables[i]
            sub = sub_words[i]
            plot_table =table.table(rowLabels=sub.index, cellText=sub.values, colLabels=sub.columns, loc='center')
            table.axis('off')
            table.set_anchor('N')
            plot_table.auto_set_font_size(False)
            plot_table.set_fontsize(8)

    def select_filter_level(self, input:dict):
        stoppers = [None, 'nan', '', 0]
        keys = ['cat1', 'cat2', 'cat3', 'cat4']
        stop_level = 4
        for i in range(0, len(keys)):
            key = keys[i]
            if input[key] in stoppers:
                stop_level = i+1
                break
        print(f'stop_level:{stop_level}')
        return stop_level

    def func(self, pct):
        return '{:1.1f}%'.format(pct)
    
    def plot_comprehensive(self, canvas:tk.Canvas):
        describe_tables = pd.DataFrame()
        unique_cat1 = list(self.db['cat1'].unique())
        for cat in unique_cat1:
            sub_df = self.db[self.db['cat1'] == cat]
            describer = sub_df[['상품가']].describe().rename(columns={'상품가': f'{cat}'})
            describer.loc['sum', cat] = sub_df['상품가'].sum()
            describe_tables = pd.concat([describe_tables, describer], axis=1)
        show_vals = {'sum': '매출총액', 'count': '수량'}

        figheight = 10
        figwidth = 14
        
        fig, ax = plt.subplots(2,2, figsize=(figheight, figwidth))
        figure_canvas = FigureCanvasTkAgg(fig, master=canvas)

        row_idx = 0
        col_idx = 0

        for v in show_vals.keys():
            wedges, texts, autotexts = ax[row_idx, col_idx].pie(describe_tables.loc[v, :], 
                                    labels=list(describe_tables.columns), 
                                    explode=[0.01 + (i* 0.02) for i in range(0, len(describe_tables.columns))], 
                                    shadow=True,
                                    autopct=lambda pct: self.func(pct),
                                    startangle=180, textprops={'fontsize': 10})
            ax[row_idx, col_idx].set_title(f'전체 분류별 {show_vals[v]} 백분율 ')

            threshold = 5
            for label, pct_label in zip(texts, autotexts):
                pct_value = pct_label.get_text().rstrip('%')
                
                if float(pct_value) < threshold:
                    label.set_text('')
                    pct_label.set_text('')
                    
            col_idx += 1

        row_idx += 1
        col_idx = 0

        describe_tables_exc = describe_tables.drop(['미분류'], axis=1)
        for v in show_vals.keys():
            wedges, texts, autotexts = ax[row_idx, col_idx].pie(describe_tables_exc.loc[v, :], 
                                    labels=list(describe_tables_exc.columns), 
                                    explode=[0.01 + (i* 0.02) for i in range(0, len(describe_tables_exc.columns))], 
                                    shadow=True,
                                    autopct=lambda pct: self.func(pct),
                                    startangle=180, textprops={'fontsize': 10})
            ax[row_idx, col_idx].set_title(f'"미분류" 제외 전체 분류별 {show_vals[v]} 백분율 ')

            threshold = 5
            for label, pct_label in zip(texts, autotexts):
                pct_value = pct_label.get_text().rstrip('%')
                
                if float(pct_value) < threshold:
                    label.set_text('')
                    pct_label.set_text('')
            col_idx += 1

        pivot_all_by_month = pd.pivot_table(self.db, values='지불총액', columns = ['cat1'], index=['month'], fill_value=0, aggfunc={
            '지불총액': np.sum,
        }, margins=True, margins_name='Total')
        pivot_all_by_month
        
        figure_canvas.draw()
        figure_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, side=tk.TOP)

if __name__=="__main__":
    test = Analyst()
    