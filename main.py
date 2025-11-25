import sys
import os

# Agregar src al path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Importar y ejecutar la app
from ui.app import main
import flet as ft

if __name__ == "__main__":
    ft.app(target=main, view=ft.AppView.WEB_BROWSER)