import tkinter as tk
from .input_panel import InputPanel, InputLine
import pandas as pd
from core.analyst import Analyst
from .proc_main import ProcMain

class ControlPanel:
    def __init__(self, parent, analyst:Analyst) -> None:
        self.frame = tk.Frame(parent, width=700, height=500, bg='white')
        self.frame.pack(side=tk.LEFT, fill=tk.Y, expand=True)
        self.canvas = tk.Canvas(self.frame, width=700, height=500, bg='white')
        self.canvas.pack(side=tk.LEFT, fill=tk.Y, expand=True, padx=2, pady=2)
        self.ports = []
        self.line_instances = []
        self.analyst = analyst
        self.load_cats()
        self.attach_new_instance()
        self.load_search()
        self.load_line_cont()
    
    def load_search(self):
        self.search = SearchCont(self.canvas, self, self.analyst)

    def load_line_cont(self):
        self.line_cont = LineCont(self.canvas, self.inst, self.dict_cats, self.ports, self.line_instances, self.analyst.datetimes)

    def attach_new_instance(self):
        self.inst = InputPanel(self.frame)

    def load_cats(self):
        db_cats = self.analyst.db
        cat1_cat2 = {}
        cat2_cat3 = {}
        cat3_cat4 = {}
        for c1 in db_cats['cat1'].unique():
            cat1_cat2[c1] = db_cats[db_cats['cat1'] == c1]['cat2'].unique()
        for c2 in db_cats['cat2'].unique():
            cat2_cat3[c2] = db_cats[db_cats['cat2'] == c2]['cat3'].unique()
        for c3 in db_cats['cat3'].unique():
            cat3_cat4[c3] = db_cats[db_cats['cat3'] == c3]['cat4'].unique()
        self.dict_cats = [
            cat1_cat2,
            cat2_cat3,
            cat3_cat4
        ]

class SearchCont:
    
    def __init__(self, parent, target_instance:ControlPanel, analyst:Analyst) -> None:
        self.frame = tk.Frame(parent, width=200, height=80, bg='orange')
        self.frame.pack(side=tk.TOP, anchor='n', expand=False, padx=2, pady=2)
        self.label = tk.Label(self.frame, text='검색버튼', font=('Arial', 7), height=2, width=6)
        self.label.pack(side=tk.TOP, anchor='n', expand=False, padx=2, pady=2)
        self.button = tk.Button(self.frame, width=5, height=2, text='검색', command=lambda: self.search(target_instance))
        self.button.pack(side=tk.TOP, padx=2, pady=2)
        self.analyst = analyst
    
    def search(self, target_instance:ControlPanel):
        for p in target_instance.line_instances:
            p.get_input()
        for p in target_instance.ports:
            print(p)
        proc_instance = ProcMain(target_instance.ports, self.analyst)
        
        

class LineCont:
    def __init__(self, parent, target_instance, dict_cats:list, ports:list, line_instances:list, datetimes:dict) -> None:
        self.dict_cats = dict_cats
        self.datetimes = datetimes
        self.frame = tk.Frame(parent, width=200, height=200, bg='white')
        self.frame.pack(side=tk.TOP, anchor='n', padx=2, pady=2)
        self.label_lc = tk.Label(self.frame, width=8, height=1, text='검색열 추가', bg='orange', font=('Malgun', 10))
        self.label_lc.pack(side=tk.TOP, padx=2, pady=2)
        self.button_minus = tk.Button(self.frame, text='-', width=3, height=2, bg='orange',command=lambda: self.remove_input_line(target_instance, ports, line_instances))
        self.button_minus.pack(side=tk.LEFT, padx=2, pady=2)
        self.button_plus = tk.Button(self.frame, text='+', width=3, height=2, bg='orange', command=lambda: self.add_input_line(target_instance, ports=ports, line_instances=line_instances))
        self.button_plus.pack(side=tk.RIGHT, padx=2, pady=2)        

    def remove_input_line(self, target_parent:InputPanel, ports:list, line_instances:list):
        print(f'Removed a line from {target_parent}')
        target_parent.cvs.winfo_children()[-1].destroy()
        ports.pop()
        line_instances.pop()

    def add_input_line(self, target_parent:InputPanel, ports:list, line_instances:list):
        print(f'Added a line to {target_parent}')
        packet = {
            'cat1': '',
            'cat2': '',
            'cat3': '',
            'cat4': '',
            'keywords': '',
            'start': {
                'year': '',
                'month': '',
                'day': '',
            },
            'end': {
                'year': '',
                'month': '',
                'day': '',
            }
        }
        line_instances.append(InputLine(target_parent.cvs, self.dict_cats, packet, self.datetimes))
        ports.append(packet)
        