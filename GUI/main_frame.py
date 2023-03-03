import tkinter as tk
from .graph_container import GraphContainer
from .selector_container import SelectorContainer
from core.analyst import Analyst
import os
from tkinter import messagebox
from PIL import ImageTk, Image
import traceback

class MainFrame:
    
    def __init__(self, width, height) -> None:
        try:
            self.root = tk.Tk()
            self.root.geometry(f'{width}x{height}')
            self.root.title('BARRA')
            self.root.withdraw()
            self.root.update()
            self.load_screen()
            self.analyst = Analyst()
            self.load_main_frame()
            self.load_selector()
            self.load_graph()
            self.loading_screen.destroy()
            self.root.state('zoomed')
            self.root.deiconify()
            self.root.focus_force()
            self.root.update()
            self.root.protocol('WM_DELETE_WINDOW', self.on_closing)
            self.root.mainloop()
        except:
            print(traceback.format_exc())

    def load_main_frame(self):
        self.main_frame = tk.Canvas(self.root)
        self.main_frame.pack(side=tk.LEFT, padx=2, pady=2, fill=tk.BOTH, expand=True)

    def load_graph(self):
        graph_container = GraphContainer(self.main_frame, self.analyst)
        graph_container.plot_comprehensive()
        
    def load_selector(self):
        SelectorContainer(self.main_frame, self.analyst)

    def remove_temp_excel(self):
        dir = 'temp'
        for f in os.listdir(dir):
            os.remove(os.path.join(dir, f))

    def on_closing(self):
        if messagebox.askokcancel('프로그램 종료', '종료하시겠습니까?'):
            self.root.destroy()
            self.root.quit()
            self.remove_temp_excel()

    def load_screen(self):
        self.loading_screen = tk.Toplevel(self.root, bg='white')
        loading_label = tk.Label(self.loading_screen, text='Loading.......', bg='white', font=('Arial', 50), fg='black')
        loading_label.place(anchor=tk.CENTER, relx=0.5, rely=0.5)
        self.loading_screen.state('zoomed')

    