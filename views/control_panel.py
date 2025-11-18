# views/control_panel.py

import tkinter as tk
from tkinter import scrolledtext

# --- Importações Matplotlib ---
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np
# -----------------------------

# CLASSE AUXILIAR: Componente de Plotagem Matplotlib (Sem indentação)
class HistogramFrame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#333")
        self.figure = Figure(figsize=(3, 2.5), dpi=100)
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.pack(fill=tk.BOTH, expand=True)
        self.draw_histogram(np.zeros(256), "Histograma Vazio") 

    def draw_histogram(self, data, title="Histograma", color='gray'):
        self.ax.clear()
        x_values = np.arange(256)
        self.ax.bar(x_values, data, color='gray', width=1.0) 
        self.ax.set_xlim([0, 256])
        if max(data) > 0:
            self.ax.set_ylim([0, max(data) * 1.05])
        
        self.ax.set_title(title, fontsize=10, color='white')
        self.ax.set_xlabel("Nível de Cinza (0-255)", fontsize=8, color='white')
        self.ax.set_ylabel("Frequência de Pixels", fontsize=8, color='white')
        
        # Estilo
        self.ax.set_facecolor('#444')
        self.figure.patch.set_facecolor('#333')
        self.ax.tick_params(axis='both', which='major', labelsize=6, colors='white')
        self.ax.spines['bottom'].set_color('white')
        self.ax.spines['top'].set_color('white') 
        self.ax.spines['right'].set_color('white')
        self.ax.spines['left'].set_color('white')

        self.figure.tight_layout(pad=1.0)
        self.canvas.draw()
        
# A CLASSE PRINCIPAL ControlPanel (SEM INDENTAÇÃO)
class ControlPanel:
    def __init__(self, root, controller): 
        self.controller = controller 
        self.frame = tk.Frame(root, bg="#333", width=250) 
        self.frame.pack_propagate(False)

        # Seção Ajustes de Imagem (Brilho/Contraste)
        tk.Label(self.frame, text="--- Brilho e Contraste ---", fg="white", bg="#333").pack(pady=(5, 5))
        
        # Slider Contraste (Alpha)
        tk.Label(self.frame, text="Contraste (Alpha - 1.0 é padrão):", fg="white", bg="#333").pack(pady=2)
        self.contrast_slider = tk.Scale(
            self.frame, from_=0.0, to=3.0, resolution=0.1, orient=tk.HORIZONTAL, 
            bg="#333", fg="white", highlightbackground="#333", command=self.controller.adjust_image, length=200
        )
        self.contrast_slider.set(1.0)
        self.contrast_slider.pack(padx=5)

        # Slider Brilho (Beta)
        tk.Label(self.frame, text="Brilho (Beta - 0 é padrão):", fg="white", bg="#333").pack(pady=2)
        self.brightness_slider = tk.Scale(
            self.frame, from_=-100, to=100, orient=tk.HORIZONTAL, 
            bg="#333", fg="white", highlightbackground="#333", command=self.controller.adjust_image, length=200
        )
        self.brightness_slider.set(0)
        self.brightness_slider.pack(padx=5)
        
        # Seção Limiarização
        tk.Label(self.frame, text="--- Limiarização Global ---", fg="white", bg="#333").pack(pady=(10, 5))
        
        # Slider Limiar (Threshold)
        tk.Label(self.frame, text="Valor Limiar (0-255):", fg="white", bg="#333").pack(pady=2)
        self.threshold_slider = tk.Scale(
            self.frame, from_=0, to=255, orient=tk.HORIZONTAL, 
            bg="#333", fg="white", highlightbackground="#333", command=self.controller.apply_thresholding_action, length=200
        )
        self.threshold_slider.set(127)
        self.threshold_slider.pack(padx=5)

        # Histograma (Componente Matplotlib)
        tk.Label(self.frame, text="--- Histograma ---", fg="white", bg="#333").pack(pady=(10, 5))
        self.histogram_display = HistogramFrame(self.frame) 
        self.histogram_display.pack(padx=5, pady=5, fill="x")

        tk.Label(self.frame, text="--- Histórico de Ações ---", fg="white", bg="#333").pack(pady=(10, 5))

        # Histórico de Ações
        self.log_area = scrolledtext.ScrolledText(
            self.frame, width=35, height=15, bg="#111", fg="white"
        ) 
        self.log_area.pack(padx=5, pady=5, fill="both", expand=True)

    # Métodos Auxiliares
    def get_brightness_contrast_values(self):
        alpha = self.contrast_slider.get()
        beta = self.brightness_slider.get()
        return alpha, beta

    def reset_sliders(self):
        self.contrast_slider.set(1.0)
        self.brightness_slider.set(0)
        self.threshold_slider.set(127)
        
    def add_log(self, text):
        self.log_area.insert(tk.END, f"> {text}\n")
        self.log_area.see(tk.END)

    def draw_histogram(self, data, title):
        self.histogram_display.draw_histogram(data, title)