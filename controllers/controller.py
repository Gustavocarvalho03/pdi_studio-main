from tkinter import Tk, filedialog, messagebox, Toplevel, Label, Text, Button # NOVAS IMPORTAÇÕES
from models.model import Model
from views.view import View
import cv2
import numpy as np

# NOVO: CLASSE AUXILIAR PARA O DIÁLOGO DE FILTRO CUSTOMIZADO
class CustomFilterDialog(Toplevel):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.title("Filtro de Convolução Customizado")
        self.transient(parent) # Faz a janela permanecer na frente
        
        Label(self, text="Insira a Matriz (Kernel) 3x3 ou 5x5:").pack(pady=10)
        Label(self, text="Use vírgulas (,) para separar colunas e ponto-e-vírgula (;) para separar linhas.").pack()
        
        # Campo de entrada para a matriz
        self.kernel_text = Text(self, height=5, width=30)
        self.kernel_text.insert('1.0', '0,-1,0;\n-1,5,-1;\n0,-1,0') # Exemplo de Sharpen
        self.kernel_text.pack(padx=10, pady=5)
        
        Button(self, text="Aplicar Filtro", command=self.apply_filter).pack(pady=10)

    def parse_kernel(self):
        # Tenta converter o texto inserido em uma lista de listas (matriz)
        text = self.kernel_text.get('1.0', 'end-1c').strip()
        
        try:
            rows_str = text.split(';')
            kernel = []
            
            for row_str in rows_str:
                if row_str.strip():
                    # Converte cada elemento da linha para float
                    cols = [float(c.strip()) for c in row_str.split(',')]
                    kernel.append(cols)
            
            # Valida se a matriz é retangular
            if not kernel or any(len(row) != len(kernel[0]) for row in kernel):
                 raise ValueError("A matriz deve ser retangular (ex: 3x3, 5x5).")
            
            return kernel
            
        except ValueError as e:
            messagebox.showerror("Erro de Kernel", f"Formato inválido: {e}. Certifique-se de usar apenas números, ',' e ';'.")
            return None

    def apply_filter(self):
        kernel = self.parse_kernel()
        if kernel:
            self.controller.apply_custom_filter_action(kernel)
            self.destroy()


