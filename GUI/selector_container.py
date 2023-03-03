import tkinter as tk
from .input_panel import InputPanel
from .control_panel import ControlPanel
from .proc_panel import ProcPanel
from core.analyst import Analyst

class SelectorContainer:
    def __init__(self, parent, analyst:Analyst):
        self.canvas = tk.Canvas(parent, width=parent.winfo_width()/2, height=500, bg='white')
        self.canvas.pack(side=tk.LEFT, anchor='nw', fill=tk.Y, expand=True, padx=2, pady=2)
        self.analyst = analyst
        self.load_control_panel()
        self.load_proc_panel()
    
    def load_control_panel(self):
        ControlPanel(self.canvas, self.analyst)

    def load_proc_panel(self):
        ProcPanel(self.canvas)