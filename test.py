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

def run_test():
    file_path = filedialog.askopenfilename()
    db = pd.read_excel(file_path, header=0, sheet_name='db')
    db['year'] = pd.DatetimeIndex(db['주문일자']).year
    db['day'] = pd.DatetimeIndex(db['주문일자']).day
    
    db.to_excel(file_path, sheet_name='db', index=False)
    

if __name__=='__main__':
    run_test()
