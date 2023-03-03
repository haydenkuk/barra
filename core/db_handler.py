import pandas as pd
import re

class DbHandler:
    
    def import_db(self, path:str, idx_header:int, sheet_name:str):
        return pd.read_excel(path, header=idx_header, sheet_name=sheet_name)
    
    