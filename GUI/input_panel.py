import tkinter as tk
import pandas as pd

class InputPanel:
    def __init__(self, parent:tk.Frame) -> None:
        self.parent = parent
        self.frame = tk.Frame(parent, width=parent.winfo_width())
        self.frame.pack(side=tk.LEFT, fill=tk.Y, expand=True)
        self.cvs = tk.Canvas(self.frame, bg='white', width=parent.winfo_width())
        self.cvs.pack(side=tk.LEFT, anchor='nw', fill=tk.Y, expand=True)
    #     self.add_scrollbar()

    # def add_scrollbar(self):
    #     self.frame.config(width=self.parent.winfo_width())
    #     self.cvs.config(scrollregion=self.cvs.bbox('all'))
    #     self.cvs.config(width=self.frame.winfo_width())
    #     self.frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, anchor='n')
    #     self.cvs.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, anchor='n')
    #     self.vbar = tk.Scrollbar(self.frame, orient=tk.VERTICAL, command=self.cvs.yview)
    #     self.vbar.pack(side=tk.RIGHT, fill=tk.Y)
    #     self.cvs.config(yscrollcommand=self.vbar.set)
    #     self.cvs.bind('<Configure>', 
    #     lambda e: self.cvs.configure(
    #         scrollregion=self.cvs.bbox('all')
    #     ))
    #     self.window = tk.Frame(self.cvs)
    #     self.cvs.create_window((0,0), window=self.window, anchor='nw')
    #     self.window.config(width=self.parent.winfo_width())
    
    def update_height(self):
        self.vbar.destroy()
        self.window.destroy()
        self.frame.config(height=5000)
        self.cvs.config(height=5000)
        self.vbar = tk.Scrollbar(self.frame, orient=tk.VERTICAL, command=self.cvs.yview)
        self.vbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.cvs.config(yscrollcommand=self.vbar.set)
        self.cvs.bind('<Configure>', 
        lambda e: self.cvs.configure(
            scrollregion=self.cvs.bbox('all')
        ))
        self.window = tk.Frame(self.cvs)
        self.cvs.create_window((0,0), window=self.window, anchor='nw')
        self.window.config(width=self.frame.winfo_width())
        

    
class InputLine:
    def __init__(self, parent, cats:dict, packet:dict, datetimes:dict):
        self.frame = tk.Frame(parent, width=650, height=160, bg='white')
        self.frame.pack(side=tk.TOP, padx=2, pady=2)
        self.canvas = tk.Canvas(self.frame, width=650, height=80, bg='grey')
        self.canvas.pack(side=tk.TOP, padx=2, pady=2)
        self.packet = packet
        CatListener(parent=self.canvas, cats=cats, packet=self.packet)
        self.get_keyword_input()
        DateCont(parent=self.frame, packet=self.packet, datetimes=datetimes)
    
    def get_keyword_input(self):
        self.frame_line_input = tk.Frame(self.frame, width=650, height=20, bg='white')
        self.frame_line_input.pack(side=tk.TOP, anchor='n', padx=2, pady=2)
        self.label_line_input = tk.Label(self.frame_line_input, width=5, height=1, text='키워드', font=('Arial', 6), bg='orange')
        self.box_line_input = tk.Text(self.frame_line_input, width=50, height=1)
        self.label_line_input.pack(side=tk.LEFT, anchor='w', padx=2, pady=2)
        self.box_line_input.pack(side=tk.LEFT, anchor='w', padx=2, pady=2)

    def get_input(self):
        keywords = self.box_line_input.get('1.0', tk.END)
        try:
            keywords = keywords.split(',')
        except:
            pass
        keywords = [keyword.strip() for keyword in keywords]
        self.packet['keywords'] = keywords