# A CLASSE PRINCIPAL Controller
class Controller:
    def __init__(self):
        self.root = Tk()
        self.root.title("PDI Studio - Sistema Interativo de Processamento de Imagens")
        self.root.geometry("1600x900")

        self.model = Model()
        self.view = View(self.root, controller=self)

    # ========== Métodos principais ==========
    def run(self): 
        self.root.mainloop()

    def open_image(self):
        path = filedialog.askopenfilename(
            title="Selecione uma imagem",
            filetypes=[("Arquivos de imagem", "*.png;*.jpg;*.jpeg;*.bmp")]
        )
        if path:
            image = self.model.load_image(path)
            if image is not None:
                self.view.display_image(image)
                self.view.log_action(f"Imagem carregada: {path}")
                self.view.control_panel.reset_sliders()
                self.show_original_histogram() # Exibe histograma original
            else:
                messagebox.showerror("Erro", "Não foi possível carregar a imagem.")

    def save_image(self):
        if self.model.image is None:
            messagebox.showwarning("Aviso", "Nenhuma imagem carregada.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg"), ("BMP", "*.bmp")]
        )
        if path:
            self.model.save_image(path)
            self.view.log_action(f"Imagem salva em: {path}")

    def reset_image_action(self):
        result = self.model.reset_image()
        if result is not None:
            self.view.display_image(result)
            self.view.log_action("Imagem restaurada para o estado original.")
            self.view.control_panel.reset_sliders()
            self.show_original_histogram() # Atualiza o histograma
        else:
            messagebox.showwarning("Aviso", "Nenhuma imagem carregada para resetar.")

    # ========== Métodos Auxiliares de PDI (Log e Aviso) ==========
    def _handle_pdi_result(self, result, success_message):
        if result is not None:
            self.view.display_image(result)
            self.view.log_action(success_message)
            self.show_processed_histogram() # Atualiza o histograma processado
        else:
            messagebox.showwarning("Aviso", "Nenhuma imagem carregada.")

    # ========== Conversões e Equalização ==========
    def apply_gray(self):
        result = self.model.convert_to_gray()
        self._handle_pdi_result(result, "Conversão para tons de cinza aplicada.")
        
    def apply_equalization(self):
        result = self.model.equalize_histogram()
        self._handle_pdi_result(result, "Equalização de histograma aplicada.")
        
    def apply_hsv(self):
        result = self.model.convert_to_hsv()
        self._handle_pdi_result(result, "Conversão para HSV aplicada.")
        
    def apply_lab(self):
        result = self.model.convert_to_lab()
        self._handle_pdi_result(result, "Conversão para LAB aplicada.")
        
    def apply_cmyk(self):
        result = self.model.convert_to_cmyk()
        self._handle_pdi_result(result, "Conversão para CMYK aplicada.")
            
    # Brilho/Contraste (Slider)
    def adjust_image(self, *args):
        if self.model.original is None:
             return
        alpha, beta = self.view.control_panel.get_brightness_contrast_values()
        result = self.model.adjust_brightness_contrast(alpha, beta)
        if result is not None:
            self.view.display_image(result)
            self.show_processed_histogram() # Atualiza o histograma processado
            
    # Limiarização (Slider)
    def apply_thresholding_action(self, threshold_value):
        if self.model.original is None:
            return
        thresh_value = int(float(threshold_value)) 
        result = self.model.apply_thresholding(thresh_value)
        if result is not None:
            self.view.display_image(result)
            self.show_processed_histogram() # Atualiza o histograma processado

    # ========== Limiarização (Menu) ==========
    def apply_otsu(self):
        result = self.model.apply_threshold_otsu()
        self._handle_pdi_result(result, "Limiarização de Otsu aplicada.")

    def apply_multi_thresholding_action(self, n_levels):
        try:
            n_levels = int(n_levels)
        except ValueError:
            return

        result = self.model.apply_multi_thresholding(n_levels)
        self._handle_pdi_result(result, f"Limiarização Multissegmentada ({n_levels} tons) aplicada.")

    # ========== Detecção de Bordas (Menu Filtros) ==========
    def apply_sobel_filter(self):
        result = self.model.apply_sobel()
        self._handle_pdi_result(result, "Filtro Sobel aplicado (Detecção de Bordas).")
        
    def apply_laplacian_filter(self):
        result = self.model.apply_laplacian()
        self._handle_pdi_result(result, "Filtro Laplaciano aplicado (Detecção de Bordas).")
        
    def apply_canny_filter(self):
        result = self.model.apply_canny()
        self._handle_pdi_result(result, "Filtro Canny aplicado (Detecção de Bordas).")

    # ========== Filtros Customizados (NOVOS MÉTODOS) ==========
    def open_custom_filter_dialog(self):
        # Abre o diálogo para inserção da matriz
        if self.model.image is None:
            messagebox.showwarning("Aviso", "Nenhuma imagem carregada.")
            return
        CustomFilterDialog(self.root, self)

    def apply_custom_filter_action(self, kernel):
        # Chamado pelo diálogo CustomFilterDialog
        result = self.model.apply_custom_filter(kernel)
        
        if result is not None:
            self.view.display_image(result)
            self.view.log_action(f"Filtro Customizado aplicado (Kernel {len(kernel)}x{len(kernel[0])}).")
            self.show_processed_histogram()
        else:
            messagebox.showwarning("Aviso", "A aplicação do filtro customizado falhou.")

    # ========== Análise (Histograma) ==========
    def show_original_histogram(self):
        data = self.model.generate_histogram_data(image_type='original')
        if data is not None:
            self.view.control_panel.draw_histogram(data, "Histograma Original")
            self.view.log_action("Histograma da imagem original exibido.")
        else:
            messagebox.showwarning("Aviso", "Nenhuma imagem carregada.")

    def show_processed_histogram(self):
        data = self.model.generate_histogram_data(image_type='current')
        if data is not None:
            self.view.control_panel.draw_histogram(data, "Histograma Processado")
            self.view.log_action("Histograma da imagem processada exibido.")
        else:
            messagebox.showwarning("Aviso", "Nenhuma imagem carregada.")

    # ========== Análise de Pixel ==========
    def handle_pixel_click(self, x, y):
        if self.model.image is None:
            self.view.log_action("Nenhuma imagem carregada para análise de pixel.")
            return
        
        try:
            # O OpenCV usa (y, x) para acessar a matriz
            bgr_value = self.model.image[y, x] 
            b, g, r = int(bgr_value[0]), int(bgr_value[1]), int(bgr_value[2])
            
            pixel_bgr = np.uint8([[[b, g, r]]])
            hsv = cv2.cvtColor(pixel_bgr, cv2.COLOR_BGR2HSV)[0][0]
            lab = cv2.cvtColor(pixel_bgr, cv2.COLOR_BGR2LAB)[0][0]

            log_message = (
                f"Pixel em ({x}, {y}):\n"
                f"  RGB: ({r}, {g}, {b})\n"
                f"  HSV: ({int(hsv[0])}, {int(hsv[1])}, {int(hsv[2])})\n"
                f"  LAB: (L:{int(lab[0])}, a:{int(lab[1])}, b:{int(lab[2])})\n"
                f"  CMYK: (C, M, Y, K) - Detalhes não implementados no pixel."
            )
            self.view.log_action(log_message)

        except IndexError:
            self.view.log_action(f"Clique fora da área da imagem nas coordenadas ({x}, {y}).")
        except Exception as e:
            self.view.log_action(f"Erro ao analisar pixel: {e}")