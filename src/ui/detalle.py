# import flet as ft
# import pandas as pd
# import os
# import sys
# import threading

# sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
# from models.resumidor_IA import analizar_pliego
# from chatbot_licitacion import abrir_chatbot_licitacion  # Importar la función del chatbot

# class PaginaDetalle(ft.Container):
#     def __init__(self, row, docs, page=ft.Page):
#     # def __init__(self, page: ft.Page, df_general: pd.DataFrame, df_requisitos: pd.DataFrame, df_criterios: pd.DataFrame, on_detalles):#, df_docs: pd.DataFrame):
#         super().__init__()
#         self.page = page
#         self.row = row
#         self.docs = docs
#         # print("DOCUMENTACION", docs)
#         # self.resumen_ia = 
#         self.item = self.row#.iloc[0].to_dict()
#         # self.df_general = df_general
#         # self.df_requisitos = df_requisitos
#         # self.df_criterios = df_criterios
#         # self.on_detalles = on_detalles
#         # self.df_docs = df_docs

#         self.selected_id = None

#         self._build_ui()

#     # --------------------------------------------------------
#     # Construcción de la interfaz
#     # --------------------------------------------------------
#     def _build_ui(self):
#         # # -------- TABLA PRINCIPAL (GENERAL) --------
#         # tabla_general = ft.DataTable(
#         #     columns=[
#         #         ft.DataColumn(ft.Text("ID")),
#         #         ft.DataColumn(ft.Text("NOMBRE_PROYECTO")),
#         #         ft.DataColumn(ft.Text("FECHA_LIMITE")),
#         #     ],
#         #     rows=[
#         #         ft.DataRow(
#         #             cells=[
#         #                 ft.DataCell(ft.Text(str(row["ID"]))),
#         #                 ft.DataCell(ft.Text(str(row["NOMBRE_PROYECTO"]))),
#         #                 ft.DataCell(ft.Text(str(row["FECHA_LIMITE"]))),
#         #             ],
#         #             data=row,
#         #             on_select_changed=self._on_row_click,
#         #         )
#         #         for _, row in self.df_general.iterrows()
#         #     ],
#         # )

#         # -------- FORMULARIO EN GRILLA --------
#         grid = ft.ResponsiveRow(
#             controls=[
#                 ft.TextField(label="ID", value=str(self.item["ID"]), col={"sm": 2}),
#                 ft.TextField(label="NOMBRE_PROYECTO", value=self.item.get("NOMBRE_PROYECTO", ""), col={"sm": 5}),
#                 ft.TextField(label="carpeta_origen", value=self.item.get("carpeta_origen", ""), col={"sm": 3}),
#                 ft.TextField(label="FECHA_ACTUALIZACION", value=str(self.item.get("FECHA_ACTUALIZACION", "")), col={"sm": 3}),
#                 ft.TextField(label="FECHA_LIMITE", value=str(self.item.get("FECHA_LIMITE", "")), col={"sm": 3}),
#             ]
#         )

#         # -------- TABLA DE DOCUMENTACIÓN --------
#         tabla_docs = ft.DataTable(
#             columns=[
#                 ft.DataColumn(ft.Text("pliego_id")),
#                 ft.DataColumn(ft.Text("tipo")),
#                 ft.DataColumn(ft.Text("descripcion")),
#                 ft.DataColumn(ft.Text("URI")),
#             ],
#             rows=[
#                 ft.DataRow(
#                     cells=[
#                         ft.DataCell(ft.Text(str(d["pliego_id"]))),
#                         ft.DataCell(ft.Text(str(d["tipo"]))),
#                         ft.DataCell(ft.Text(str(d["descripcion"]))),
#                         # ft.DataCell(ft.Text(str(d["ubicacion"]))),
#                         ft.DataCell(ft.Text(str(d["URI"]))),
#                     ]
#                 )
#                 for _, d in self.docs.iterrows()  # 👈 aquí está la clave
#             ],
#         )

#         # -------- VISUALIZADOR DE PDF --------
#         # resumen_ia_view = ResumenIA(self.resumen_ia)
#         visor_pdf = VisorPDF(self.docs[self.docs["pliego_id"] == self.item["ID"]])

