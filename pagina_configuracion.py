# pagina_configuracion.py
# pagina para configurar opciones generales de la biblioteca

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QPushButton, QLineEdit, QFrame, QMessageBox)
from database import conectar_supabase # Usamos tu conexión centralizada

class PaginaConfiguracion(QWidget):
    def __init__(self, datos_usuario):
        super().__init__()
        self.usuario_sesion = datos_usuario
        self.construir_ui()
        self.cargar_valores()

    def construir_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(20)

        lbl_titulo = QLabel("Configuración del Sistema y Políticas")
        lbl_titulo.setStyleSheet("font-size: 18px; font-weight: bold; color: white;")
        layout.addWidget(lbl_titulo)

        # --- SECCIÓN 1: SEGURIDAD DEL ADMIN ---
        frame_seguridad = QFrame()
        frame_seguridad.setStyleSheet("background-color: #1a1f2e; border-radius: 8px; padding: 15px;")
        layout_seguridad = QVBoxLayout(frame_seguridad)
        
        lbl_seguridad = QLabel("Seguridad del Panel Administrativo")
        lbl_seguridad.setStyleSheet("font-weight: bold; color: #3b82f6; font-size: 14px;")
        layout_seguridad.addWidget(lbl_seguridad)

        self.input_pass = QLineEdit()
        self.input_pass.setPlaceholderText("Nueva contraseña de acceso restringido")
        self.input_pass.setEchoMode(QLineEdit.Password)
        self.input_pass.setStyleSheet("background-color: #111827; color: white; padding: 6px;")
        layout_seguridad.addWidget(self.input_pass)

        btn_guardar_pass = QPushButton("Actualizar Contraseña de Paso")
        btn_guardar_pass.setStyleSheet("background-color: #10b981; color: white; font-weight: bold; padding: 6px;")
        btn_guardar_pass.clicked.connect(self.guardar_contrasena)
        layout_seguridad.addWidget(btn_guardar_pass)
        
        layout.addWidget(frame_seguridad)

        # --- SECCIÓN 2: POLÍTICAS DE PRÉSTAMO ---
        frame_politicas = QFrame()
        frame_politicas.setStyleSheet("background-color: #1a1f2e; border-radius: 8px; padding: 15px;")
        layout_politicas = QVBoxLayout(frame_politicas)
        
        lbl_politicas = QLabel("Políticas Globales de Préstamo")
        lbl_politicas.setStyleSheet("font-weight: bold; color: #3b82f6; font-size: 14px;")
        layout_politicas.addWidget(lbl_politicas)

        layout_h = QHBoxLayout()
        layout_h.addWidget(QLabel("Días vigentes para devolución:"))
        self.input_dias = QLineEdit()
        self.input_dias.setPlaceholderText("Ej. 7")
        self.input_dias.setStyleSheet("background-color: #111827; color: white; padding: 6px; max-width: 80px;")
        layout_h.addWidget(self.input_dias)
        layout_politicas.addLayout(layout_h)

        btn_guardar_dias = QPushButton("Guardar Política de Tiempo")
        btn_guardar_dias.setStyleSheet("background-color: #10b981; color: white; font-weight: bold; padding: 6px;")
        btn_guardar_dias.clicked.connect(self.guardar_politica_dias)
        layout_politicas.addWidget(btn_guardar_dias)

        layout.addWidget(frame_politicas)
        layout.addStretch()

    def cargar_valores(self):
        try:
            cliente = conectar_supabase()
            # Intentamos traer la configuración de días vigentes desde la tabla
            res = cliente.table("configuracion").select("*").eq("clave", "dias_prestamo").execute()
            if res.data:
                self.input_dias.setText(res.data[0]['valor'])
            else:
                self.input_dias.setText("7") # Valor por defecto si no existe en la nube
        except Exception as e:
            print(f"Error al cargar valores de configuración: {e}")

    def guardar_contrasena(self):
        nueva_pass = self.input_pass.text().strip()
        if not nueva_pass:
            QMessageBox.warning(self, "Atención", "La contraseña no puede estar vacía.")
            return
            
        try:
            cliente = conectar_supabase()
            # Hacemos un upsert para actualizar o insertar la clave de seguridad en la nube
            cliente.table("configuracion").upsert({"clave": "password_admin", "valor": nueva_pass}).execute()
            QMessageBox.information(self, "Éxito", "Contraseña del panel administrativo actualizada en la nube.")
            self.input_pass.clear()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo guardar la contraseña: {e}")

    def guardar_politica_dias(self):
        dias = self.input_dias.text().strip()
        if not dias.isdigit():
            QMessageBox.warning(self, "Atención", "Por favor ingresa un número de días válido.")
            return
            
        try:
            cliente = conectar_supabase()
            cliente.table("configuracion").upsert({"clave": "dias_prestamo", "valor": dias}).execute()
            QMessageBox.information(self, "Éxito", "Política de días de préstamo actualizada correctamente.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo guardar la política: {e}")