class DateCont:
    
    def __init__(self, parent, packet:dict, datetimes:dict):
        self.frame = tk.Frame(parent, width=650, height=80, bg='orange')
        self.frame.pack(side=tk.TOP)
        self.packet = packet
        self.datetimes = datetimes
        self.date_input_canvas = []
        self.create_start_end()

    def create_start_end(self):
        types = ['start', 'end']
        for typ in types:
            canvas = self.get_datetime_set(typ=typ)
            self.date_input_canvas.append(canvas)
    
    def get_datetime_set(self, typ:str):
        # type = start or end
        canvas = tk.Canvas(self.frame, width=650, height=40, bg='white')
        canvas.pack(side=tk.TOP, expand=True, fill=tk.X)
        segs = ['year', 'month', 'day']
        label = tk.Label(canvas, text=typ)
        label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        for seg in segs:
            DateSegment(canvas, self.packet, self.datetimes[seg], typ, seg)
        
        return canvas

class DateSegment:
    
    def __init__(self, canvas, packet:dict, datetimes:list, typ:str, seg:str):
        self.str_var = tk.StringVar()
        self.packet = packet
        self.typ = typ
        self.datetimes = datetimes
        self.seg = seg
        self.str_var.trace('w', self.read_time_val)
        self.option_menu = tk.OptionMenu(canvas, self.str_var, *self.datetimes)
        self.option_menu.pack(side=tk.LEFT, fill=tk.X, expand=True)

    def read_time_val(self, *args):
        self.packet[self.typ][self.seg] = self.str_var.get()
        print(self.packet)
        
    
