# pagina_prestamos.py
# modulo para hacer los prestamos de libros a los alumnos y gestionar devoluciones

import datetime
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                               QPushButton, QTableWidget, QTableWidgetItem,
                               QMessageBox, QHeaderView, QComboBox)
from database import conectar_supabase

class PaginaPrestamos(QWidget):
    def __init__(self, datos_usuario):
        super().__init__()
        self.usuario_sesion = datos_usuario
        self.construir_ui()
        self.cargar_datos_combo()
        self.cargar_prestamos()

    def construir_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(20)

        lbl_titulo = QLabel("Registro de Préstamos y Devoluciones")
        lbl_titulo.setStyleSheet("font-size: 18px; font-weight: bold; color: white;")
        layout.addWidget(lbl_titulo)

        # panel para hacer un prestamo nuevo
        layout_form = QHBoxLayout()
        
        # listas desplegables para elegir que libro y a quien se le presta
        self.combo_libros = QComboBox()
        self.combo_libros.setStyleSheet("background-color: #1a1f2e; color: white; padding: 6px;")
        
        self.combo_usuarios = QComboBox()
        self.combo_usuarios.setStyleSheet("background-color: #1a1f2e; color: white; padding: 6px;")

        btn_prestar = QPushButton("Registrar Préstamo")
        btn_prestar.clicked.connect(self.registrar_prestamo)

        layout_form.addWidget(QLabel("Libro Disponible:"))
        layout_form.addWidget(self.combo_libros, 1)
        layout_form.addWidget(QLabel("Lector:"))
        layout_form.addWidget(self.combo_usuarios, 1)
        layout_form.addWidget(btn_prestar)
        
        layout.addLayout(layout_form)

        # tabla para ver el historial de prestamos
        self.tabla = QTableWidget()
        self.tabla.setColumnCount(7) 
        self.tabla.setHorizontalHeaderLabels(["No.", "ID Oculto", "Libro", "Lector", "Fecha Préstamo", "Fecha Devolución", "Estado"])
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        # ocultamos el ID real y la fecha de devolucion la hacemos mas chica
        self.tabla.setColumnHidden(1, True)
        
        layout.addWidget(self.tabla)

        # boton para cuando el alumno regresa el libro
        self.btn_devolver = QPushButton("Registrar Devolución del Libro Seleccionado")
        self.btn_devolver.setStyleSheet("background-color: #3b82f6; color: white; font-weight: bold; padding: 8px;")
        self.btn_devolver.clicked.connect(self.devolver_libro)
        layout.addWidget(self.btn_devolver)

    def cargar_datos_combo(self):
        # llena las listas desplegables con los datos de las otras tablas
        self.combo_libros.clear()
        self.combo_usuarios.clear()
        
        try:
            cliente = conectar_supabase()
            
            # solo traemos los libros que esten disponibles (disponible = True)
            res_libros = cliente.table("libros").select("id, titulo").eq("disponible", True).execute()
            for libro in res_libros.data:
                # guardamos el titulo a la vista, pero escondemos su ID real en el userData
                self.combo_libros.addItem(libro['titulo'], userData=libro['id'])
                
            res_usuarios = cliente.table("usuarios").select("id, nombre").execute()
            for usuario in res_usuarios.data:
                self.combo_usuarios.addItem(usuario['nombre'], userData=usuario['id'])
                
        except Exception as e:
            print(f"error al cargar combos: {e}")

    def cargar_prestamos(self):
        # trae todos los prestamos cruzando datos con libros y usuarios
        try:
            cliente = conectar_supabase()
            # el select trae los nombres en vez de solo los numeros de id (Inner Join)
            respuesta = cliente.table("prestamos").select("id, fecha_prestamo, fecha_devolucion, activo, libros(id, titulo), usuarios(nombre)").order("id").execute()
            datos = respuesta.data

            self.tabla.setRowCount(len(datos))
            
            for fila_idx, p in enumerate(datos):
                self.tabla.setItem(fila_idx, 0, QTableWidgetItem(str(fila_idx + 1)))
                self.tabla.setItem(fila_idx, 1, QTableWidgetItem(str(p['id'])))
                
                # sacamos los nombres de los diccionarios anidados
                titulo = p['libros']['titulo'] if p.get('libros') else "Libro Borrado"
                lector = p['usuarios']['nombre'] if p.get('usuarios') else "Lector Borrado"
                
                self.tabla.setItem(fila_idx, 2, QTableWidgetItem(titulo))
                self.tabla.setItem(fila_idx, 3, QTableWidgetItem(lector))
                self.tabla.setItem(fila_idx, 4, QTableWidgetItem(str(p['fecha_prestamo'])))
                
                fecha_dev = str(p['fecha_devolucion']) if p['fecha_devolucion'] else "Pendiente"
                self.tabla.setItem(fila_idx, 5, QTableWidgetItem(fecha_dev))
                
                estado = "ACTIVO" if p['activo'] else "Devuelto"
                self.tabla.setItem(fila_idx, 6, QTableWidgetItem(estado))
                
        except Exception as e:
            print(f"error al cargar prestamos: {e}")

    def registrar_prestamo(self):
        # saca el id oculto de la opcion seleccionada
        id_libro = self.combo_libros.currentData()
        id_usuario = self.combo_usuarios.currentData()

        if not id_libro or not id_usuario:
            QMessageBox.warning(self, "Atención", "No hay libros disponibles o falta seleccionar lector.")
            return

        try:
            cliente = conectar_supabase()
            # 1. guardamos el registro en prestamos
            nuevo_prestamo = {
                "id_libro": id_libro,
                "id_usuario": id_usuario,
                "activo": True
            }
            cliente.table("prestamos").insert(nuevo_prestamo).execute()

            # 2. actualizamos el libro a NO disponible
            cliente.table("libros").update({"disponible": False}).eq("id", id_libro).execute()

            QMessageBox.information(self, "Éxito", "Préstamo registrado. El libro ya no aparecerá como disponible.")
            
            # refrescamos todo
            self.cargar_datos_combo()
            self.cargar_prestamos()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"no se pudo registrar: {e}")

    def devolver_libro(self):
        fila_actual = self.tabla.currentRow()
        if fila_actual == -1:
            QMessageBox.warning(self, "Atención", "Selecciona un préstamo de la tabla.")
            return

        estado = self.tabla.item(fila_actual, 6).text()
        if estado == "Devuelto":
            QMessageBox.information(self, "Aviso", "Este libro ya fue devuelto anteriormente.")
            return

        id_prestamo_real = self.tabla.item(fila_actual, 1).text()

        confirmacion = QMessageBox.question(
            self, "Confirmar Devolución", "¿El alumno está regresando este libro?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if confirmacion == QMessageBox.Yes:
            try:
                cliente = conectar_supabase()
                # 1. Buscamos que libro era para regresarlo a disponible
                res = cliente.table("prestamos").select("id_libro").eq("id", id_prestamo_real).execute()
                id_libro = res.data[0]['id_libro']

                # 2. Actualizamos el prestamo para apagarlo y ponerle fecha de hoy
                hoy = datetime.date.today().isoformat()
                cliente.table("prestamos").update({"activo": False, "fecha_devolucion": hoy}).eq("id", id_prestamo_real).execute()

                # 3. Regresamos el libro a disponible en el inventario
                cliente.table("libros").update({"disponible": True}).eq("id", id_libro).execute()

                QMessageBox.information(self, "Éxito", "El libro ha regresado al inventario.")
                
                self.cargar_datos_combo()
                self.cargar_prestamos()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"no se pudo procesar la devolucion: {e}")