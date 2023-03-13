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
from core.db_handler import DbHandler

def run_test():
    dh = DbHandler.merge_new_data()
    

if __name__=='__main__':
    run_test()
