import pandas as pd
import os
from os import listdir
from os.path import isfile, join
from fuzzywuzzy import fuzz
from control_panel import vars
import re
import numpy as np
import researchpy as rp
import scipy.stats as stats
from scipy.stats import ttest_ind
import datetime
import time
from multiprocessing import Queue, Process
import multiprocessing

SAMPLE_SIZE = 100
DB_PATH = 'db/'
CAT_PATH = 'cat/catall.xlsx'
OUTPUT_PATH = 'multi_output/'

def load_db(path:str):
    start_time = datetime.datetime.utcnow()
    print(f'load_db_start:{start_time}')
    output_db = []
    file_lst = [f for f in listdir(path) if isfile(join(path, f))]
    for f in file_lst:
        db = pd.read_excel(join(path, f), sheet_name='db')
        output_db.append(db)
    end_time = datetime.datetime.utcnow()
    duration = (end_time - start_time)
    print(f'load_db_end:{end_time}|duration:{duration}')
    return output_db

def load_cats(path:str):
    start_time = datetime.datetime.utcnow()
    print(f'load_cats_start:{start_time}')
    
    all_cats = pd.read_excel(path, sheet_name='cats')
    end_time = datetime.datetime.utcnow()
    duration = (end_time - start_time)
    print(f'load_cats_end:{end_time}|duration:{duration}')
    return all_cats

def shuffle_cats(cat_all:pd.DataFrame, packet_ucats:dict):
    start_time = datetime.datetime.utcnow()
    # print(f'shuffle_cats_start:{start_time}')
    ucats = packet_ucats['ucats']
    name_table = pd.DataFrame(columns=ucats)
    select_lvl = packet_ucats['select_lvl']
    for cat in ucats:
        temp_cat = cat_all[cat_all[select_lvl] == cat]
        shuff_cat = temp_cat[['item_name', select_lvl]]
        sample_cat = None
        try:
            sample_cat = shuff_cat.sample(n=SAMPLE_SIZE)
        except:
            sample_cat = shuff_cat.sample(frac=1)
        column_cat = pd.DataFrame(data=sample_cat['item_name'].values, columns=[cat])
        name_table[cat]= column_cat
    end_time = datetime.datetime.utcnow()
    duration = (end_time - start_time)
    # print(f'shuffle_cats_end:{end_time}|duration:{duration}')
    
    return name_table

def read_db(db:pd.DataFrame, cat_all, idx):
    db['cat1'] = ''
    db['cat2'] = ''
    db['cat3'] = ''
    db['cat4'] = ''
    columns = ['주문일자', '주문번호', '국가', '상품명', '수량', '상품가', '옵션 1', '옵션 2','cat1', 'cat2', 'cat3', 'cat4']
    output = pd.DataFrame(columns=columns)
    cpu_count = multiprocessing.cpu_count()
    print('cpu_count:', cpu_count)
    for i in range(0, len(db), cpu_count):
        rows = db.iloc[i:i+cpu_count]
        print('rows:', rows)
        to_append = pd.DataFrame(columns=columns)
        queue = Queue()
        procs = []
        res = []
        for j in range(0, len(rows)):
            row = rows.iloc[j]
            p  = multi_tosses(queue, row, cat_all)
            procs.append(p)

        for p in procs:
            print('p start')
            p.start()
            
        for p in procs:
            r = queue.get()
            res.append(r)
            print('r:', r)
            
        for p in procs:     
            print('p join')
            p.join()
        
        for r in res:
            to_append = pd.concat([to_append, r], ignore_index=True)
                
        output = pd.concat([output, to_append], ignore_index=True)
    
    return output

def multi_tosses(queue:Queue, row, cat_all):
    try:
        p = Process(target=return_all_cats, args=(queue, row, cat_all))
        return p
    except:
        return p

def return_cat(item_name:str, lvl, cats:pd.DataFrame, pre_cat):
    try:
        max_cat = ''
        max_ratio = 0
        max_p_val = 1
        print('return_cat/lvl, pre_cat', lvl, pre_cat)
        select_cat_col = get_unique_cats(cats, lvl, pre_cat)
        unique_cats = select_cat_col['ucats']
        num_unique_cats = len(unique_cats)
        m_ratio_table = pd.DataFrame(data=np.zeros(shape=(num_unique_cats, 1)), columns=['m_ratio'], index=unique_cats)
        ratio_table = pd.DataFrame(columns=unique_cats)
        good_perc = (len(cats) / len(unique_cats))
        
        while max_p_val >= 0.05 and len(ratio_table) <= good_perc:
            p_val_lst = np.array([])
            name_table = shuffle_cats(cats, packet_ucats=select_cat_col)
            concat_ratio_table = pd.DataFrame(data=np.zeros(shape=(SAMPLE_SIZE, num_unique_cats)), columns=unique_cats)
            for i in range(0, len(name_table)):
                for c in unique_cats:
                    cell = str(name_table.loc[i,c])
                    ratio = return_ratio(item_name, cell)
                    concat_ratio_table.loc[i,c] = ratio
            ratio_table = pd.concat([ratio_table, concat_ratio_table], ignore_index=True)

            for cat in unique_cats:
                m_ratio_table.loc[cat, 'm_ratio'] = ratio_table[cat].mean()
            
            max_cat = m_ratio_table['m_ratio'].idxmax()
            max_ratio = m_ratio_table['m_ratio'].max()
            sample_max = ratio_table[max_cat].to_numpy(dtype=float)
            rest_cat = np.delete(unique_cats, np.where(unique_cats == max_cat))

            for cat in rest_cat:
                sample_compar = ratio_table[cat].to_numpy(dtype=float)
                t_stat, p_value = ttest_ind(sample_max, sample_compar)
                p_val_lst = np.append(p_val_lst, p_value)
            max_p_val = p_val_lst.max()

        if max_ratio < 9:
            max_cat = '미분류'
        else:
            if max_p_val >= 0.1:
                max_cat = '미분류'
    except:
        max_cat = '미분류'

    return max_cat

