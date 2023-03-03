import pandas as pd
from fuzzywuzzy import fuzz
import traceback
import multiprocessing
from multiprocessing import Queue, Process

def run():
    path = 'C:\\Projects\\barra\\db\\db.xlsx'
    path_brand = 'C:\\Projects\\barra\\phytonutri.xlsx'
    df = pd.read_excel(path, sheet_name='db', header=0)
    comp_data = pd.read_excel(path_brand, sheet_name='db', header=0)
    columns = list(df.columns)
    columns.append('ratio')
    cpu_count = multiprocessing.cpu_count()
    rows_per_cpu = round(len(df) / cpu_count)
    sub_dfs = []
    procs = []
    res = []
    df_out = pd.DataFrame(columns=columns)

    q = Queue()

    for i in range(0, len(df), rows_per_cpu):
        sub_df = df[i:i+rows_per_cpu]
        sub_dfs.append(sub_df)
    
    for sub_df in sub_dfs:
        p = Process(target=return_sub_df, args=(q, sub_df, comp_data))
        procs.append(p)
    
    for p in procs:
        p.start()
    
    for p in procs:
        r = q.get()
        res.append(r)
        
    for p in procs:
        p.join()
    
    for r in res:
        df_out = pd.concat([df_out, r], ignore_index=True)

    df_out = df_out[df_out['ratio'] > 40]
    df_out.to_excel('phytonutri_output.xlsx', sheet_name='db', index=False)

def return_sub_df(q:Queue, df:pd.DataFrame, comp_data:pd.DataFrame):
    for index, row in df.iterrows():
        if '파이토뉴트리' in str(row['상품명']):
            df.loc[index, ['ratio']] = 100
        else:
            try:
                df.loc[index, ['ratio']] = return_ratio(str(row['상품명']), comp_data=comp_data)
                print(df.loc[index])
            except:
                print(traceback.format_exc())
    q.put(df)

def return_ratio(item_name:str, comp_data:pd.DataFrame):
    max_ratio = 0
    for index, row in comp_data.iterrows():
        comp_name = str(row['item_name']).replace('파이토뉴트리', '')
        ratio = fuzz.ratio(item_name, comp_name)
        if ratio > max_ratio:
            max_ratio = ratio
    
    return max_ratio


if __name__=="__main__":
    run()