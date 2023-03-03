import pandas as pd

def run():
    path = 'C:\\Projects\\barra\\db\\db.xlsx'
    df = pd.read_excel(path, sheet_name='db', header=0)
    counts = df['상품명'].value_counts()
    print(counts.head())
if __name__=="__main__":
    run()