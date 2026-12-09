"""Actividad 6 - Interfaz gráfica y archivos de texto (CRUD de contactos).
Ejecute este archivo para iniciar el programa."""
import os

from ventana_principal import VentanaPrincipal

# El archivo de texto se guarda en la misma carpeta de este programa
RUTA_ARCHIVO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "contactosAmigos.txt")

if __name__ == "__main__":
    app = VentanaPrincipal(RUTA_ARCHIVO)
    app.mainloop()
