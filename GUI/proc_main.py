import tkinter as tk
from core.analyst import Analyst
import traceback
import pandas as pd
import uuid
import os, sys
import time
from glob import glob
import traceback
import openpyxl
from PIL import Image, ImageTk

class ProcMain:
    def __init__(self, packets:list, analyst:Analyst) -> None:
        self.packets = packets
        self.analyst = analyst
        self.root = tk.Tk()
        self.root.geometry('1600x1200')
        self.root.title('분석결과')
        self.root.withdraw()
        self.root.update()
        self.load_screen()
        self.main_frame = tk.Frame(self.root, height=self.root.winfo_height(), width=self.root.winfo_width())
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        self.graph_frame = tk.Frame(self.main_frame,
        width=self.root.winfo_width())
        self.graph_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, anchor='nw')
        self.graph_canvas = tk.Canvas(self.graph_frame)
        self.load_graphs()
        self.download_spreadsheet()
        self.open_excel()
        self.loading_screen.destroy()
        self.root.state('zoomed')
        self.root.deiconify()
        self.root.focus_force()
        self.root.update()
    
    def load_graphs(self):
        self.spreadsheet_data = {}
        row_idx = 0
        col_idx = 0
        max_col = 2
        self.add_scrollbar()
        for packet in self.packets:
            start_date = str(packet['start']['year'] + packet['start']['month'] + packet['start']['day'])
            end_date = str(packet['end']['year'] + packet['end']['month'] + packet['end']['day'])
            try:
                data = self.analyst.plot_analytics(self.graph_window, packet, row_idx, col_idx)
                if ((col_idx+1)%max_col) == 0:
                    row_idx +=1
                    col_idx = 0
                else:
                    col_idx += 1
            except:
                print(f'{packet}:', traceback.format_exc())
                pass
            key = f"{packet['cat1']}-{packet['cat2']}-{packet['cat3']}-{packet['cat4']} {start_date}-{end_date}".replace('/', '&')
            self.spreadsheet_data[key] = data
    
    def download_spreadsheet(self):
        self.file_id = uuid.uuid1().hex
        full_path = f'temp/{self.file_id}.xlsx'
        wb = openpyxl.Workbook()
        wb.save(full_path)
        book = openpyxl.load_workbook(full_path)
        writer = pd.ExcelWriter(full_path, engine = 'openpyxl')
        writer.book = book

        for key in self.spreadsheet_data.keys():
            data = self.spreadsheet_data[key]
            data.to_excel(writer, sheet_name=key, index=False)
        for sheet_name in writer.book.sheetnames:
            if 'Sheet' in sheet_name:
                del writer.book[sheet_name]
        writer.close()

    def open_excel(self):
        while True:
            try:
                path = os.path.dirname(os.path.realpath(sys.argv[0]))
                path = ''.join(f'{path}\\temp\\{self.file_id}.xlsx')
                os.startfile(path)
                break
            except:
                print("EXCEPTION:", traceback.format_exc())
                time.sleep(1)
                

    def add_scrollbar(self):
        self.graph_frame.config(width=self.root.winfo_width())
        self.graph_canvas.config(scrollregion=self.graph_canvas.bbox('all'))
        self.graph_canvas.config(width=self.graph_frame.winfo_width())
        self.graph_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, anchor='nw')
        self.graph_canvas.pack(side=tk.LEFT, anchor='nw', fill=tk.BOTH, expand=True)
        vbar = tk.Scrollbar(self.graph_frame, orient=tk.VERTICAL, command=self.graph_canvas.yview)
        vbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.graph_canvas.config(yscrollcommand=vbar.set)
        self.graph_canvas.bind('<Configure>', 
        lambda e: self.graph_canvas.configure(
            scrollregion=self.graph_canvas.bbox('all')
        ))
        self.graph_window = tk.Frame(self.graph_canvas)
        self.graph_canvas.create_window((0,0), window=self.graph_window, anchor='nw')
        self.graph_window.config(width=self.root.winfo_width())

    def load_screen(self):
        self.loading_screen = tk.Toplevel(self.root, bg='white')
        loading_label = tk.Label(self.loading_screen, text='Loading.......', bg='white', font=('Arial', 50), fg='black')
        loading_label.place(anchor=tk.CENTER, relx=0.5, rely=0.5)
        self.loading_screen.state('zoomed')

        
    