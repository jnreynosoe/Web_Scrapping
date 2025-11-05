import flet as ft
import pandas as pd

# Carga inicial de datos
df = pd.read_parquet("Pliegos_general.parquet")

# -----------------------------------------
# FUNCIONES AUXILIARES
# -----------------------------------------

def filtrar_licitaciones(df, cpv_sel, lugares_sel, importe_min, importe_max, entidades_sel):
    df_filtrado = df.copy()

    # Filtrar por CPV
    if cpv_sel:
        df_filtrado = df_filtrado[df_filtrado["CPV"].isin(cpv_sel)]

    # Filtrar por lugar
    if lugares_sel:
        df_filtrado = df_filtrado[df_filtrado["LUGAR_EJECUCION"].isin(lugares_sel)]

    # Filtrar por importe
    if "IMPORTE" in df_filtrado.columns:
        df_filtrado["IMPORTE_NUM"] = (
            df_filtrado["IMPORTE"].str.replace(" EUR", "", regex=False).astype(float)
        )
        df_filtrado = df_filtrado[
            (df_filtrado["IMPORTE_NUM"] >= importe_min)
            & (df_filtrado["IMPORTE_NUM"] <= importe_max)
        ]

    # Filtrar por entidad
    if entidades_sel:
        df_filtrado = df_filtrado[df_filtrado["ENTIDAD"].isin(entidades_sel)]

    return df_filtrado


# -----------------------------------------
# PÁGINA PRINCIPAL
# -----------------------------------------

def main(page: ft.Page):
    page.title = "Buscador de Licitaciones"
    page.scroll = "auto"

    # ==== FILTROS ====
    # CPV - autocompletado múltiple
    cpv_df = pd.read_excel("src\listado-cpv.xlsx", skiprows=6, usecols=[0, 1]).dropna()
    cpv_df.columns = ["codigo", "descripcion"]
    cpv_opciones = [
        f"{row.codigo} - {row.descripcion}" for _, row in cpv_df.iterrows()
    ]
    cpv_sel = []

    def on_cpv_change(e):
        cpv_sel.clear()
        cpv_sel.extend(e.control.value)

    cpv_dropdown = ft.Dropdown(
        options=[ft.dropdown.Option(op) for op in cpv_opciones],
        label="Seleccione CPV(s)",
        width=600,
        autofocus=True,
        multiple=True,
        on_change=on_cpv_change,
    )

    # Lugar de ejecución
    lugares = [
        "Andalucía", "Aragón", "Asturias", "Baleares", "Canarias", "Cantabria", "Castilla y León",
        "Castilla-La Mancha", "Cataluña", "Ceuta", "Extremadura", "Galicia", "La Rioja", "Madrid",
        "Melilla", "Murcia", "Navarra", "País Vasco", "Valencia"
    ]
    lugar_multiselect = ft.Dropdown(
        label="Lugar de ejecución", multiple=True, options=[ft.dropdown.Option(l) for l in lugares]
    )

    # Importe (slider doble)
    importe_slider = ft.RangeSlider(
        label="Rango de Importe (€)",
        min=0,
        max=1_000_000,
        divisions=100,
        start_value=0,
        end_value=500_000,
    )

    # Entidad contratante (checkboxes)
    entidades = [
        "AGE", "CCAA", "Entidades locales (643)", "Otras entidades", "Universidades"
    ]
    checkboxes_entidades = [ft.Checkbox(label=e, value=False) for e in entidades]

    # Acción del botón
    def aplicar_filtros(e):
        sel_entidades = [c.label for c in checkboxes_entidades if c.value]
        df_filtrado = filtrar_licitaciones(
            df,
            cpv_sel,
            lugar_multiselect.value,
            importe_slider.start_value,
            importe_slider.end_value,
            sel_entidades,
        )
        mostrar_resultados(df_filtrado)

    boton_filtrar = ft.ElevatedButton("Ver licitaciones", on_click=aplicar_filtros)

    page.add(
        ft.Column(
            [
                ft.Text("🔎 Bienvenido al Explorador de Licitaciones", size=22, weight="bold"),
                ft.Text("Seleccione los filtros que desee aplicar:", size=16),
                cpv_dropdown,
                lugar_multiselect,
                importe_slider,
                ft.Row(checkboxes_entidades),
                boton_filtrar,
            ],
            spacing=20,
            alignment=ft.MainAxisAlignment.CENTER,
        )
    )

    # -----------------------------------------
    # PÁGINA DE RESULTADOS
    # -----------------------------------------
    def mostrar_resultados(df_filtrado):
        total = len(df)
        filtradas = len(df_filtrado)

        # Crear tabla
        def abrir_detalle(row):
            mostrar_detalle(row)

        tabla = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text(col))
                for col in df_filtrado.columns
                if col not in ["carpeta_origen", "ruta_json"]
            ],
            rows=[
                ft.DataRow(
                    cells=[ft.DataCell(ft.Text(str(value))) for value in row],
                    on_select_changed=(lambda e, row=row: abrir_detalle(row)),
                )
                for _, row in df_filtrado.iterrows()
            ],
        )

        page.clean()
        page.add(
            ft.Column(
                [
                    ft.Text(f"Filtros aplicados ({filtradas}/{total} licitaciones)", size=18, weight="bold"),
                    ft.Container(content=tabla, expand=True, height=600, scroll="auto"),
                    ft.ElevatedButton("⬅️ Volver", on_click=lambda e: page.clean() or main(page)),
                ]
            )
        )

    # -----------------------------------------
    # PÁGINA DE DETALLE
    # -----------------------------------------
    def mostrar_detalle(row):
        page.clean()
        page.add(
            ft.Column(
                [
                    ft.Text("📄 Detalle de licitación", size=22, weight="bold"),
                    *[ft.Text(f"{col}: {val}") for col, val in row.items()],
                    ft.ElevatedButton("⬅️ Volver a resultados", on_click=lambda e: aplicar_filtros(e)),
                ]
            )
        )


ft.app(target=main)
