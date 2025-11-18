import tkinter as tk
from views.menu_bar import MenuBar
from views.image_panel import ImagePanel
from views.control_panel import ControlPanel

class View:
    def __init__(self, root, controller):
        self.root = root
        self.controller = controller

        # Menu superior
        self.menu = MenuBar(self.root, controller)
        self.root.config(menu=self.menu.menubar)

        # Painéis
        # Passar o controller para ambos os painéis
        self.image_panel = ImagePanel(self.root, controller=self.controller) 
        self.control_panel = ControlPanel(self.root, controller=self.controller) 

        # Layout (usando pack)
        self.control_panel.frame.pack(side="right", fill="y")
        self.image_panel.frame.pack(side="left", fill="both", expand=True)

    def display_image(self, image):
        self.image_panel.show_image(image)

    def log_action(self, text):
        self.control_panel.add_log(text)