#         tabla_docs_contenedor = ft.Container(
#             content=ft.Column([tabla_docs], scroll=ft.ScrollMode.ALWAYS, expand=True),
#             height=self.page.height * 0.3,
#             border=ft.border.all(1, ft.Colors.GREY_400),
#             padding=10,
#         )

#         self.content = ft.Column(
#             [
#                 ft.Text("📄 Detalles de la licitación", size=22, weight="bold"),
#                 grid,
#                 ft.Divider(),
#                 ft.Text("📚 Documentos relacionados", size=18, weight="bold"),
#                 tabla_docs_contenedor,
#                 ft.Divider(),
#                 visor_pdf,
#                 ft.ElevatedButton("⬅️ Volver", on_click=lambda e: self.page.go("/")),
#             ],
#             spacing=15,
#             scroll=ft.ScrollMode.AUTO,
#         )

# import flet as ft
# import os

# class VisorPDF(ft.Container):
#     """
#     Componente para visualizar PDFs desde URLs o rutas locales.
#     """
#     def __init__(self, df_docs: pd.DataFrame):
#         super().__init__()
#         self.df_docs = df_docs
#         self.selected_doc = None
#         self.viewer = ft.Container()  # Contendrá el visor actual
#         self.resumen_container = ft.Container(
#             content=ft.Text("Selecciona un documento para generar el resumen IA."),
#             expand=True,
#             border=ft.border.all(1, ft.Colors.GREY_300),
#             padding=10,
#         )

#         self._build_ui()

#     def _build_ui(self):
#         # Dropdown con los documentos disponibles
#         self.dropdown = ft.Dropdown(
#             label="Selecciona un documento para previsualizar",
#             options=[ft.dropdown.Option(d["descripcion"]) for _, d in self.df_docs.iterrows()],
#             width=500,
#             on_change=self._on_select_doc,
#         )

#         # Layout del visor
#         self.viewer = ft.Container(
#             content=ft.Text("Selecciona un documento para previsualizar."),
#             expand=True,
#             border=ft.border.all(1, ft.Colors.GREY_400),
#             border_radius=8,
#             padding=10,
#         )

#         # Estructura final
#         # self.content = ft.Column(
#         #     [
#         #         self.dropdown,
#         #         self.viewer
#         #     ],
#         #     spacing=10,
#         #     expand=True,
#         # )
#         self.content = ft.Row(
#             [
#                 ft.Container(
#                     ft.Column([self.dropdown, self.viewer]),
#                     expand=True,
#                     col={"md": 6}
#                 ),
#                 ft.Container(
#                     self.resumen_container,
#                     expand=True,
#                     col={"md": 6}
#                 ),
#             ],
#             expand=True,
#             alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
#         )

#     # def _on_select_doc(self, e):
#     #     """Actualiza el visor según el documento seleccionado."""
#     #     descripcion = e.control.value
#     #     fila = self.df_docs[self.df_docs["descripcion"] == descripcion].iloc[0]
#     #     print(fila)

#     #     # Determinar la fuente (URI o ruta local)
#     #     pdf_src = fila.get("URI") or fila.get("ubicacion")

#     #     if pdf_src.startswith("http"):
#     #         # Es un enlace web
#     #         self._mostrar_pdf_url(pdf_src)
#     #     else:
#     #         # Es una ruta local → verificamos que exista
#     #         if os.path.exists(pdf_src):
#     #             self._mostrar_pdf_local(pdf_src)
#     #         else:
#     #             self.viewer.content = ft.Text(
#     #                 f"⚠️ No se encontró el archivo en la ruta:\n{pdf_src}",
#     #                 color=ft.Colors.RED
#     #             )
#     #             self.update()
#     def _on_select_doc(self, e):
#         descripcion = e.control.value
#         fila = self.df_docs[self.df_docs["descripcion"] == descripcion].iloc[0]
#         pdf_src = fila.get("URI") or fila.get("ubicacion")

#         if pdf_src.startswith("http"):
#             self._mostrar_pdf_url(pdf_src)
#             threading.Thread(target=self._analizar_pdf, args=(pdf_src,)).start()
#         else:
#             if os.path.exists(pdf_src):
#                 self._mostrar_pdf_local(pdf_src)
#                 threading.Thread(target=self._analizar_pdf, args=(pdf_src,)).start()
#             else:
#                 self.viewer.content = ft.Text(f"⚠️ No se encontró el archivo:\n{pdf_src}", color=ft.Colors.RED)
#                 self.update()

