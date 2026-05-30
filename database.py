# database.py

from supabase import create_client, Client

SUPABASE_URL = "https://yvnjsbmmoqeynguxctci.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inl2bmpzYm1tb3FleW5ndXhjdGNpIiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODAxMDY2MDMsImV4cCI6MjA5NTY4MjYwM30.UZTUUVKqtYRkcaOhibm9ze251yqAr-4BiLT3YG2rCn4"

#conecta a superbase para ver informacion de la base de datos
def conectar_supabase() -> Client:
    try:
        cliente = create_client(SUPABASE_URL, SUPABASE_KEY)
        return cliente
    except Exception as e:
        print(f"Error crítico al conectar con la base de datos: {e}")
        return None

if __name__ == "__main__":
    conexion = conectar_supabase()
    if conexion:
        print("¡Conexión a Supabase exitosa! Ya podemos leer y guardar datos.")
    else:
        print("Hubo un error en la conexión.")