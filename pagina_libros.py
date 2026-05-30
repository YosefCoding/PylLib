# pagina_libros.py
#muestra los libros existentes y agrega nuevos libros en la base de datos

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                               QPushButton, QTableWidget, QTableWidgetItem,
                               QLineEdit, QMessageBox, QHeaderView, QComboBox, QInputDialog)
from database import conectar_supabase


#diseño de la pagina de libros
class PaginaLibros(QWidget):
    def __init__(self, datos_usuario):
        super().__init__()
        # guardamos el usuario que inicio sesion para validar los permisos
        self.usuario_sesion = datos_usuario
        self.construir_ui()
        self.cargar_libros()

    def construir_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(20)

        lbl_titulo = QLabel("Gestión de Inventario de Libros")
        lbl_titulo.setStyleSheet("font-size: 18px; font-weight: bold; color: white;")
        layout.addWidget(lbl_titulo)

        #apartado patra agregar libros nuevos
        layout_form = QHBoxLayout()
        
        self.input_titulo = QLineEdit()
        self.input_titulo.setPlaceholderText("Título del libro")
        
        self.input_autor = QLineEdit()
        self.input_autor.setPlaceholderText("Autor")
        
        # cambiamos el cuadro de texto por una lista desplegable para los generos
        self.input_genero = QComboBox()
        self.input_genero.addItems(["Ingeniería", "Ciencias Básicas", "Programación", "Administración", "Literatura", "Otro"])
        self.input_genero.setStyleSheet("background-color: #1a1f2e; color: white; padding: 6px; border-radius: 5px;")

        btn_agregar = QPushButton("Agregar Libro")
        btn_agregar.clicked.connect(self.agregar_libro)

        layout_form.addWidget(self.input_titulo)
        layout_form.addWidget(self.input_autor)
        layout_form.addWidget(self.input_genero)
        layout_form.addWidget(btn_agregar)
        
        layout.addLayout(layout_form)

        #libros que tenemos ya almacenados (AÑADIMOS COLUMNA OCULTA PARA EL ID REAL)
        self.tabla = QTableWidget()
        self.tabla.setColumnCount(6) # Subimos a 6 columnas
        self.tabla.setHorizontalHeaderLabels(["No.", "ID Oculto", "Título", "Autor", "Género", "Estado"])
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        # TRUCO: Ocultamos la columna 1 (donde va el ID real de la base de datos)
        self.tabla.setColumnHidden(1, True)
        
        layout.addWidget(self.tabla)

        # boton para borrar un libro seleccionado de la lista
        self.btn_eliminar = QPushButton("Eliminar Libro Seleccionado")
        self.btn_eliminar.setStyleSheet("background-color: #ef4444; color: white; font-weight: bold;")
        self.btn_eliminar.clicked.connect(self.eliminar_libro)
        layout.addWidget(self.btn_eliminar)

#consulta de la tabla libros en la base de datos
    def cargar_libros(self):
        try:
            cliente = conectar_supabase()
            respuesta = cliente.table("libros").select("*").order("id").execute()
            datos = respuesta.data

            self.tabla.setRowCount(len(datos))
            
            for fila_idx, libro in enumerate(datos):
                # Columna 0: Un contador visual perfecto (1, 2, 3...)
                self.tabla.setItem(fila_idx, 0, QTableWidgetItem(str(fila_idx + 1)))
                
                # Columna 1: El ID real de la base de datos (Estará invisible)
                self.tabla.setItem(fila_idx, 1, QTableWidgetItem(str(libro['id'])))
                
                self.tabla.setItem(fila_idx, 2, QTableWidgetItem(libro['titulo']))
                self.tabla.setItem(fila_idx, 3, QTableWidgetItem(libro['autor']))
                self.tabla.setItem(fila_idx, 4, QTableWidgetItem(libro['genero'])) 
                
                estado = "Disponible" if libro['disponible'] else "Prestado"
                self.tabla.setItem(fila_idx, 5, QTableWidgetItem(estado))
                
        except Exception as e:
            print(f"Error al cargar libros: {e}")

    def agregar_libro(self):
        #toma los datos de los campos, checa que esten todos los datos y los guarda en la base de datos
        titulo = self.input_titulo.text().strip()
        autor = self.input_autor.text().strip()
        genero = self.input_genero.currentText() 

        # verificacion que no falta algun campo
        if not titulo or not autor:
            QMessageBox.warning(self, "Atención", "Por favor, llena todos los campos.")
            return

        try:
            cliente = conectar_supabase()
            #se crea el libro con los datos ingresados y se marca como disponible en automatico
            nuevo_libro = {
                "titulo": titulo,
                "autor": autor,
                "genero": genero,
                "disponible": True
            }
            #inserta el nuevo libro en la tabla de libros
            cliente.table("libros").insert(nuevo_libro).execute()

            QMessageBox.information(self, "Éxito", "Libro registrado correctamente.")
            
            # se limpian los campos y refersca la tabla para ver el libro
            self.input_titulo.clear()
            self.input_autor.clear()
            self.cargar_libros()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo guardar el libro: {e}")

    def eliminar_libro(self):
        # funcion para borrar un libro validando el rol del usuario
        fila_actual = self.tabla.currentRow()
        if fila_actual == -1:
            QMessageBox.warning(self, "Atención", "Selecciona un libro de la tabla primero.")
            return

        # Ahora sacamos el ID real de la columna 1 (la oculta)
        id_libro_real = self.tabla.item(fila_actual, 1).text()
        titulo_libro = self.tabla.item(fila_actual, 2).text()

        # si el usuario no es administrador, le pide la clave de aprobacion
        if self.usuario_sesion['rol'] != 'admin':
            password, ok = QInputDialog.getText(
                self, "Seguridad", 
                "Esta acción requiere permisos de Administrator.\nIngresa la contraseña de confirmación:",
                QLineEdit.Password
            )
            # aqui validamos con la clave por defecto del administrador local
            if not ok or password != "admin123":
                QMessageBox.critical(self, "Denegado", "Contraseña incorrecta. Acción cancelada.")
                return

        # si pasa la seguridad o es admin directo, pide confirmacion para borrar
        confirmacion = QMessageBox.question(
            self, "Confirmar", f"¿Seguro que quieres borrar '{titulo_libro}'?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if confirmacion == QMessageBox.Yes:
            try:
                cliente = conectar_supabase()
                # Borramos usando el ID real que teníamos oculto
                cliente.table("libros").delete().eq("id", id_libro_real).execute()
                QMessageBox.information(self, "Éxito", "El libro se eliminó correctamente.")
                self.cargar_libros()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"No se pudo eliminar: {e}")