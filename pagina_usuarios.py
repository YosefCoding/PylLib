# pagina_usuarios.py
# modulo para registrar a los alumnos o lectores de la biblioteca

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                               QPushButton, QTableWidget, QTableWidgetItem,
                               QLineEdit, QMessageBox, QHeaderView, QInputDialog)
from database import conectar_supabase

class PaginaUsuarios(QWidget):
    def __init__(self, datos_usuario):
        super().__init__()
        self.usuario_sesion = datos_usuario
        self.construir_ui()
        self.cargar_usuarios()

    def construir_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(20)

        lbl_titulo = QLabel("Gestión de Lectores")
        lbl_titulo.setStyleSheet("font-size: 18px; font-weight: bold; color: white;")
        layout.addWidget(lbl_titulo)

        # formulario para agregar un lector nuevo
        layout_form = QHBoxLayout()
        
        self.input_nombre = QLineEdit()
        self.input_nombre.setPlaceholderText("Nombre completo del alumno")
        
        self.input_email = QLineEdit()
        self.input_email.setPlaceholderText("Correo electrónico")
        
        btn_agregar = QPushButton("Agregar Lector")
        btn_agregar.clicked.connect(self.agregar_usuario)

        layout_form.addWidget(self.input_nombre)
        layout_form.addWidget(self.input_email)
        layout_form.addWidget(btn_agregar)
        
        layout.addLayout(layout_form)

        # tabla de lectores
        self.tabla = QTableWidget()
        self.tabla.setColumnCount(4) 
        self.tabla.setHorizontalHeaderLabels(["No.", "ID Oculto", "Nombre", "Correo"])
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        # ocultamos el id real igual que en los libros
        self.tabla.setColumnHidden(1, True)
        
        layout.addWidget(self.tabla)

        # boton de eliminar con seguridad
        self.btn_eliminar = QPushButton("Eliminar Lector Seleccionado")
        self.btn_eliminar.setStyleSheet("background-color: #ef4444; color: white; font-weight: bold;")
        self.btn_eliminar.clicked.connect(self.eliminar_usuario)
        layout.addWidget(self.btn_eliminar)

    def cargar_usuarios(self):
        # trae los lectores de la base de datos
        try:
            cliente = conectar_supabase()
            respuesta = cliente.table("usuarios").select("*").order("id").execute()
            datos = respuesta.data

            self.tabla.setRowCount(len(datos))
            
            for fila_idx, usuario in enumerate(datos):
                self.tabla.setItem(fila_idx, 0, QTableWidgetItem(str(fila_idx + 1)))
                self.tabla.setItem(fila_idx, 1, QTableWidgetItem(str(usuario['id'])))
                self.tabla.setItem(fila_idx, 2, QTableWidgetItem(usuario['nombre']))
                self.tabla.setItem(fila_idx, 3, QTableWidgetItem(usuario['email'])) 
                
        except Exception as e:
            print(f"error al cargar usuarios: {e}")

    def agregar_usuario(self):
        nombre = self.input_nombre.text().strip()
        email = self.input_email.text().strip()

        if not nombre:
            QMessageBox.warning(self, "Atención", "El nombre del alumno es obligatorio.")
            return

        try:
            cliente = conectar_supabase()
            nuevo_usuario = {
                "nombre": nombre,
                "email": email
            }
            cliente.table("usuarios").insert(nuevo_usuario).execute()

            QMessageBox.information(self, "Éxito", "Lector registrado correctamente.")
            
            self.input_nombre.clear()
            self.input_email.clear()
            self.cargar_usuarios()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"no se pudo guardar el lector: {e}")

    def eliminar_usuario(self):
        fila_actual = self.tabla.currentRow()
        if fila_actual == -1:
            QMessageBox.warning(self, "Atención", "Selecciona un lector de la tabla primero.")
            return

        id_usuario_real = self.tabla.item(fila_actual, 1).text()
        nombre_usuario = self.tabla.item(fila_actual, 2).text()

        # validacion de admin
        if self.usuario_sesion['rol'] != 'admin':
            password, ok = QInputDialog.getText(
                self, "Seguridad", 
                "Esta acción requiere permisos de Administrador.\nIngresa la contraseña:",
                QLineEdit.Password
            )
            if not ok or password != "admin123":
                QMessageBox.critical(self, "Denegado", "Contraseña incorrecta. Acción cancelada.")
                return

        confirmacion = QMessageBox.question(
            self, "Confirmar", f"¿Seguro que quieres borrar a '{nombre_usuario}'?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if confirmacion == QMessageBox.Yes:
            try:
                cliente = conectar_supabase()
                cliente.table("usuarios").delete().eq("id", id_usuario_real).execute()
                QMessageBox.information(self, "Éxito", "El lector se eliminó correctamente.")
                self.cargar_usuarios()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"no se pudo eliminar: {e}")