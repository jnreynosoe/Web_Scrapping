import flet as ft
import pandas as pd


# class PaginaResultados(ft.Container):
#     def __init__(self, page: ft.Page, df_general: pd.DataFrame, df_requisitos: pd.DataFrame, df_criterios: pd.DataFrame, on_detalles):#, df_docs: pd.DataFrame):
#         super().__init__()
#         self.page = page
#         self.df_general = df_general
#         self.df_requisitos = df_requisitos
#         self.df_criterios = df_criterios
#         self.on_detalles = on_detalles
#         # self.df_docs = df_docs

#         self.selected_row = None

#         self._build_ui()

#     # --------------------------------------------------------
#     # Construcción de la interfaz
#     # --------------------------------------------------------
#     def _build_ui(self):
#         # -------- TABLA PRINCIPAL (GENERAL) --------
#         tabla_general = ft.DataTable(
#             columns=[
#                 ft.DataColumn(ft.Text("ID")),
#                 ft.DataColumn(ft.Text("NOMBRE_PROYECTO")),
#                 ft.DataColumn(ft.Text("FECHA_LIMITE")),
#             ],
#             rows=[
#                 ft.DataRow(
#                     cells=[
#                         ft.DataCell(ft.Text(str(row["ID"]))),
#                         ft.DataCell(ft.Text(str(row["NOMBRE_PROYECTO"]))),
#                         ft.DataCell(ft.Text(str(row["FECHA_LIMITE"]))),
#                     ],
#                     data=row,
#                     on_select_changed=self._on_row_click,
#                 )
#                 for _, row in self.df_general.iterrows()
#             ],
#         )

#         self.cont_general = ft.Container(
#             content=ft.Column([tabla_general], scroll=ft.ScrollMode.ALWAYS, expand=True),
#             height=self.page.height * 0.6,
#             border=ft.border.all(1, ft.Colors.GREY_400),
#             border_radius=10,
#             padding=10,
#         )

#         # -------- TABLAS RELACIONADAS --------
#         tabla_requisitos = self._make_table(
#             self.df_requisitos.head(50),
#             ["pliego_id", "TIPO", "DESCRIPCION"]
#         )

#         tabla_criterios = self._make_table(
#             self.df_criterios.head(50),
#             ["pliego_id", "TIPO", "DESCRIPCION", "PESO"]
#         )

#         cont_requisitos = ft.Container(
#             content=ft.Column([tabla_requisitos], scroll=ft.ScrollMode.ALWAYS, expand=True),
#             height=self.page.height * 0.22,
#             border=ft.border.all(1, ft.Colors.GREY_400),
#             border_radius=10,
#             padding=10,
#             expand=True,
#         )

#         cont_criterios = ft.Container(
#             content=ft.Column([tabla_criterios], scroll=ft.ScrollMode.ALWAYS, expand=True),
#             height=self.page.height * 0.25,
#             border=ft.border.all(1, ft.Colors.GREY_400),
#             border_radius=10,
#             padding=10,
#             expand=True,
#         )

#         # -------- BOTÓN DE NAVEGACIÓN --------
#         self.boton_detalles = ft.ElevatedButton(
#             "Ver más detalles",
#             icon=ft.Icons.ARROW_FORWARD,
#             on_click=self.on_detalles,
#             style=ft.ButtonStyle(
#                 bgcolor=ft.Colors.BLUE_500,
#                 color=ft.Colors.WHITE,
#                 padding=15,
#             ),
#         )

#         # -------- ESTRUCTURA FINAL --------
#         self.content = ft.Column(
#             [
#                 ft.Text("📄 Resultados de Búsqueda", size=22, weight=ft.FontWeight.BOLD),
#                 self.cont_general,
#                 ft.Row([cont_requisitos, cont_criterios], expand=True),
#                 ft.Row([self.boton_detalles], alignment=ft.MainAxisAlignment.END),
#             ],
#             spacing=15,
#             scroll=ft.ScrollMode.AUTO,
#         )

#     # --------------------------------------------------------
#     # Funciones auxiliares
#     # --------------------------------------------------------
#     def _make_table(self, df, columnas):
#         return ft.DataTable(
#             columns=[ft.DataColumn(ft.Text(col)) for col in columnas],
#             rows=[
#                 ft.DataRow(
#                     cells=[ft.DataCell(ft.Text(str(row[col]))) for col in columnas]
#                 )
#                 for _, row in df.iterrows()
#             ],
#         )

#     def _on_row_click(self, e):
#         self.selected_id = e.control.data["ID"]
#         self.page.session.set("selected_row", self.selected_id)
#         self.page.update()

#     def _go_to_details(self, e):
#         if self.selected_id:
#             self.page.session.set("selected_id", self.selected_id)
#             self.page.go("/details")
#         else:
#             self.page.snack_bar = ft.SnackBar(
#                 content=ft.Text("⚠️ Selecciona una fila antes de continuar."),
#                 bgcolor=ft.Colors.AMBER_300
#             )
#             self.page.snack_bar.open = True
#             self.page.update()

from chatbot_licitacion import BotonChatbotFlotante