#     def _analizar_pdf(self, pdf_src):
#         """Ejecuta el análisis IA en segundo plano."""
#         self.resumen_container.content = ft.Text("🧠 Analizando el documento, por favor espera...")
#         self.update()

#         try:
#             resumen_data = analizar_pliego(pdf_src)
#             resumen_vista = ResumenIA(resumen_data)
#             self.resumen_container.content = resumen_vista
#         except Exception as e:
#             self.resumen_container.content = ft.Text(f"❌ Error analizando el PDF:\n{e}", color=ft.Colors.RED)

#         self.update()

#     def _mostrar_pdf_url(self, url):
#         """Muestra PDF desde una URL."""
#         self.viewer.content = ft.WebView(
#             url=url,
#             width=800,
#             height=600
#         )
#         self.update()


#     def _mostrar_pdf_local(self, path):
#         """Muestra PDF desde una ruta relativa o absoluta del proyecto."""
#         # Convertir ruta relativa a absoluta
#         base_dir = os.getcwd()  # o define tu carpeta base explícitamente
#         abs_path = os.path.abspath(os.path.join(base_dir, path))
        
#         if not os.path.exists(abs_path):
#             self.viewer.content = ft.Text(
#                 f"⚠️ No se encontró el archivo:\n{abs_path}",
#                 color=ft.Colors.RED
#             )
#             self.update()
#             return

#         # Convertir a formato URL válido para el navegador
#         file_url = f"file:///{abs_path.replace(os.sep, '/')}"
        
#         self.viewer.content = ft.Iframe(
#             src=file_url,
#             width=800,
#             height=600,
#             border_radius=8,
#         )
#         self.update()


# ##Componente grafico para el resumidor IA
# class ResumenIA(ft.Container):
#     def __init__(self, resumen_ia: dict):
#         super().__init__()
#         self.resumen_ia = resumen_ia
#         self.content = self._build_ui()

#     def _build_ui(self):
#         contrato = self.resumen_ia.get("contrato", {})
#         criterios = self.resumen_ia.get("criterios", {})
#         requisitos = self.resumen_ia.get("requisitos", {})

#         return ft.Column(
#             [
#                 ft.Text("🧠 Resumen IA del Pliego", size=18, weight="bold"),
#                 ft.Divider(),
#                 ft.Text(f"📄 Objeto: {contrato.get('objeto', '')}"),
#                 ft.Text(f"Duración: {contrato.get('duracion', '')}"),
#                 ft.Text(f"Presupuesto: {contrato.get('presupuesto_estimado', '')}"),
#                 ft.Divider(),
#                 ft.Text("⚙️ Criterios", size=16, weight="bold"),
#                 ft.Text(criterios.get("criterios_adjudicacion", "")),
#                 ft.Text(criterios.get("criterios_valoracion", "")),
#                 ft.Divider(),
#                 ft.Text("🧾 Requisitos", size=16, weight="bold"),
#                 ft.Text(requisitos.get("requisitos_licitador", "")),
#                 ft.Text("📜 Certificaciones:", weight="bold"),
#                 ft.Column(
#                     [ft.Text(f"- {c}") for c in requisitos.get("certificaciones_detectadas", [])],
#                     spacing=5,
#                 ),
#             ],
#             spacing=5,
#             scroll="auto",
#         )

import flet as ft
import pandas as pd
import os
import sys
import threading

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from models.resumidor_IA import analizar_pliego
try:
    from chatbot_licitacion import abrir_chatbot_licitacion  # Importar la función del chatbot
except:
    from .chatbot_licitacion import abrir_chatbot_licitacion  # Importar la función del chatbot


