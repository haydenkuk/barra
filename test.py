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
    # file_path = filedialog.askopenfilename()
    file_path = 'C:\Projects\\barra\\db\\test_data.xlsx'
    db = pd.read_excel(file_path, header=0, sheet_name='db')
    print(list(db['year'].unique()))
    print(sorted(list(db['month'].unique())))
    

if __name__=='__main__':
    run_test()
