import pandas as pd
from multiprocessing import Queue, Process
import multiprocessing

def run():
    path_raw = 'C:\\Projects\\barra\\rawdata.xlsx'
    path_orig = 'db\\db.xlsx'
    df_raw = pd.read_excel(path_raw, sheet_name='db')
    df_orig = pd.read_excel(path_orig, sheet_name='db')
    cpu_count = multiprocessing.cpu_count()
    rows_per_cpu = round(len(df_raw) / cpu_count)
    q = Queue()
    sub_dfs = []
    procs = []
    res = []
    df_out = pd.DataFrame()
    
    for i in range(0, len(df_raw), rows_per_cpu):
        sub_df = sub_dfs[i:i+rows_per_cpu]
        sub_dfs.append(sub_df)
    for sub_df in sub_dfs:
        p = Process(target=append_cats, args=(q, sub_df, df_orig))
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
    
    df_out.to_excel('rawcat.xlsx', sheet_name='db', index=False)
        
    

def append_cats(q:Queue, df_raw:pd.DataFrame, df_orig:pd.DataFrame):
    for index, row in df_raw.iterrows():
        item_name = row['상품명']
        ext_cats = df_orig[df_orig['상품명'] == item_name].iloc[0]
        df_raw.loc[index, ['cat1']] = ext_cats['cat1']
        df_raw.loc[index, ['cat2']] = ext_cats['cat2']
        df_raw.loc[index, ['cat3']] = ext_cats['cat3']
        df_raw.loc[index, ['cat4']] = ext_cats['cat4']
    
    q.put(df_raw)

if __name__=="__main__":
    run()