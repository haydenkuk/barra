import pandas as pd
import re
import easygui
from datetime import datetime

class DbHandler:
    
    def import_db(path:str, idx_header:int, sheet_name:str):
        return pd.read_excel(path, header=idx_header, sheet_name=sheet_name)
    
    def merge_new_data():
        print(datetime.now())
        path_new_dta = easygui.fileopenbox()
        path_old_dta = easygui.fileopenbox()

        new_df = pd.read_excel(path_new_dta, header=0)
        old_df = pd.read_excel(path_old_dta, header=0)
        
        stndrd_cols = list(old_df.columns)
        new_df_cols = list(new_df.columns)

        temp_df = pd.DataFrame(columns=stndrd_cols)

        for sc in stndrd_cols:
            if sc in new_df_cols:
                temp_df[sc] = new_df[sc]
            else:
                temp_df[sc] = ''
        
        temp_df['지불총액'] = temp_df['수량'] * temp_df['상품가']
        temp_df['year'] = temp_df['주문일자'].dt.year
        temp_df['month'] = temp_df['주문일자'].dt.month
        temp_df['day'] = temp_df['주문일자'].dt.day

        output_df = pd.concat([old_df, temp_df], ignore_index=True)
        output_df.to_excel(path_old_dta, sheet_name='db', index=False)
        print(datetime.now())

        
    
    