def return_all_cats(queue:Queue, row:pd.Series, cats_all:pd.DataFrame):
    print('row being proced:', row)
    start_time = datetime.datetime.utcnow()
    print(f'return_all_cats:{start_time}')
    cols= list(row.index)
    toss = pd.DataFrame(data=[list(row.values)], columns=cols)
    keys = ['cat1', 'cat2', 'cat3', 'cat4']
    pre_cat = ''
    for i in range(0, len(keys)):
        key = keys[i]
        lvl = i + 1
        assign_cat = ''
        if pre_cat != '미분류':
            assign_cat = return_cat(row['상품명'], lvl, cats_all, pre_cat)
            pre_cat = assign_cat
        toss.loc[0, key] = assign_cat
    end_time = datetime.datetime.utcnow()
    duration = (end_time - start_time)
    print(f'return_all_cats:{end_time}|duration:{duration}')
    queue.put(toss)

def return_ratio(item_name, compare_name):
    item_name = sanitize_name(item_name, regex_list=vars.REGEX_MATCHES)
    token_ratio = fuzz.token_set_ratio(item_name, compare_name)
    normal_ratio = fuzz.ratio(item_name, compare_name)
    partial_ratio = fuzz.partial_ratio(item_name, compare_name)
    ratio = (token_ratio + normal_ratio + partial_ratio) / 3

    return ratio
    
def sanitize_name(item_name, regex_list=vars.REGEX_MATCHES):
    try:
        for r in regex_list:
            item_name = re.sub(r, '', item_name)
        return item_name
    except:
        return item_name

def get_unique_cats(cat_all:pd.DataFrame, lvl, pre_cat:str):
    prfx = 'cat'
    pre_lvl = str(int(lvl) - 1)
    select_lvl = prfx+str(lvl)
    if pre_lvl == '0':
        ucats = cat_all[select_lvl].unique()
    else:
        select_pre_lvl = prfx+pre_lvl
        sub_cat = cat_all[cat_all[select_pre_lvl] == pre_cat]
        ucats = sub_cat[select_lvl].unique()
    
    packet_ucats ={
        'ucats': ucats,
        'select_lvl': select_lvl
    }

    return packet_ucats

def comb_all(path:str):
    file_lst = [f for f in listdir(path) if isfile(join(path, f))]
    comb_all_file_name = 'multi_output/all_wrangled.xlsx'
    comb_db = pd.DataFrame()
    for f in file_lst:
        full_path = join(path, f)
        db = pd.read_excel(full_path, sheet_name='db')
        comb_db = pd.concat([comb_db, db], ignore_index=True)
    
    comb_db.to_excel(comb_all_file_name, engine='openpyxl', sheet_name='db', index=False)
def comb_input():
    file_lst = [f for f in listdir('db') if isfile(join('db', f))]
    comb_all_input = 'db/input_all.xlsx'
    comb = pd.DataFrame()
    for f in file_lst:
        full_path = join('db', f)
        db = pd.read_excel(full_path, sheet_name='db', header=0)
        comb = pd.concat([comb, db], ignore_index=True)
    comb.to_excel(comb_all_input, engine='openpyxl', sheet_name='db', index=False)


if __name__=="__main__":
    cat_all = load_cats(CAT_PATH)
    dball = load_db(DB_PATH)
    toexcel = []
    for i in range(0,len(dball)):
        db = dball[i]
        output = read_db(db, cat_all, i)
        full_output_path = join(OUTPUT_PATH, f'output_{i}.xlsx')
        output.to_excel(full_output_path, sheet_name='db', index=False)

    # for j in range(0, len(toexcel)):
    #     excel = toexcel[j]
    #     full_output_path = join(OUTPUT_PATH, f'output_{j}.xlsx')
    #     excel.to_excel(full_output_path, sheet_name='db', index=False)

    comb_all(OUTPUT_PATH)
    # comb_input()