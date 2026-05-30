# pagina_dashboard.py
# Página de inicio con resumen ejecutivo del estado de la biblioteca

# pagina_dashboard.py
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QFrame, QTableWidget, QTableWidgetItem, QHeaderView)
from PySide6.QtCore import Qt
from database import conectar_supabase

class PaginaDashboard(QWidget):
    def __init__(self, datos_usuario):
        super().__init__()
        self.usuario_sesion = datos_usuario
        self.construir_ui()
        self.cargar_datos()

    def construir_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(20)

        # Saludo formal
        lbl_bienvenida = QLabel(f"Bienvenido al Sistema, {self.usuario_sesion['nombre_completo']}")
        lbl_bienvenida.setStyleSheet("font-size: 24px; font-weight: bold; color: white;")
        layout.addWidget(lbl_bienvenida)

        # Panel de tarjetas resumen
        self.layout_resumen = QHBoxLayout()
        self.lbl_total_libros = self.crear_tarjeta("Libros Totales", "Cargando...")
        self.lbl_prestamos_activos = self.crear_tarjeta("Préstamos Activos", "Cargando...")
        self.lbl_usuarios = self.crear_tarjeta("Total Lectores", "Cargando...")

        #tablas de libros en resumen
        self.tabla = QTableWidget()
        self.tabla.setColumnCount(5)
        self.tabla.setHorizontalHeaderLabels(["Título", "Autor", "Género", "Estado", "Prestado a"])
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.tabla)
        
        layout.addLayout(self.layout_resumen)
        layout.addStretch()

    def crear_tarjeta(self, titulo, valor):
        frame = QFrame()
        frame.setStyleSheet("background-color: #1a1f2e; border-radius: 10px; padding: 20px; border: 1px solid #374151;")
        lay = QVBoxLayout(frame)
        lbl_tit = QLabel(titulo)
        lbl_tit.setStyleSheet("color: #9ca3af; font-size: 14px;")
        lbl_val = QLabel(valor)
        lbl_val.setStyleSheet("font-size: 28px; font-weight: bold; color: white;")
        lay.addWidget(lbl_tit)
        lay.addWidget(lbl_val)
        self.layout_resumen.addWidget(frame)
        return lbl_val

    def cargar_datos(self):
        try:
            cliente = conectar_supabase()
            # Consultas rápidas para el dashboard
            libros = cliente.table("libros").select("id", count='exact').execute()
            prestamos = cliente.table("prestamos").select("id", count='exact').eq("activo", True).execute()
            usuarios = cliente.table("usuarios").select("id", count='exact').execute()

            self.lbl_total_libros.setText(str(libros.count))
            self.lbl_prestamos_activos.setText(str(prestamos.count))
            self.lbl_usuarios.setText(str(usuarios.count))

            res = cliente.table("libros").select("*, prestamos(usuarios(nombre))").execute()
            libros = res.data
            
            self.tabla.setRowCount(len(libros))
            for i, libro in enumerate(libros):
                self.tabla.setItem(i, 0, QTableWidgetItem(libro['titulo']))
                self.tabla.setItem(i, 1, QTableWidgetItem(libro['autor']))
                self.tabla.setItem(i, 2, QTableWidgetItem(libro['genero']))
                
                # Lógica de color
                if libro['disponible']:
                    estado = "Disponible"
                    prestador = "-"
                    color = Qt.green
                else:
                    estado = "Prestado"
                    # Obtenemos el nombre del usuario de la relación
                    prestador = libro['prestamos'][0]['usuarios']['nombre'] if libro['prestamos'] else "N/A"
                    color = Qt.red
                
                item_estado = QTableWidgetItem(estado)
                item_estado.setForeground(color)
                self.tabla.setItem(i, 3, item_estado)
                self.tabla.setItem(i, 4, QTableWidgetItem(prestador))
            
        except Exception as e:
            print(f"Error cargando dashboard: {e}")