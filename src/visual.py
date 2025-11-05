import flet as ft
import pandas as pd

from datetime import date
from datetime import datetime
import time

# from auxiliar_pandas import unificar_pliegos_en_df, aplicar_filtro
# df_general, df_tenderer, df_awarding = unificar_pliegos_en_df("Pliegos")
# df_general_original = df_general.copy()
# df_general  = df_general_original.loc[:, df_general_original.columns.difference(["carpeta_origen", "ruta_json"])]
df_awarding = pd.read_parquet("Criterios_general.parquet", engine="pyarrow")
df_tenderer = pd.read_parquet("Requisitos_general.parquet", engine="pyarrow")
df_general = pd.read_parquet("Pliegos_general.parquet", engine="pyarrow")
print(df_general)
# --- Ejemplo de tus DataFrames ---
# df_general = pd.DataFrame({
#     "ID": ["L001", "L002", "L003"],
#     "ENTIDAD": ["Entidad A", "Entidad B", "Entidad C"],
#     "IMPORTE": [100000, 200000, 150000],
#     "ESTADO": ["Abierta", "Cerrada", "Adjudicada"]
# })

# df_tenderer = pd.DataFrame({
#     "ID": ["L001", "L001", "L002", "L003"],
#     "REQUISITO": ["Certificación ISO", "Experiencia 5 años", "Garantía 10%", "Referencias previas"],
#     "DESCRIPCIÓN": ["Norma ISO9001", "Experiencia mínima", "Depósito de garantía", "Mínimo 3 proyectos"]
# })

# df_awarding = pd.DataFrame({
#     "ID": ["L001", "L002", "L002", "L003"],
#     "CRITERIO": ["Precio", "Calidad", "Tiempo entrega", "Innovación"],
#     "PESO": [60, 50, 30, 40]
# })

# --- App Flet ---
def main(page: ft.Page):
    page.title = "API Beta - Licitaciones"
    page.scroll = "auto"

    def color_estado(fecha):
        if not fecha:
            # Si la fecha es None, NaN o cadena vacía
            return "gray"
        # else:
        # print(time.strptime(fecha, "%Y-%m-%d") , time.strptime(str(date.today()), "%Y-%m-%d"))
        if time.strptime(fecha, "%Y-%m-%d") > time.strptime(str(date.today()), "%Y-%m-%d"):
            return ft.Colors.GREEN_100
        elif time.strptime(fecha, "%Y-%m-%d") < time.strptime(str(date.today()), "%Y-%m-%d"):
            return ft.Colors.RED_100
        else:
            return ft.Colors.WHITE

    # Convertir df a DataTable
    def make_table(df, on_click=None):
        excluir = ["carpeta_origen", "ruta_json"]

        def make_rows():
            rows = []
            for _, row in df.iterrows():
                cells = [
                    ft.DataCell(ft.Text(str(row[col])))
                    for col in df.columns
                    if col not in excluir
                ]
                row_obj = ft.DataRow(
                    cells=cells,
                    on_select_changed=(lambda e, r=row: on_click(r)) if on_click else None,
                )
                # color dinámico (solo si aplica)
                if "FECHA_LIMITE" in df.columns:
                    row_obj.color = color_estado(row.get("FECHA_LIMITE"))
                rows.append(row_obj)
            return rows

        columns = [
            ft.DataColumn(ft.Text(col))
            for col in df.columns
            if col not in excluir
        ]

        return ft.DataTable(columns=columns, rows=make_rows())
    # def make_table(df, on_click=None):

    #     excluir = ["carpeta_origen", "ruta_json"]
    #     if 'FECHA_LIMITE' in df.columns:
    #         return ft.DataTable(

    #             columns = [
    #                 ft.DataColumn(ft.Text(col))
    #                 for col in df.columns
    #                 if col not in excluir
    #             ],
    #             rows=[
    #                 ft.DataRow(
    #                     cells=[ft.DataCell(ft.Text(str(value))) for value in row],
    #                     on_select_changed=(lambda e, row=row: on_click(row)) if on_click else None,
    #                     color=color_estado(row["FECHA_LIMITE"])  # <-- aquí el color dinámico
    #                 )
    #                 for _, row in df.iterrows()
    #             ]
    #         )
    #     else:
    #         return ft.DataTable(
    #             # columns=[ft.DataColumn(ft.Text(col)) for col in df.columns],
    #             columns = [
    #                 ft.DataColumn(ft.Text(col))
    #                 for col in df.columns
    #                 if col not in excluir
    #             ],
    #             rows=[
    #                 ft.DataRow(
    #                     cells=[ft.DataCell(ft.Text(str(value))) for value in row],
    #                     on_select_changed=(lambda e, row=row: on_click(row)) if on_click else None,
    #                 )
    #                 for _, row in df.iterrows()
    #             ]
    #         )

    # Placeholder tables
    tabla_general = ft.Container(make_table(df_general), expand=True)
    tabla_tenderer = ft.Container(ft.Text("Seleccione un pliego..."))
    tabla_awarding = ft.Container(ft.Text("Seleccione un pliego..."))

    # --- Evento al hacer clic en una fila ---
    def on_select_row(row):
        id_licitacion = row["ID"]
        print(f"🔍 Seleccionado: {id_licitacion}")

        df_tend = df_tenderer[df_tenderer["pliego_id"] == id_licitacion]
        df_award = df_awarding[df_awarding["pliego_id"] == id_licitacion]

        tabla_tenderer.content = make_table(df_tend)
        tabla_awarding.content = make_table(df_award)
        page.update()

    # Crear tabla general con evento
    tabla_general.content = make_table(df_general, on_click=on_select_row)

    # Layout
    page.add(
        ft.Column([
            ft.Text("📋 Pliegos Generales", size=22, weight="bold"),
            tabla_general,
            ft.Divider(),
            ft.Text("👤 Requisitos del Licitador", size=20, weight="bold"),
            tabla_tenderer,
            ft.Divider(),
            ft.Text("🏆 Criterios de Adjudicación", size=20, weight="bold"),
            tabla_awarding
        ])
    )

# ft.app(target=main)
ft.app(target=main, view=ft.AppView.WEB_BROWSER)