class PaginaResultados(ft.Container):
    def __init__(self, page: ft.Page, df_general: pd.DataFrame, df_requisitos: pd.DataFrame, df_criterios: pd.DataFrame, df_docs: pd.DataFrame, on_detalles):
        super().__init__()
        self.page = page
        self.df_general = df_general
        self.df_requisitos = df_requisitos
        self.df_criterios = df_criterios
        self.df_docs = df_docs
        self.on_detalles = on_detalles

        # Crear botón flotante
        self.btn_chatbot_flotante = BotonChatbotFlotante(page)

        # Agregarlo a la página
        if self.btn_chatbot_flotante not in page.overlay:
            page.overlay.append(self.btn_chatbot_flotante)

        self.selected_row = None  # 👈 almacenará la fila seleccionada

        self._build_ui()

    # --------------------------------------------------------
    # Construcción de la interfaz
    # --------------------------------------------------------
    def _build_ui(self):
        # -------- TABLA PRINCIPAL (GENERAL) --------
        tabla_general = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("ID")),
                ft.DataColumn(ft.Text("NOMBRE_PROYECTO")),
                ft.DataColumn(ft.Text("IMPORTE")),
                ft.DataColumn(ft.Text("FECHA_LIMITE")),
            ],
            rows=[
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(str(row["ID"]))),
                        ft.DataCell(ft.Text(str(row["NOMBRE_PROYECTO"]))),
                        ft.DataCell(ft.Text(str(row["IMPORTE"]))),
                        ft.DataCell(ft.Text(str(row["FECHA_LIMITE"]))),
                    ],
                    data=row,  # 👈 guardamos la fila completa
                    on_select_changed=self._on_row_click,
                )
                for _, row in self.df_general.iterrows()
            ],
        )

        self.cont_general = ft.Container(
            content=ft.Column([tabla_general], scroll=ft.ScrollMode.ALWAYS, expand=True),
            height=self.page.height * 0.6,
            border=ft.border.all(1, ft.Colors.GREY_400),
            border_radius=10,
            padding=10,
        )

        # -------- TABLAS RELACIONADAS --------
        tabla_requisitos = self._make_table(
            self.df_requisitos.head(50),
            ["pliego_id", "TIPO", "DESCRIPCION"]
        )

        tabla_criterios = self._make_table(
            self.df_criterios.head(50),
            ["pliego_id", "TIPO", "DESCRIPCION", "PESO"]
        )

        cont_requisitos = ft.Container(
            content=ft.Column([tabla_requisitos], scroll=ft.ScrollMode.ALWAYS, expand=True),
            height=self.page.height * 0.22,
            border=ft.border.all(1, ft.Colors.GREY_400),
            border_radius=10,
            padding=10,
            expand=True,
        )

        cont_criterios = ft.Container(
            content=ft.Column([tabla_criterios], scroll=ft.ScrollMode.ALWAYS, expand=True),
            height=self.page.height * 0.25,
            border=ft.border.all(1, ft.Colors.GREY_400),
            border_radius=10,
            padding=10,
            expand=True,
        )

        # -------- BOTÓN DE NAVEGACIÓN --------
        self.boton_detalles = ft.ElevatedButton(
            "Ver más detalles",
            icon=ft.Icons.ARROW_FORWARD,
            on_click=self._go_to_details,
            style=ft.ButtonStyle(
                bgcolor=ft.Colors.BLUE_500,
                color=ft.Colors.WHITE,
                padding=15,
            ),
        )

        # -------- ESTRUCTURA FINAL --------
        self.content = ft.Column(
            [
                ft.Text("📄 Resultados de Búsqueda", size=22, weight=ft.FontWeight.BOLD),
                self.cont_general,
                ft.Row([cont_requisitos, cont_criterios], expand=True),
                ft.Row([self.boton_detalles], alignment=ft.MainAxisAlignment.END),
            ],
            spacing=15,
            scroll=ft.ScrollMode.AUTO,
        )

    # --------------------------------------------------------
    # Funciones auxiliares
    # --------------------------------------------------------
    def _make_table(self, df, columnas):
        # df = df.sort_values("FECHA_LIMITE")
        return ft.DataTable(
            columns=[ft.DataColumn(ft.Text(col)) for col in columnas],
            rows=[
                ft.DataRow(
                    cells=[ft.DataCell(ft.Text(str(row[col]))) for col in columnas]
                )
                for _, row in df.iterrows()
            ],
        )

    def _on_row_click(self, e):
        """Guarda la fila seleccionada."""
        self.selected_row = e.control.data

        # Activar botón de chatbot con los docs de esta licitación
        docs_licitacion = self.df_docs[self.df_docs["pliego_id"] == self.selected_row["ID"]]
        self.btn_chatbot_flotante.activar(
            df_docs=docs_licitacion,
            nombre_licitacion=self.selected_row["NOMBRE_PROYECTO"]
        )

        self.page.snack_bar = ft.SnackBar(
            content=ft.Text(f"✔️ Fila seleccionada: ID {self.selected_row['ID']}"),
            bgcolor=ft.Colors.BLUE_100,
        )
        self.page.snack_bar.open = True
        self.page.update()

    def _go_to_details(self, e):
        """Abre la página de detalles pasando la fila seleccionada."""
        if self.selected_row is not None:
            self.on_detalles(self.selected_row.to_dict())  # 👈 envía la fila al callback
        else:
            self.page.snack_bar = ft.SnackBar(
                content=ft.Text("⚠️ Selecciona una fila antes de continuar."),
                bgcolor=ft.Colors.AMBER_300,
            )
            self.page.snack_bar.open = True
            self.page.update()

