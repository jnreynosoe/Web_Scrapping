import flet as ft
import pandas as pd

# Simulamos una base de datos
df_awarding = pd.read_parquet("Criterios_general.parquet", engine="pyarrow")
df_tenderer = pd.read_parquet("Requisitos_general.parquet", engine="pyarrow")
info_docs = pd.read_parquet("Documentacion_general.parquet", engine="pyarrow")
data_maestra = pd.read_parquet("Pliegos_general.parquet", engine="pyarrow")

print(info_docs)

# data_maestra = [
#     {"id": 1, "nombre": "Proyecto Alfa", "cliente": "ACME", "presupuesto": 12000},
#     {"id": 2, "nombre": "Proyecto Beta", "cliente": "Globex", "presupuesto": 9000},
# ]

# info_docs = {
#     1: [{"doc": "Contrato.pdf", "tipo": "Legal"}, {"doc": "Plano_A.dwg", "tipo": "Técnico"}],
#     2: [{"doc": "Presupuesto.xlsx", "tipo": "Finanzas"}],
# }

# ---------------- Página de Detalles ----------------
def details_page(page, item_id):
    # Buscar el registro por ID
    item = next((i for i in data_maestra if i["ID"] == item_id), None)
    
    if not info_docs.empty:
        docs = info_docs[info_docs["pliego_id"] == item_id].to_dict(orient="records")
    else:
        docs = []

    if not item:
        return ft.Text("No se encontró el registro")

    # Formulario en grilla 5x5
    grid = ft.ResponsiveRow(
        controls=[
            ft.TextField(label="ID", value=str(item["id"]), col={"sm": 2}),
            ft.TextField(label="Nombre", value=item["nombre"], col={"sm": 3}),
            ft.TextField(label="Cliente", value=item["cliente"], col={"sm": 3}),
            ft.TextField(label="Presupuesto", value=str(item["presupuesto"]), col={"sm": 3}),
            # puedes agregar hasta completar la grilla 5x5
        ]
    )

    # Tabla inferior info_docs
    tabla_docs = ft.DataTable(
        columns=[ft.DataColumn(ft.Text("Documento")), ft.DataColumn(ft.Text("Tipo"))],
        rows=[
            ft.DataRow(cells=[ft.DataCell(ft.Text(d["doc"])), ft.DataCell(ft.Text(d["tipo"]))])
            for d in docs
        ],
    )

    return ft.View(
        "/details",
        controls=[
            ft.Text("Detalles del Proyecto", size=20, weight=ft.FontWeight.BOLD),
            grid,
            ft.Divider(),
            ft.Text("Documentos relacionados", size=16),
            tabla_docs,
            ft.ElevatedButton("Volver", on_click=lambda e: page.go("/")),
        ],
    )

# ---------------- Página Principal ----------------
def home_page(page):
    selected_id = None

    def on_row_click(e):
        nonlocal selected_id
        selected_id = e.control.data["id"]

    def go_to_details(e):
        if selected_id:
            page.session.set("selected_id", selected_id)
            page.go("/details")

    # Tabla maestra
    for i in data_maestra:
        print(i)
    tabla_maestra = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("ID")),
            ft.DataColumn(ft.Text("NOMBRE_PROYECTO")),
            ft.DataColumn(ft.Text("ENTIDAD")),
        ],
        rows=[
            ft.DataRow(
                cells=[
                    ft.DataCell(ft.Text(str(i["ID"]))),
                    ft.DataCell(ft.Text(i["NOMBRE_PROYECTO"])),
                    ft.DataCell(ft.Text(i["ENTIDAD"])),
                ],
                data=i,
                on_select_changed=on_row_click,
            )
            for i in data_maestra
        ],
    )

    return ft.View(
        "/",
        controls=[
            ft.Text("Proyectos", size=20, weight=ft.FontWeight.BOLD),
            tabla_maestra,
            ft.ElevatedButton("Más detalles", on_click=go_to_details),
        ],
    )

# ---------------- App ----------------
def main(page: ft.Page):
    page.title = "Demo Flet - Tablas relacionadas"
    page.session.clear()

    def route_change(e):
        if page.route == "/":
            page.views.clear()
            page.views.append(home_page(page))
        elif page.route == "/details":
            item_id = page.session.get("selected_id")
            page.views.append(details_page(page, item_id))
        page.update()

    def view_pop(e):
        page.views.pop()
        top_view = page.views[-1]
        page.go(top_view.route)

    page.on_route_change = route_change
    page.on_view_pop = view_pop
    page.go(page.route)

ft.app(target=main)