class PaginaDetalle(ft.Container):
    def __init__(self, row, docs, page=ft.Page):
        super().__init__()
        self.page = page
        self.row = row
        self.docs = docs
        self.item = self.row
        self.selected_id = None

        self._build_ui()

    def _build_ui(self):
        # -------- FORMULARIO EN GRILLA --------
        grid = ft.ResponsiveRow(
            controls=[
                ft.TextField(label="ID", value=str(self.item["ID"]), col={"sm": 2}),
                ft.TextField(label="NOMBRE_PROYECTO", value=self.item.get("NOMBRE_PROYECTO", ""), col={"sm": 5}),
                ft.TextField(label="carpeta_origen", value=self.item.get("carpeta_origen", ""), col={"sm": 3}),
                ft.TextField(label="FECHA_ACTUALIZACION", value=str(self.item.get("FECHA_ACTUALIZACION", "")), col={"sm": 3}),
                ft.TextField(label="FECHA_LIMITE", value=str(self.item.get("FECHA_LIMITE", "")), col={"sm": 3}),
            ]
        )

        # -------- BOTÓN DE CHATBOT --------
        btn_chatbot = ft.ElevatedButton(
            "💬 Consultar con IA",
            icon=ft.Icons.CHAT_BUBBLE_OUTLINE,
            on_click=self._abrir_chatbot,
            style=ft.ButtonStyle(
                bgcolor=ft.Colors.PURPLE_500,
                color=ft.Colors.WHITE,
                padding=15,
            ),
            tooltip="Abre un asistente IA para hacer preguntas sobre esta licitación"
        )

        # -------- TABLA DE DOCUMENTACIÓN --------
        tabla_docs = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("pliego_id")),
                ft.DataColumn(ft.Text("tipo")),
                ft.DataColumn(ft.Text("descripcion")),
                ft.DataColumn(ft.Text("URI")),
            ],
            rows=[
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(str(d["pliego_id"]))),
                        ft.DataCell(ft.Text(str(d["tipo"]))),
                        ft.DataCell(ft.Text(str(d["descripcion"]))),
                        ft.DataCell(ft.Text(str(d["URI"]))),
                    ]
                )
                for _, d in self.docs.iterrows()
            ],
        )

        # -------- VISUALIZADOR DE PDF --------
        visor_pdf = VisorPDF(self.docs[self.docs["pliego_id"] == self.item["ID"]])

        tabla_docs_contenedor = ft.Container(
            content=ft.Column([tabla_docs], scroll=ft.ScrollMode.ALWAYS, expand=True),
            height=self.page.height * 0.3,
            border=ft.border.all(1, ft.Colors.GREY_400),
            padding=10,
        )

        # -------- ESTRUCTURA PRINCIPAL CON BOTÓN CHATBOT --------
        self.content = ft.Column(
            [
                ft.Row(
                    [
                        ft.Text("📄 Detalles de la licitación", size=22, weight="bold", expand=True),
                        btn_chatbot,  # Botón del chatbot en la parte superior
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                grid,
                ft.Divider(),
                ft.Text("📚 Documentos relacionados", size=18, weight="bold"),
                tabla_docs_contenedor,
                ft.Divider(),
                visor_pdf,
                # ft.ElevatedButton("⬅️ Volver", on_click=lambda e: self.page.go("/")),
            ],
            spacing=15,
            scroll=ft.ScrollMode.AUTO,
        )
    
    def _abrir_chatbot(self, e):
        """Abre el chatbot con los documentos de esta licitación"""
        abrir_chatbot_licitacion(
            page=self.page,
            df_docs=self.docs,
            nombre_licitacion=self.item.get("NOMBRE_PROYECTO", "Licitación")
        )


# ===============================================================
# COMPONENTE: Visor de PDFs (sin cambios)
# ===============================================================
class VisorPDF(ft.Container):
    """
    Componente para visualizar PDFs desde URLs o rutas locales.
    """
    def __init__(self, df_docs: pd.DataFrame):
        super().__init__()
        self.df_docs = df_docs
        self.selected_doc = None
        self.viewer = ft.Container()
        self.resumen_container = ft.Container(
            content=ft.Text("Selecciona un documento para generar el resumen IA."),
            expand=True,
            border=ft.border.all(1, ft.Colors.GREY_300),
            padding=10,
        )

        self._build_ui()

    def _build_ui(self):
        self.dropdown = ft.Dropdown(
            label="Selecciona un documento para previsualizar",
            options=[ft.dropdown.Option(d["descripcion"]) for _, d in self.df_docs.iterrows()],
            width=500,
            on_change=self._on_select_doc,
        )

        self.viewer = ft.Container(
            content=ft.Text("Selecciona un documento para previsualizar."),
            expand=True,
            border=ft.border.all(1, ft.Colors.GREY_400),
            border_radius=8,
            padding=10,
        )

        self.content = ft.Row(
            [
                ft.Container(
                    ft.Column([self.dropdown, self.viewer]),
                    expand=True,
                    col={"md": 6}
                ),
                ft.Container(
                    self.resumen_container,
                    expand=True,
                    col={"md": 6}
                ),
            ],
            expand=True,
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        )

    def _on_select_doc(self, e):
        descripcion = e.control.value
        fila = self.df_docs[self.df_docs["descripcion"] == descripcion].iloc[0]
        pdf_src = fila.get("URI") or fila.get("ubicacion")

        if pdf_src.startswith("http"):
            self._mostrar_pdf_url(pdf_src)
            threading.Thread(target=self._analizar_pdf, args=(pdf_src,)).start()
        else:
            if os.path.exists(pdf_src):
                self._mostrar_pdf_local(pdf_src)
                threading.Thread(target=self._analizar_pdf, args=(pdf_src,)).start()
            else:
                self.viewer.content = ft.Text(f"⚠️ No se encontró el archivo:\n{pdf_src}", color=ft.Colors.RED)
                self.update()

    def _analizar_pdf(self, pdf_src):
        """Ejecuta el análisis IA en segundo plano."""
        self.resumen_container.content = ft.Text("🧠 Analizando el documento, por favor espera...")
        self.update()

        try:
            resumen_data = analizar_pliego(pdf_src)
            resumen_vista = ResumenIA(resumen_data)
            self.resumen_container.content = resumen_vista
        except Exception as e:
            self.resumen_container.content = ft.Text(f"❌ Error analizando el PDF:\n{e}", color=ft.Colors.RED)

        self.update()

    def _mostrar_pdf_url(self, url):
        """Muestra PDF desde una URL."""
        self.viewer.content = ft.WebView(
            url=url,
            width=800,
            height=600
        )
        self.update()

    def _mostrar_pdf_local(self, path):
        """Muestra PDF desde una ruta relativa o absoluta del proyecto."""
        base_dir = os.getcwd()
        abs_path = os.path.abspath(os.path.join(base_dir, path))
        
        if not os.path.exists(abs_path):
            self.viewer.content = ft.Text(
                f"⚠️ No se encontró el archivo:\n{abs_path}",
                color=ft.Colors.RED
            )
            self.update()
            return

        file_url = f"file:///{abs_path.replace(os.sep, '/')}"
        
        self.viewer.content = ft.Iframe(
            src=file_url,
            width=800,
            height=600,
            border_radius=8,
        )
        self.update()


# ===============================================================
# COMPONENTE: Resumen IA (sin cambios)
# ===============================================================
class ResumenIA(ft.Container):
    def __init__(self, resumen_ia: dict):
        super().__init__()
        self.resumen_ia = resumen_ia
        self.content = self._build_ui()

    def _build_ui(self):
        contrato = self.resumen_ia.get("contrato", {})
        criterios = self.resumen_ia.get("criterios", {})
        requisitos = self.resumen_ia.get("requisitos", {})

        return ft.Column(
            [
                ft.Text("🧠 Resumen IA del Pliego", size=18, weight="bold"),
                ft.Divider(),
                ft.Text(f"📄 Objeto: {contrato.get('objeto', '')}"),
                ft.Text(f"Duración: {contrato.get('duracion', '')}"),
                ft.Text(f"Presupuesto: {contrato.get('presupuesto_estimado', '')}"),
                ft.Divider(),
                ft.Text("⚙️ Criterios", size=16, weight="bold"),
                ft.Text(criterios.get("criterios_adjudicacion", "")),
                ft.Text(criterios.get("criterios_valoracion", "")),
                ft.Divider(),
                ft.Text("🧾 Requisitos", size=16, weight="bold"),
                ft.Text(requisitos.get("requisitos_licitador", "")),
                ft.Text("📜 Certificaciones:", weight="bold"),
                ft.Column(
                    [ft.Text(f"- {c}") for c in requisitos.get("certificaciones_detectadas", [])],
                    spacing=5,
                ),
            ],
            spacing=5,
            scroll="auto",
        )