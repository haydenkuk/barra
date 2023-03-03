import pandas as pd
from master.db_handler import DbHandler
import multiprocessing
from multiprocessing import Pool
from control_panel import vars
import re

class Stats:
    
    def __init__(self):
        self.subdiv_headers = ['item_name', 'cat1', 'cat2', 'cat3', 'cat4']
        self.cats = pd.DataFrame(columns=self.subdiv_headers)
        super(Stats, self).__init__()

    def get_category(self, path:str):
        self.cats = pd.read_excel(path, sheet_name='cats', header=0)
        print('cats imported')

    def sanitize_category_db(self, path:str, idx_header:int, sheet_name:str):
        subdiv = DbHandler().import_db(path=path, idx_header=idx_header, sheet_name=sheet_name)
        subdiv = subdiv.drop_duplicates()
        mat = []
        count_cpu = multiprocessing.cpu_count()
        rows = [subdiv.iloc[i] for i in range(0, len(subdiv))]            
        with Pool(processes=count_cpu) as pool:
            results = pool.imap_unordered(self.append_cats, rows)
            for r in results:
                if r != None:
                    mat.append(r)
        
        df_mat = pd.DataFrame(data=mat, columns=self.subdiv_headers)
        df_mat.to_excel('catall.xlsx',sheet_name='cats', index=False)

        
    def append_cats(self, row):
        try:
            if row['category'] != '[object Object]':
                item_name = row['item_name']
                for r in vars.REGEX_MATCHES:
                    item_name = re.sub(r, '', item_name)
                temp = [item_name]
                cats = None
                if ',' in row['category']:
                    cats = row['category'].split(',')
                else:
                    cats = row['category'].split('>')
                for c in cats:
                    temp.append(c)
                print(temp)
                return temp
            else:
                pass
        except:
            return None

    