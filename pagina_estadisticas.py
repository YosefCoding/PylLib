# pagina_estadisticas.py
# pagina de graficas con matplotlib, pandas y seaborn

from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from database import conectar_supabase

class PaginaEstadisticas(QWidget):
    def __init__(self, datos_usuario): 
        super().__init__()
        self.usuario_sesion = datos_usuario
        self.construir_ui()
        self.cargar_datos()

    def construir_ui(self):
        self.layout = QVBoxLayout(self)
        
        # zona de tarjetas (cumpliendo los datos del alcance)
        self.layout_tarjetas = QHBoxLayout()
        self.lbl_total = self.crear_tarjeta("Total Libros", "0")
        self.lbl_prestamos = self.crear_tarjeta("Préstamos Realizados", "0")
        
        self.layout.addLayout(self.layout_tarjetas)
        
        # zona de graficas
        self.layout_graficas = QVBoxLayout()
        self.layout.addLayout(self.layout_graficas)

    def crear_tarjeta(self, titulo, valor):
        frame = QFrame()
        frame.setStyleSheet("background-color: #111827; border-radius: 8px; padding: 15px;")
        lay = QVBoxLayout(frame)
        lbl_titulo = QLabel(titulo)
        lbl_titulo.setStyleSheet("color: #6b7280; font-size: 12px;")
        lbl_val = QLabel(valor)
        lbl_val.setStyleSheet("font-size: 22px; font-weight: bold; color: white;")
        lay.addWidget(lbl_titulo)
        lay.addWidget(lbl_val)
        self.layout_tarjetas.addWidget(frame)
        return lbl_val

    def cargar_datos(self):
        try:
            cliente = conectar_supabase()
            # traemos los datos
            libros_data = cliente.table("libros").select("*").execute().data
            prestamos_data = cliente.table("prestamos").select("*").execute().data
            
            df_libros = pd.DataFrame(libros_data)
            df_prestamos = pd.DataFrame(prestamos_data)

            # actualizamos tarjetas
            self.lbl_total.setText(str(len(df_libros)))
            self.lbl_prestamos.setText(str(len(df_prestamos)))

            # limpiar graficas viejas
            for i in reversed(range(self.layout_graficas.count())): 
                self.layout_graficas.itemAt(i).widget().deleteLater()

            # grafica usando seaborn
            fig, ax = plt.subplots(figsize=(5, 3))
            sns.countplot(data=df_libros, x='genero', ax=ax, palette='viridis', hue='genero', legend=False)
            ax.set_title("Distribución de Libros por Género")
            
            canvas = FigureCanvas(fig)
            self.layout_graficas.addWidget(canvas)
            
        except Exception as e:
            print(f"error al cargar estadisticas: {e}")