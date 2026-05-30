# main.py
# Menu principal de la biblioteca

import sys
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, 
                               QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QStackedWidget, QDialog)
from PySide6.QtCore import Qt

#uso del archivo login para que inicie sesión y luego mostrar el menú principal
from login import PantallaLogin
from estilos import ESTILO_GLOBAL
from pagina_libros import PaginaLibros #importamos la pagina de libros
from pagina_usuarios import PaginaUsuarios 
from pagina_prestamos import PaginaPrestamos 
from pagina_estadisticas import PaginaEstadisticas
from pagina_configuracion import PaginaConfiguracion
from pagina_dashboard import PaginaDashboard


class VentanaPrincipal(QMainWindow):
    def __init__(self, datos_usuario):
        super().__init__()
        #Guarda el usuario que inicio sesion
        self.usuario_sesion = datos_usuario 
        
        self.setWindowTitle(f"PyLib - Sistema de Biblioteca | Usuario: {self.usuario_sesion['nombre_completo']}")
        self.setMinimumSize(900, 600)

        #estructura de la ventana principal
        # central
        widget_central = QWidget()
        self.setCentralWidget(widget_central)
        layout_raiz = QHBoxLayout(widget_central)
        layout_raiz.setContentsMargins(0, 0, 0, 0)
        layout_raiz.setSpacing(0)

        # panel de menu
        self.sidebar = QWidget()
        self.sidebar.setObjectName("sidebar")
        layout_sidebar = QVBoxLayout(self.sidebar)
        layout_sidebar.setContentsMargins(15, 20, 15, 20)

        lbl_logo = QLabel("PyLib UPSLP")
        lbl_logo.setStyleSheet("font-size: 20px; font-weight: bold; color: white;")
        
        lbl_rol = QLabel(f"Rol: {self.usuario_sesion['rol'].upper()}")
        lbl_rol.setStyleSheet("color: #6b7280; font-size: 11px; margin-bottom: 20px;")

        self.btn_dashboard = QPushButton("Inicio")
        self.btn_libros = QPushButton("Inventario de Libros")
        self.btn_usuarios = QPushButton("Lectores")
        self.btn_prestamos = QPushButton("Préstamos")
        self.btn_estadisticas = QPushButton("Estadísticas")
        #self.btn_configuracion = QPushButton("Configuración")

        #essto es para ordenar el menu
        layout_sidebar.addWidget(lbl_logo)
        layout_sidebar.addWidget(lbl_rol)
        layout_sidebar.addWidget(self.btn_dashboard)
        layout_sidebar.addWidget(self.btn_libros)
        layout_sidebar.addWidget(self.btn_usuarios)
        layout_sidebar.addWidget(self.btn_prestamos)
        layout_sidebar.addWidget(self.btn_estadisticas)
        #layout_sidebar.addWidget(self.btn_configuracion) 

        #area principal donde aparecen los contenidos de cada pagina enlazada al menu
        self.area_central = QStackedWidget()
        
        #paginas
        self.pag_inicio = PaginaDashboard(self.usuario_sesion)
        layout_inicio = QVBoxLayout(self.pag_inicio)
        lbl_bienvenida = QLabel("Bienvenido al sistema. Selecciona una opción del menú lateral.")
        lbl_bienvenida.setAlignment(Qt.AlignCenter)
        lbl_bienvenida.setStyleSheet("font-size: 18px;")
        layout_inicio.addWidget(lbl_bienvenida)

        self.pag_libros = PaginaLibros(self.usuario_sesion) 
        self.pag_usuarios = PaginaUsuarios(self.usuario_sesion)
        self.pag_prestamos = PaginaPrestamos(self.usuario_sesion)
        self.pag_estadisticas = PaginaEstadisticas(self.usuario_sesion)
        #self.pag_configuracion = PaginaConfiguracion(self.usuario_sesion)

        self.area_central.addWidget(self.pag_inicio)
        self.area_central.addWidget(self.pag_libros)
        self.area_central.addWidget(self.pag_usuarios)
        self.area_central.addWidget(self.pag_prestamos)
        self.area_central.addWidget(self.pag_estadisticas)
        #self.area_central.addWidget(self.pag_configuracion)   
        # junta area central y el menu lateral
        layout_raiz.addWidget(self.sidebar)
        layout_raiz.addWidget(self.area_central, 1)

        #conexiones de botones (ACTUALIZADAS PARA REFRESCAR)
        self.btn_dashboard.clicked.connect(lambda: self.cambiar_pagina(self.pag_inicio))
        self.btn_libros.clicked.connect(lambda: self.cambiar_pagina(self.pag_libros))
        self.btn_usuarios.clicked.connect(lambda: self.cambiar_pagina(self.pag_usuarios))
        self.btn_prestamos.clicked.connect(lambda: self.cambiar_pagina(self.pag_prestamos))
        self.btn_estadisticas.clicked.connect(lambda: self.cambiar_pagina(self.pag_estadisticas))

    # funcion nueva para refrescar las tablas antes de mostrarlas
    def cambiar_pagina(self, pagina):
        if pagina == self.pag_libros:
            self.pag_libros.cargar_libros()
        elif pagina == self.pag_usuarios:
            self.pag_usuarios.cargar_usuarios()
        elif pagina == self.pag_prestamos:
            self.pag_prestamos.cargar_datos_combo()
            self.pag_prestamos.cargar_prestamos()
        elif pagina == self.pag_inicio:
            self.pag_inicio.cargar_datos()
        elif pagina == self.pag_estadisticas:
            self.pag_estadisticas.cargar_datos()
        self.area_central.setCurrentWidget(pagina)
        


#abre la pagina principañ (VERSIÓN CON DEBUG)
def iniciar_aplicacion():
    try:
        app = QApplication(sys.argv)
        app.setStyle("Fusion")
        app.setStyleSheet(ESTILO_GLOBAL)

        login = PantallaLogin()
        
        if login.exec() == QDialog.Accepted:
            ventana = VentanaPrincipal(login.usuario_autenticado)
            ventana.show()
            sys.exit(app.exec())
        else:
            print("=> Se cerró la ventana de Login.")
            
    except Exception as e:
        print(f"\n¡ERROR FATAL OCULTO!: {e}")
        input("Presiona Enter para continuar...") 

if __name__ == "__main__":
    iniciar_aplicacion()