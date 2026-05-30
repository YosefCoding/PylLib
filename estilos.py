# estilos.py

ESTILO_GLOBAL = """
/* Fondo general de la ventana */
QMainWindow, QWidget {
    background-color: #0f1117;
    color: #e2e8f0;
    font-family: Arial, sans-serif;
    font-size: 13px;
}

/* Diseño del panel lateral (Sidebar) */
#sidebar {
    background-color: #111827;
    border-right: 1px solid #1f2937;
    min-width: 200px;
    max-width: 200px;
}

/* Diseño de los botones del menú */
QPushButton {
    background-color: #1f2937;
    color: #ffffff;
    border: none;
    padding: 10px;
    border-radius: 5px;
    margin-bottom: 5px;
}

QPushButton:hover {
    background-color: #3b82f6;
}

/* Cajas de texto (Inputs) */
QLineEdit {
    background-color: #1a1f2e;
    border: 1px solid #374151;
    border-radius: 5px;
    padding: 8px;
    color: white;
}
"""