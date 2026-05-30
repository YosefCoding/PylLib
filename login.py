# login.py
import sys
from PySide6.QtWidgets import (QApplication, QDialog, QVBoxLayout, QLabel, 
                               QLineEdit, QPushButton, QMessageBox)
from PySide6.QtCore import Qt

# Conexión a la base de datos
from database import conectar_supabase

class PantallaLogin(QDialog):
    def __init__(self):
        super().__init__()
        self.usuario_autenticado = None 
        self.configurar_ventana()

    def configurar_ventana(self):
        self.setWindowTitle("PyLib - Inicio de Sesión")
        self.setFixedSize(350, 250) # Tamaño fijo para que no se pueda maximizar

        #diseño
        #vertical
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(15)

        #Etiquetas y cuadros de texto
        lbl_instruccion = QLabel("Ingresa tus credenciales para continuar")
        lbl_instruccion.setAlignment(Qt.AlignCenter)
        
        self.input_usuario = QLineEdit()
        self.input_usuario.setPlaceholderText("Usuario")
        
        self.input_password = QLineEdit()
        self.input_password.setPlaceholderText("Contraseña")
        self.input_password.setEchoMode(QLineEdit.Password) 

        # Botón inicio de sesión
        btn_ingresar = QPushButton("Iniciar Sesión")
        btn_ingresar.clicked.connect(self.validar_credenciales)

        layout.addWidget(lbl_instruccion)
        layout.addWidget(self.input_usuario)
        layout.addWidget(self.input_password)
        layout.addWidget(btn_ingresar)

    #se conecta a la base de datos para verificar el nombre y contraseña
    def validar_credenciales(self):
        usuario = self.input_usuario.text().strip()
        password = self.input_password.text().strip()

        #evita que se envíen campos vacíos
        if not usuario or not password:
            QMessageBox.warning(self, "Atención", "Por favor, llena ambos campos.")
            return

        try:
            # Conexion a la base de datos
            cliente = conectar_supabase()
            if not cliente:
                QMessageBox.critical(self, "Error", "No hay conexión a la base de datos.")
                return

            # checa tabla de usuarios
            respuesta = cliente.table("usuarios_sistema")\
                               .select("*")\
                               .eq("username", usuario)\
                               .eq("password", password)\
                               .execute()

            # Si existe el usuario entra
            if respuesta.data:
                self.usuario_autenticado = respuesta.data[0]
                QMessageBox.information(self, "Éxito", f"Bienvenido, {self.usuario_autenticado['nombre_completo']}")
                self.accept()
            #sino muestra el mensaje de denegacion
            else:
                QMessageBox.warning(self, "Denegado", "Usuario o contraseña incorrectos.")

        except Exception as e:
            QMessageBox.critical(self, "Error de Sistema", f"Ocurrió un error: {e}")

#prueba de conexion
if __name__ == "__main__":
    app = QApplication(sys.argv)
    ventana = PantallaLogin()
    if ventana.exec() == QDialog.Accepted:
        print("Bienvenido")
    else:
        print("Se cerró la ventana de login.")