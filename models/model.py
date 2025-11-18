import cv2
from PIL import Image, ImageTk
import numpy as np

class Model:
    def __init__(self):
        self.image = None
        self.original = None

    # Função auxiliar para tons de cinza
    def _to_gray(self, image):
        if image is None:
            return None
        # Converte para tons de cinza se for colorida (3 canais)
        if len(image.shape) == 3:
            return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return image

    # ========== Gerenciamento de Imagens ==========
    def load_image(self, path):
        self.image = cv2.imread(path)
        if self.image is None:
            return None
        self.original = self.image.copy()
        return self.to_tk_image(self.image)

    def save_image(self, path):
        if self.image is not None:
            cv2.imwrite(path, self.image)

    def reset_image(self):
        if self.original is not None:
            self.image = self.original.copy()
            return self.to_tk_image(self.image)

    # ========== Conversão de Sistemas de Cores ==========
    def convert_to_gray(self):
        if self.image is None:
            return None
        gray = self._to_gray(self.image)
        self.image = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
        return self.to_tk_image(self.image)

    def convert_to_hsv(self):
        if self.image is None:
            return None
        hsv = cv2.cvtColor(self.image, cv2.COLOR_BGR2HSV)
        self.image = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
        return self.to_tk_image(self.image)
        
    def convert_to_lab(self):
        if self.image is None:
            return None
        lab = cv2.cvtColor(self.image, cv2.COLOR_BGR2LAB)
        self.image = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
        return self.to_tk_image(self.image)

    def convert_to_cmyk(self):
        if self.image is None:
            return None
        rgb = cv2.cvtColor(self.image, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(rgb)
        cmyk_img = pil_img.convert('CMYK')
        rgb_back = cmyk_img.convert('RGB')
        numpy_rgb = np.array(rgb_back)
        self.image = cv2.cvtColor(numpy_rgb, cv2.COLOR_RGB2BGR)
        return self.to_tk_image(self.image)

    # ========== Histograma e Brilho/Contraste ==========
    def equalize_histogram(self):
        if self.image is None:
            return None
        gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
        equalized = cv2.equalizeHist(gray)
        self.image = cv2.cvtColor(equalized, cv2.COLOR_GRAY2BGR)
        return self.to_tk_image(self.image)
        
    def adjust_brightness_contrast(self, alpha, beta):
        if self.original is None:
            return None
        alpha = float(alpha)
        beta = int(beta)
        # Aplica a fórmula: nova_imagem = alpha * original + beta
        self.image = cv2.convertScaleAbs(self.original, alpha=alpha, beta=beta)
        return self.to_tk_image(self.image)

    # ========== Limiarização ==========
    def apply_thresholding(self, threshold_value, method=cv2.THRESH_BINARY):
        if self.original is None:
            return None
        gray = self._to_gray(self.original)
        _, binary = cv2.threshold(gray, threshold_value, 255, method)
        self.image = cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR)
        return self.to_tk_image(self.image)
        
    def apply_threshold_otsu(self):
        if self.original is None:
            return None
        gray = self._to_gray(self.original)
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        self.image = cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR)
        return self.to_tk_image(self.image)

    def apply_multi_thresholding(self, n_levels):
        if self.original is None:
            return None
        gray = self._to_gray(self.original)
        level_size = 256 / n_levels
        levels = np.arange(n_levels + 1) * level_size
        levels[-1] = 256
        quantized_indices = np.digitize(gray, levels[:-1]) - 1
        quantized = levels[quantized_indices]
        quantized = quantized.astype(np.uint8)
        self.image = cv2.cvtColor(quantized, cv2.COLOR_GRAY2BGR)
        return self.to_tk_image(self.image)
        
    # ========== Detecção de Bordas (Edge Detection) ==========
    def apply_sobel(self):
        if self.image is None:
            return None
        gray = self._to_gray(self.image)
        # Aplica Sobel em X e Y
        sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=5)
        sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=5)
        # Combina e converte para uint8 para exibição
        sobel_combined = cv2.magnitude(sobelx, sobely)
        sobel_combined = cv2.convertScaleAbs(sobel_combined)
        self.image = cv2.cvtColor(sobel_combined, cv2.COLOR_GRAY2BGR)
        return self.to_tk_image(self.image)
        
    def apply_laplacian(self):
        if self.image is None:
            return None
        gray = self._to_gray(self.image)
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        laplacian_abs = cv2.convertScaleAbs(laplacian)
        self.image = cv2.cvtColor(laplacian_abs, cv2.COLOR_GRAY2BGR)
        return self.to_tk_image(self.image)
        
    def apply_canny(self):
        if self.image is None:
            return None
        gray = self._to_gray(self.image)
        # Parâmetros de Canny
        edges = cv2.Canny(gray, 100, 200)
        self.image = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
        return self.to_tk_image(self.image)

    # ========== Filtros Customizados ==========
    def apply_custom_filter(self, kernel):
        if self.image is None:
            return None
        
        # Converte a lista de listas (kernel) em uma matriz NumPy float32
        kernel_np = np.array(kernel, dtype=np.float32)
        
        # Aplica a convolução
        self.image = cv2.filter2D(self.image, -1, kernel_np)
        
        return self.to_tk_image(self.image)

    # ========== Conversão para View ==========
    def to_tk_image(self, cv_image):
        rgb = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(rgb)
        return ImageTk.PhotoImage(img)

    # ========== Funções de Histograma (Dados) ==========
    def generate_histogram_data(self, image_type='current'):
        img_to_analyze = self.image if image_type == 'current' else self.original
        
        if img_to_analyze is None:
            return np.zeros(256) 
        
        gray = self._to_gray(img_to_analyze)

        hist = cv2.calcHist([gray], [0], None, [256], [0, 256])
        return hist.flatten()

    def generate_equalized_histogram_data(self):
        if self.image is None:
            return np.zeros(256)
        
        gray = self._to_gray(self.image)
        equalized_gray = cv2.equalizeHist(gray)
        hist_equalized = cv2.calcHist([equalized_gray], [0], None, [256], [0, 256])
        return hist_equalized.flatten()