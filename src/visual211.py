import flet as ft
import pandas as pd

def main(page: ft.Page):
    page.title = "Buscador de Licitaciones"
    page.scroll = "auto"

    # Cargar CPV
    df_cpv = pd.read_excel("src\listado-cpv.xlsx", skiprows=6, usecols=[0, 1])
    df_cpv.columns = ["codigo", "descripcion"]
    df_cpv = df_cpv.dropna()

    opciones = [
        f"{row.codigo} - {row.descripcion}" for _, row in df_cpv.iterrows()
    ]

    seleccionados = []

    chips_container = ft.Row(wrap=True, spacing=5)

    # Campo de búsqueda
    busqueda = ft.TextField(label="Buscar CPV", width=400, on_change=lambda e: actualizar_opciones(e.control.value))

    lista_resultados = ft.Column(scroll="auto", height=200)

    def actualizar_opciones(texto):
        lista_resultados.controls.clear()
        for op in opciones:
            if texto.lower() in op.lower():
                lista_resultados.controls.append(
                    ft.TextButton(op, on_click=lambda e, op=op: agregar_chip(op))
                )
        page.update()

    def agregar_chip(op):
        if op not in seleccionados:
            seleccionados.append(op)
            chips_container.controls.append(
                ft.Chip(label=ft.Text(op), on_delete=lambda e, op=op: eliminar_chip(op))
            )
            page.update()

    def eliminar_chip(op):
        seleccionados.remove(op)
        chips_container.controls[:] = [c for c in chips_container.controls if c.label.value != op]
        page.update()

    # Botón de ver selección
    def ver_seleccion(e):
        print("CPV seleccionados:", seleccionados)
        page.snack_bar = ft.SnackBar(ft.Text(f"Seleccionados {len(seleccionados)} CPV"))
        page.snack_bar.open = True
        page.update()

    page.add(
        ft.Column([
            ft.Text("Seleccione los códigos CPV", size=18, weight="bold"),
            busqueda,
            lista_resultados,
            ft.Divider(),
            ft.Text("Seleccionados:"),
            chips_container,
            ft.ElevatedButton("Ver selección", on_click=ver_seleccion)
        ])
    )

# ft.app(target=main)
import flet as ft
import pandas as pd

def crear_selector_cpv(page):
    # Cargar CPV desde Excel
    df_cpv = pd.read_excel("src\listado-cpv.xlsx", skiprows=6, usecols=[0, 1])
    df_cpv.columns = ["codigo", "descripcion"]
    df_cpv = df_cpv.dropna()

    opciones = [
        f"{row.codigo} - {row.descripcion}" for _, row in df_cpv.iterrows()
    ]

    seleccionados = []
    chips_container = ft.Row(wrap=True, spacing=5)
    lista_resultados = ft.Column(scroll="auto", height=180)
    busqueda = ft.TextField(label="Buscar CPV", width=450)

    def actualizar_opciones(e):
        texto = e.control.value.lower()
        lista_resultados.controls.clear()
        for op in opciones:
            if texto in op.lower():
                lista_resultados.controls.append(
                    ft.TextButton(op, on_click=lambda ev, op=op: agregar_chip(op))
                )
        page.update()

    def agregar_chip(op):
        if op not in seleccionados:
            seleccionados.append(op)
            chips_container.controls.append(
                ft.Chip(
                    label=ft.Text(op),
                    on_delete=lambda e, op=op: eliminar_chip(op)
                )
            )
            page.update()

    def eliminar_chip(op):
        seleccionados.remove(op)
        chips_container.controls[:] = [c for c in chips_container.controls if c.label.value != op]
        page.update()

    busqueda.on_change = actualizar_opciones

    contenedor = ft.Column([
        ft.Text("Seleccione los códigos CPV:", size=16, weight="bold"),
        busqueda,
        lista_resultados,
        ft.Divider(),
        ft.Text("Seleccionados:"),
        chips_container
    ])

    # Devuelve tanto el contenedor como la lista seleccionada (referencia)
    return contenedor, seleccionados