class CatListener:
    def __init__(self, parent, cats:dict, packet:dict) -> None:
        self.frame = tk.Frame(parent, width=650, height=40, bg='white')
        self.frame.pack(side=tk.LEFT)
        self.packet = packet
        self.val_container = []
        self.vars_cat = []
        self.cats = cats
        self.cat_inputs = []
        self.cat_frames = []
        self.cat_labels = []
        self.index = 0
        self.get_dynamic_menu()

    def get_dynamic_menu(self):
        print('cat1 input')
        self.var_cat1 = tk.StringVar()
        self.var_cat1.trace('w', self.update_cat2)
        self.cat1_frame = tk.Frame(self.frame, width=150, height=40, bg='orange')
        self.cat1_label = tk.Label(self.cat1_frame, width=10, height=1, text='대분류', font=('Arial', 6))
        self.cat1_input = tk.OptionMenu(self.cat1_frame, self.var_cat1, *self.cats[0].keys())
        self.cat1_input.config(width=10)
        self.cat1_frame.pack(side=tk.LEFT, padx=2, pady=2, fill=tk.X, expand=True)
        self.cat1_label.pack(side=tk.TOP, padx=2, pady=2, fill=tk.X, expand=True)
        self.cat1_input.pack(side=tk.TOP, padx=2, pady=2, fill=tk.X, expand=True)

        print('cat2 input')
        self.var_cat2 = tk.StringVar()
        self.var_cat2.trace('w', self.update_cat3)
        self.cat2_frame = tk.Frame(self.frame, width=150, height=40, bg='orange')
        self.cat2_label = tk.Label(self.cat2_frame, width=10, height=1, text='중분류', font=('Arial', 6))
        self.cat2_input = tk.OptionMenu(self.cat2_frame, self.var_cat2, '')
        self.cat2_input.config(width=10)
        self.cat2_frame.pack(side=tk.LEFT, padx=2, pady=2, fill=tk.X, expand=True)
        self.cat2_label.pack(side=tk.TOP, padx=2, pady=2, fill=tk.X, expand=True)
        self.cat2_input.pack(side=tk.TOP, padx=2, pady=2, fill=tk.X, expand=True)

        print('cat3 input')
        self.var_cat3 = tk.StringVar()
        self.var_cat3.trace('w', self.update_cat4)
        self.cat3_frame = tk.Frame(self.frame, width=150, height=40, bg='orange')
        self.cat3_label = tk.Label(self.cat3_frame, width=10, height=1, text='소분류', font=('Arial', 6))
        self.cat3_input = tk.OptionMenu(self.cat3_frame, self.var_cat3, '')
        self.cat3_input.config(width=10)
        self.cat3_frame.pack(side=tk.LEFT, padx=2, pady=2, fill=tk.X, expand=True)
        self.cat3_label.pack(side=tk.TOP, padx=2, pady=2, fill=tk.X, expand=True)
        self.cat3_input.pack(side=tk.TOP, padx=2, pady=2, fill=tk.X, expand=True)

        print('cat4 input')
        self.var_cat4 = tk.StringVar()
        self.var_cat4.trace('w', self.get_cat4)
        self.cat4_frame = tk.Frame(self.frame, width=150, height=40, bg='orange')
        self.cat4_label = tk.Label(self.cat4_frame, width=10, height=1, text='세분류', font=('Arial', 6))
        self.cat4_input = tk.OptionMenu(self.cat4_frame, self.var_cat4, '')
        self.cat4_input.config(width=10)
        self.cat4_frame.pack(side=tk.LEFT, padx=2, pady=2, fill=tk.X, expand=True)
        self.cat4_label.pack(side=tk.TOP, padx=2, pady=2, fill=tk.X, expand=True)
        self.cat4_input.pack(side=tk.TOP, padx=2, pady=2, fill=tk.X, expand=True)

    def update_cat2(self, *args):
        val = self.var_cat1.get()
        dict_cat = self.cats[0][val]
        self.cat2_input['menu'].delete(0, 'end')
        for c in dict_cat:
            self.cat2_input['menu'].add_command(label=c, command=lambda cc=c: self.var_cat2.set(cc))
        
        self.packet['cat1'] = val

    def update_cat3(self, *args):
        val = self.var_cat2.get()
        dict_cat = self.cats[1][val]
        self.cat3_input['menu'].delete(0, 'end')
        for c in dict_cat:
            self.cat3_input['menu'].add_command(label=c, command=lambda cc=c: self.var_cat3.set(cc))
        
        self.packet['cat2'] = val
    
    def update_cat4(self, *args):
        val = self.var_cat3.get()
        dict_cat = self.cats[2][val]
        self.cat4_input['menu'].delete(0, 'end')
        for c in dict_cat:
            self.cat4_input['menu'].add_command(label=c, command=lambda cc=c: self.var_cat4.set(cc))
        
        self.packet['cat3'] = val

    def get_cat4(self, *args):
        val = self.var_cat4.get()
        self.packet['cat4'] = val

    def create_dynamic_menu(self):
        label_texts = ['대분류', '중분류', '소분류', '세분류']
        for i in range(4):
            var_cat = tk.StringVar()
            frame = tk.Frame(self.frame)
            label = tk.Label(frame, text=label_texts[i])
            cat_input = tk.OptionMenu(frame, var_cat, '')
            if i == 0:
                cat_input = tk.OptionMenu(frame, var_cat, *self.cats[i].keys())
                
            self.cat_frames.append(frame)
            self.cat_labels.append(label)
            self.vars_cat.append(tk.StringVar())
            self.cat_inputs.append(cat_input)

        for i in range(4):
            self.vars_cat[i].trace('w', self.update_cat(index=i))

        for i in range(4):
            frame = self.cat_frames[i]
            label = self.cat_labels[i]
            cat_input = self.cat_inputs[i]

            cat_input.config(width=10)
            
            frame.pack(side=tk.LEFT, padx=2, pady=2)
            label.pack(side=tk.TOP, padx=2, pady=2)
            cat_input.pack(side=tk.TOP, padx=2, pady=2)

    def update_cat(self, index):
        print(f'self.index={index}')
        dict_cat = self.cats[index]
        # print(dict_cat.keys())
        get_value_from_var_cat = self.vars_cat[index]
        print(f'get_value_from_var_cat:{get_value_from_var_cat}')
        then_get = get_value_from_var_cat.get()
        print(f'then_get:{then_get}')
        try:
            dict_cat = dict_cat[then_get]
            print(dict_cat)
            self.cat_inputs[index+1]['menu'].delete(0, 'end')
            print(f'cat_inputs:{self.cat_inputs[index+1]}')
            for c in dict_cat:
                print(f'c:{c}')
                self.cat_inputs[index+1]['menu'].add_command(label=c, command=lambda cc=c: self.vars_cat[self.index+1].set(cc))
        except:
            pass
        
        