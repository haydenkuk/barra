# -*- coding: utf-8 -*-
from master.stat_calc import Stats
import pandas as pd
from control_panel import vars
import re
from multiprocessing import Pool, Queue, Process
import multiprocessing

def tester():
    stats = Stats()
    path_cat = 'cat/Naver_Categories.xlsx'
    stats.sanitize_category_db(path=path_cat, idx_header=0, sheet_name='Sheet1')

def open_cat():
    df = pd.read_excel('catall.xlsx', sheet_name = 'cats', header=0)
    return df

def subdiv_input():
    print('loading div')
    df = pd.read_excel('input_data.xlsx', sheet_name='주문상세내역', header=0)
    df = df[['주문일자', '주문번호', '국가', '상품명', '수량', '상품가', '옵션 1', '옵션 2']]
    print('df loaded')
    step = 10000
    a = 0
    for i in range(0,len(df), step):
        print(f'subdiv_{a} in progress....')
        try:
            subdiv = df.iloc[i:i+step]
            subdiv.to_excel(f'subdiv_{a}.xlsx', sheet_name='db', engine='openpyxl', index=False)
            a  = a + 1
        except Exception as e:
            print(e)
            subdiv = df.iloc[i:len(df)]
            subdiv.to_excel(f'subdiv_{a}.xlsx', sheet_name='db',engine='openpyxl', index=False)
            a  = a + 1

def sanitize_db():
    print('load db')
    df = pd.read_excel('input_data.xlsx', sheet_name='주문상세내역', header=0)
    df = df[['주문일자', '주문번호', '국가', '상품명', '수량', '상품가', '옵션 1', '옵션 2']]
    print('df loaded')
    step = 10000
    a = 0
    subdivs = []
    outputdivs = []
    queue = Queue()
    for i in range(0, len(df), step):
        subdiv = df.iloc[i:i+step]
        subdivs.append(subdiv)
    for j in range(0, len(subdivs)):
        subdiv = subdivs[j]
        process = Process(target=sanitize_subdiv, args=(queue, subdiv))
        process.start()
        process.join()
        outputdiv = queue.get()
        outputdivs.append(outputdiv)

    for h in range(0, len(outputdivs)):
        outputdiv = outputdivs[h]
        outputdiv.to_excel(f'subdiv_{h}.xlsx', sheet_name='db', engine='openpyxl', index=False)

def sanitize_subdiv(queue, subdiv:pd.DataFrame):
    print(subdiv)
    outputdiv = pd.DataFrame(columns=list(subdiv.columns))
    for i in range(0, len(subdiv)):
        row = subdiv.iloc[i]
        item_name = row['상품명']
        for r in vars.REGEX_MATCHES:
            try:
                item_name = re.sub(r, '', item_name)
            except:
                break
        item_name = item_name.strip()
        row['상품명'] = item_name
        outputdiv = pd.concat([outputdiv, row], axis=1, ignore_index=True)
    print('done')
    queue.put(subdiv)

def sanidb():
    print('load db')
    df = pd.read_excel('input_data.xlsx', sheet_name='주문상세내역', header=0)
    df = df[['주문일자', '주문번호', '국가', '상품명', '수량', '상품가', '옵션 1', '옵션 2']]
    df['cat1'] = ''
    df['cat2'] = ''
    df['cat3'] = ''
    df['cat4'] = ''
    print('df loaded')
    step = 50000
    a = 0
    
    for i in range(0, len(df), step):
        subdiv = df.iloc[i:i+step]
        subdiv.to_excel(f'subdiv_{a}.xlsx', engine='openpyxl', index=False, sheet_name='db')
        a = a + 1

if __name__=="__main__":
    tester()