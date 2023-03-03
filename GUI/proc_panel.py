import tkinter as tk

class ProcPanel:
    def __init__(self, parent) -> None:
        self.frame = tk.Frame(parent, width=50, height=500)
        self.frame.pack(side=tk.RIGHT, fill=tk.Y, expand=True, padx=2, pady=2)
        self.canvas = tk.Canvas(self.frame, width=50, height=500, bg='white')
        self.canvas.pack(side=tk.RIGHT, fill=tk.Y, expand=True, padx=2, pady=2)
    