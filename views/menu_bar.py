import tkinter as tk

class MenuBar:
    def __init__(self, root, controller):
        self.controller = controller
        self.menubar = tk.Menu(root)

        # Menu Arquivo (Gerenciamento de Imagens e Reset)
        file_menu = tk.Menu(self.menubar, tearoff=0)
        file_menu.add_command(label="Abrir", command=controller.open_image)
        file_menu.add_command(label="Salvar como...", command=controller.save_image)
        file_menu.add_separator()
        file_menu.add_command(label="Reset Imagem", command=controller.reset_image_action)
        file_menu.add_command(label="Sair", command=root.quit)
        self.menubar.add_cascade(label="Arquivo", menu=file_menu)

        # Menu Cores (Conversões)
        color_menu = tk.Menu(self.menubar, tearoff=0)
        color_menu.add_command(label="Tons de Cinza (L)", command=controller.apply_gray)
        color_menu.add_command(label="HSV", command=controller.apply_hsv)
        color_menu.add_command(label="LAB", command=controller.apply_lab)
        color_menu.add_command(label="CMYK", command=controller.apply_cmyk)
        self.menubar.add_cascade(label="Cores", menu=color_menu)
        
        # Menu Ajustes (Equalização)
        adjust_menu = tk.Menu(self.menubar, tearoff=0)
        adjust_menu.add_command(label="Equalizar Histograma", command=controller.apply_equalization)
        self.menubar.add_cascade(label="Ajustes", menu=adjust_menu)
        
        # Menu Limiarização/Segmentação
        threshold_menu = tk.Menu(self.menubar, tearoff=0)
        threshold_menu.add_command(
            label="Limiar de Otsu (Automático)", 
            command=controller.apply_otsu
        )
        threshold_menu.add_separator()
        
        multi_seg_menu = tk.Menu(threshold_menu, tearoff=0)
        multi_seg_menu.add_command(
            label="2 Tons (Binário)", 
            command=lambda: controller.apply_multi_thresholding_action(2)
        )
        multi_seg_menu.add_command(
            label="4 Tons", 
            command=lambda: controller.apply_multi_thresholding_action(4)
        )
        multi_seg_menu.add_command(
            label="8 Tons", 
            command=lambda: controller.apply_multi_thresholding_action(8)
        )
        multi_seg_menu.add_command(
            label="16 Tons", 
            command=lambda: controller.apply_multi_thresholding_action(16)
        )
        threshold_menu.add_cascade(label="Segmentação Multi-Tons", menu=multi_seg_menu)
        self.menubar.add_cascade(label="Limiarização", menu=threshold_menu)
        
        # Menu Filtros (Detecção de Bordas E Filtro Customizado)
        filter_menu = tk.Menu(self.menubar, tearoff=0)
        
        # Detecção de Bordas
        filter_menu.add_command(label="Sobel", command=controller.apply_sobel_filter)
        filter_menu.add_command(label="Laplaciano", command=controller.apply_laplacian_filter)
        filter_menu.add_command(label="Canny", command=controller.apply_canny_filter)
        
        filter_menu.add_separator()
        
        # NOVO: Filtro Customizado
        filter_menu.add_command(label="Filtro Customizado...", command=controller.open_custom_filter_dialog)

        self.menubar.add_cascade(label="Filtros", menu=filter_menu)
        
        # Menu Análise (Histogramas)
        analysis_menu = tk.Menu(self.menubar, tearoff=0)
        analysis_menu.add_command(
            label="Exibir Histograma (Original)", 
            command=controller.show_original_histogram
        )
        analysis_menu.add_command(
            label="Exibir Histograma (Processado)", 
            command=controller.show_processed_histogram
        )
        self.menubar.add_cascade(label="Análise", menu=analysis_menu)