def main(page: ft.Page):
    page.title = "Buscador de Licitaciones"
    page.scroll = "auto"

    cpv_selector, cpv_lista = crear_selector_cpv(page)

    def mostrar_seleccion(e):
        print("Seleccionados:", cpv_lista)
        page.snack_bar = ft.SnackBar(ft.Text(f"{len(cpv_lista)} CPV seleccionados"))
        page.snack_bar.open = True
        page.update()

    page.add(
        ft.Column([
            ft.Text("🔍 Bienvenido al Explorador de Licitaciones", size=22, weight="bold"),
            cpv_selector,
            ft.ElevatedButton("Ver selección", on_click=mostrar_seleccion)
        ])
    )

ft.app(target=main)

import flet as ft
import pandas as pd

def main(page: ft.Page):
    page.title = "Buscador de CPV"
    page.scroll = "auto"

    # --- Cargar los CPV desde el Excel ---
    df_cpv = pd.read_excel("src\listado-cpv.xlsx", skiprows=6, usecols=[0, 1])
    df_cpv.columns = ["codigo", "descripcion"]
    df_cpv = df_cpv.dropna()

    opciones = [f"{row.codigo} - {row.descripcion}" for _, row in df_cpv.iterrows()]
    seleccionados = []

    # --- Contenedores visuales ---
    chips_container = ft.Row(wrap=True, spacing=5, scroll="auto")

    # Campo de búsqueda
    txt_busqueda = ft.TextField(
        label="Buscar CPV (mínimo 4 caracteres)",
        width=500,
        on_change=lambda e: actualizar_lista(e.control.value),
    )

    # Lista de resultados
    lista_resultados = ft.ListView(
        height=250,
        spacing=5,
        auto_scroll=False,
        expand=False,
    )

    # --- Funciones internas ---
    def actualizar_lista(texto):
        lista_resultados.controls.clear()

        if len(texto.strip()) < 4:
            lista_resultados.controls.append(
                ft.Text(
                    "🔎 Escribe al menos 4 caracteres para mostrar resultados.",
                    size=14,
                    italic=True,
                    color=ft.Colors.GREY_600,
                )
            )
        else:
            coincidencias = [op for op in opciones if texto.lower() in op.lower()]
            if coincidencias:
                for op in coincidencias[:50]:  # Limitar a 50 resultados
                    lista_resultados.controls.append(
                        ft.TextButton(op, on_click=lambda e, op=op: agregar_chip(op))
                    )
            else:
                lista_resultados.controls.append(
                    ft.Text("⚠️ No se encontraron coincidencias.", color=ft.Colors.RED_400)
                )

        page.update()

    def agregar_chip(op):
        if op not in seleccionados:
            seleccionados.append(op)
            chips_container.controls.append(
                ft.Chip(
                    label=ft.Text(op),
                    on_delete=lambda e, op=op: eliminar_chip(op),
                )
            )
            page.update()

    def eliminar_chip(op):
        seleccionados.remove(op)
        chips_container.controls[:] = [
            c for c in chips_container.controls if c.label.value != op
        ]
        page.update()

    def ver_seleccion(e):
        page.snack_bar = ft.SnackBar(
            ft.Text(f"Seleccionados {len(seleccionados)} códigos CPV")
        )
        page.snack_bar.open = True
        page.update()
        print("CPV seleccionados:", seleccionados)

    # --- Layout principal ---
    page.add(
        ft.Column(
            [
                ft.Text("🔎 Selección múltiple de códigos CPV", size=22, weight="bold"),
                txt_busqueda,
                lista_resultados,
                ft.Divider(),
                ft.Text("Seleccionados:", size=16, weight="bold"),
                chips_container,
                ft.ElevatedButton("Ver selección", on_click=ver_seleccion),
            ],
            scroll="auto",
            expand=True,
        )
    )

# ft.app(target=main)

