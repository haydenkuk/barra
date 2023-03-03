import tkinter as tk
from .selector_container import SelectorContainer
from core.analyst import Analyst

class GraphContainer(SelectorContainer):

    def __init__(self, parent:tk.Tk, analyst:Analyst):
        self.container = tk.Canvas(parent, width=parent.winfo_width()/2, height=parent.winfo_height(), bg='white')
        self.container.pack(side=tk.LEFT, anchor='nw', fill=tk.BOTH, expand=True)
        self.analyst = analyst

    def plot_comprehensive(self):
        self.analyst.plot_comprehensive(self.container)