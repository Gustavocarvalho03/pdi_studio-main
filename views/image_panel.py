import tkinter as tk
from tkinter import Label

class ImagePanel:
    def __init__(self, root, controller): 
        self.controller = controller 
        self.frame = tk.Frame(root, bg="#111")
        self.image_label = Label(self.frame, bg="#111", text="Carregue uma imagem em 'Arquivo > Abrir'")
        self.image_label.pack(fill="both", expand=True)
        
        # Manipulador de evento de clique para análise de pixel
        self.image_label.bind("<Button-1>", self.on_click)

        self.tk_image_ref = None 

    def show_image(self, tk_image):
        if tk_image is not None:
            self.tk_image_ref = tk_image 
            self.image_label.config(image=self.tk_image_ref, text="")
            self.image_label.image = self.tk_image_ref

    def on_click(self, event):
        # Passa as coordenadas do clique (x, y) relativas ao label para o Controller
        self.controller.handle_pixel_click(event.x, event.y)