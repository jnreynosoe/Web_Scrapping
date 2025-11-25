import sys
import os
import flet as ft
# Agregar la carpeta padre de /src al PATH
# sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.load_data import load_datasets
from ui.app import AppLicitaciones
def main(page: ft.Page):    
    df_general, df_requisitos, df_criterios, df_docs, df_cpv = load_datasets()
    AppLicitaciones(
        page=page,
        df_general=df_general,
        df_requisitos=df_requisitos,
        df_criterios=df_criterios,
        df_docs=df_docs,
        df_cpv=df_cpv
    )

ft.app(target=main, view=ft.AppView.WEB_BROWSER)
