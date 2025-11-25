# import flet as ft
# import pandas as pd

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

# from chatbot_licitacion import BotonChatbotFlotante

# class PaginaResultados(ft.Container):
#     def __init__(self, page: ft.Page, df_general: pd.DataFrame, df_requisitos: pd.DataFrame, df_criterios: pd.DataFrame, df_docs: pd.DataFrame, on_detalles):
#         super().__init__()
#         self.page = page
#         self.df_general = df_general
#         self.df_requisitos = df_requisitos
#         self.df_criterios = df_criterios
#         self.df_docs = df_docs
#         self.on_detalles = on_detalles

#         # Crear botón flotante
#         self.btn_chatbot_flotante = BotonChatbotFlotante(page)

#         # Agregarlo a la página
#         if self.btn_chatbot_flotante not in page.overlay:
#             page.overlay.append(self.btn_chatbot_flotante)

#         self.selected_row = None  # 👈 almacenará la fila seleccionada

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
#                     data=row,  # 👈 guardamos la fila completa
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
#             on_click=self._go_to_details,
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
#         # df = df.sort_values("FECHA_LIMITE")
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
#         """Guarda la fila seleccionada."""
#         self.selected_row = e.control.data

#         # Activar botón de chatbot con los docs de esta licitación
#         docs_licitacion = self.df_docs[self.df_docs["pliego_id"] == self.selected_row["ID"]]
#         self.btn_chatbot_flotante.activar(
#             df_docs=docs_licitacion,
#             nombre_licitacion=self.selected_row["NOMBRE_PROYECTO"]
#         )

#         self.page.snack_bar = ft.SnackBar(
#             content=ft.Text(f"✔️ Fila seleccionada: ID {self.selected_row['ID']}"),
#             bgcolor=ft.Colors.BLUE_100,
#         )
#         self.page.snack_bar.open = True
#         self.page.update()

#     def _go_to_details(self, e):
#         """Abre la página de detalles pasando la fila seleccionada."""
#         if self.selected_row is not None:
#             self.on_detalles(self.selected_row.to_dict())  # 👈 envía la fila al callback
#         else:
#             self.page.snack_bar = ft.SnackBar(
#                 content=ft.Text("⚠️ Selecciona una fila antes de continuar."),
#                 bgcolor=ft.Colors.AMBER_300,
#             )
#             self.page.snack_bar.open = True
            # self.page.update()
# -----------------------------------------------------------------------
# import flet as ft
# import pandas as pd
# import json
# import os
# from datetime import datetime
# from pathlib import Path
# from chatbot_licitacion import BotonChatbotFlotante 

# class GestorFavoritos:
#     """Clase para manejar el almacenamiento de favoritos de forma persistente"""
    
#     def __init__(self, page: ft.Page):
#         self.page = page
#         # Definir ruta del archivo de favoritos en el directorio del usuario
#         self.archivo_favoritos = self._get_archivo_path()
#         self.favoritos = self._cargar_favoritos()
    
#     def _get_archivo_path(self):
#         """Obtiene la ruta del archivo de favoritos"""
#         # Crear directorio de configuración si no existe
#         config_dir = Path.home() / ".licitaciones_app"
#         config_dir.mkdir(exist_ok=True)
#         return config_dir / "favoritos.json"
    
#     def _cargar_favoritos(self):
#         """Carga los favoritos desde archivo JSON"""
#         try:
#             if self.archivo_favoritos.exists():
#                 with open(self.archivo_favoritos, 'r', encoding='utf-8') as f:
#                     data = json.load(f)
#                     favoritos_set = set(data.get("favoritos", []))
#                     print(f"✓ Favoritos cargados desde archivo: {favoritos_set}")
#                     return favoritos_set
#             else:
#                 print("ℹ️ No se encontró archivo de favoritos, iniciando vacío")
#                 return set()
#         except Exception as e:
#             print(f"⚠️ Error al cargar favoritos: {e}")
#             return set()
    
#     def _guardar_favoritos(self):
#         """Guarda los favoritos en archivo JSON de forma persistente"""
#         try:
#             data = {
#                 "favoritos": list(self.favoritos),
#                 "fecha_actualizacion": datetime.now().isoformat()
#             }
#             with open(self.archivo_favoritos, 'w', encoding='utf-8') as f:
#                 json.dump(data, f, indent=2, ensure_ascii=False)
#             print(f"✓ Favoritos guardados en: {self.archivo_favoritos}")
#             print(f"  Total: {len(self.favoritos)} favoritos")
#         except Exception as e:
#             print(f"❌ Error al guardar favoritos: {e}")
    
#     def agregar(self, id_licitacion):
#         """Agrega una licitación a favoritos"""
#         self.favoritos.add(str(id_licitacion))
#         self._guardar_favoritos()
    
#     def quitar(self, id_licitacion):
#         """Quita una licitación de favoritos"""
#         self.favoritos.discard(str(id_licitacion))
#         self._guardar_favoritos()
    
#     def es_favorito(self, id_licitacion):
#         """Verifica si una licitación está en favoritos"""
#         return str(id_licitacion) in self.favoritos
    
#     def toggle(self, id_licitacion):
#         """Alterna el estado de favorito"""
#         if self.es_favorito(id_licitacion):
#             self.quitar(id_licitacion)
#             return False
#         else:
#             self.agregar(id_licitacion)
#             return True
    
#     def obtener_todos(self):
#         """Retorna la lista de todos los IDs favoritos"""
#         return list(self.favoritos)


# class PaginaResultados(ft.Container):
#     def __init__(self, page: ft.Page, df_general: pd.DataFrame, df_requisitos: pd.DataFrame, 
#                  df_criterios: pd.DataFrame, df_docs: pd.DataFrame, on_detalles):
#         super().__init__()
#         self.page = page
#         self.df_general = df_general
#         self.df_requisitos = df_requisitos
#         self.df_criterios = df_criterios
#         self.df_docs = df_docs
#         self.on_detalles = on_detalles

#         # Gestor de favoritos
#         self.gestor_favoritos = GestorFavoritos(page)
        
#         # Estado de filtro
#         self.mostrar_solo_favoritos = False

#         # Crear botón flotante
#         self.btn_chatbot_flotante = BotonChatbotFlotante(page)

#         # Agregarlo a la página
#         if self.btn_chatbot_flotante not in page.overlay:
#             page.overlay.append(self.btn_chatbot_flotante)

#         self.selected_row = None

#         self._build_ui()

#     def _build_ui(self):
#         # -------- CONTROLES SUPERIORES --------
#         self.btn_favorito = ft.IconButton(
#             icon=ft.Icons.STAR_BORDER,
#             icon_color=ft.Colors.GREY_400,
#             tooltip="Añadir a favoritos",
#             on_click=self._toggle_favorito,
#             disabled=True,
#         )
        
#         self.switch_filtro = ft.Switch(
#             label="Mostrar solo favoritos",
#             value=False,
#             on_change=self._toggle_filtro_favoritos,
#         )
        
#         # Botón de exportar favoritos
#         self.btn_exportar = ft.ElevatedButton(
#             "Exportar favoritos",
#             icon=ft.Icons.DOWNLOAD,
#             on_click=self._exportar_favoritos,
#             style=ft.ButtonStyle(
#                 bgcolor=ft.Colors.GREEN_600,
#                 color=ft.Colors.WHITE,
#             ),
#             disabled=len(self.gestor_favoritos.favoritos) == 0,
#         )
        
#         # Contador de favoritos
#         self.contador_favoritos = ft.Text(
#             f"⭐ {len(self.gestor_favoritos.favoritos)} favoritos",
#             size=14,
#             color=ft.Colors.BLUE_700,
#         )

#         controles_superiores = ft.Row(
#             [
#                 self.btn_favorito,
#                 ft.Container(expand=True),  # Espaciador
#                 self.contador_favoritos,
#                 self.btn_exportar,
#                 self.switch_filtro,
#             ],
#             alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
#         )

#         # -------- TABLA PRINCIPAL (GENERAL) --------
#         self.cont_general = ft.Container(
#             content=ft.Column(
#                 [self._crear_tabla_general()], 
#                 scroll=ft.ScrollMode.ALWAYS, 
#                 expand=True
#             ),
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
#             on_click=self._go_to_details,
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
#                 controles_superiores,
#                 self.cont_general,
#                 ft.Row([cont_requisitos, cont_criterios], expand=True),
#                 ft.Row([self.boton_detalles], alignment=ft.MainAxisAlignment.END),
#             ],
#             spacing=15,
#             scroll=ft.ScrollMode.AUTO,
#         )

#     def _crear_tabla_general(self):
#         """Crea la tabla general con indicadores de favoritos"""
#         # Filtrar datos si es necesario
#         if self.mostrar_solo_favoritos:
#             df_filtrado = self.df_general[
#                 self.df_general["ID"].astype(str).isin(self.gestor_favoritos.favoritos)
#             ]
#             if df_filtrado.empty:
#                 return ft.Text(
#                     "⭐ No tienes licitaciones favoritas aún",
#                     size=16,
#                     color=ft.Colors.GREY_600,
#                     text_align=ft.TextAlign.CENTER,
#                 )
#         else:
#             df_filtrado = self.df_general

#         return ft.DataTable(
#             columns=[
#                 ft.DataColumn(ft.Text("⭐")),  # Columna de favorito
#                 ft.DataColumn(ft.Text("ID")),
#                 ft.DataColumn(ft.Text("NOMBRE_PROYECTO")),
#                 ft.DataColumn(ft.Text("FECHA_LIMITE")),
#             ],
#             rows=[
#                 ft.DataRow(
#                     cells=[
#                         ft.DataCell(
#                             ft.Icon(
#                                 ft.Icons.STAR if self.gestor_favoritos.es_favorito(row["ID"]) 
#                                 else ft.Icons.STAR_BORDER,
#                                 color=ft.Colors.AMBER if self.gestor_favoritos.es_favorito(row["ID"]) 
#                                 else ft.Colors.GREY_400,
#                                 size=20,
#                             )
#                         ),
#                         ft.DataCell(ft.Text(str(row["ID"]))),
#                         ft.DataCell(ft.Text(str(row["NOMBRE_PROYECTO"]))),
#                         ft.DataCell(ft.Text(str(row["FECHA_LIMITE"]))),
#                     ],
#                     data=row,
#                     on_select_changed=self._on_row_click,
#                 )
#                 for _, row in df_filtrado.iterrows()
#             ],
#         )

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
#         """Guarda la fila seleccionada y actualiza el botón de favorito"""
#         self.selected_row = e.control.data

#         # Actualizar botón de favorito
#         es_favorito = self.gestor_favoritos.es_favorito(self.selected_row["ID"])
#         self.btn_favorito.icon = ft.Icons.STAR if es_favorito else ft.Icons.STAR_BORDER
#         self.btn_favorito.icon_color = ft.Colors.AMBER if es_favorito else ft.Colors.GREY_400
#         self.btn_favorito.tooltip = "Quitar de favoritos" if es_favorito else "Añadir a favoritos"
#         self.btn_favorito.disabled = False

#         # Activar botón de chatbot con los docs de esta licitación
#         docs_licitacion = self.df_docs[self.df_docs["pliego_id"] == self.selected_row["ID"]]
#         self.btn_chatbot_flotante.activar(
#             df_docs=docs_licitacion,
#             nombre_licitacion=self.selected_row["NOMBRE_PROYECTO"]
#         )

#         self.page.snack_bar = ft.SnackBar(
#             content=ft.Text(f"✔️ Fila seleccionada: ID {self.selected_row['ID']}"),
#             bgcolor=ft.Colors.BLUE_100,
#         )
#         self.page.snack_bar.open = True
#         self.page.update()

#     def _toggle_favorito(self, e):
#         """Agrega o quita de favoritos la fila seleccionada"""
#         if self.selected_row is None:
#             return

#         id_licitacion = self.selected_row["ID"]
#         es_favorito = self.gestor_favoritos.toggle(id_licitacion)

#         # Actualizar botón
#         self.btn_favorito.icon = ft.Icons.STAR if es_favorito else ft.Icons.STAR_BORDER
#         self.btn_favorito.icon_color = ft.Colors.AMBER if es_favorito else ft.Colors.GREY_400
#         self.btn_favorito.tooltip = "Quitar de favoritos" if es_favorito else "Añadir a favoritos"

#         # Actualizar contador
#         self.contador_favoritos.value = f"⭐ {len(self.gestor_favoritos.favoritos)} favoritos"
        
#         # Actualizar botón de exportar
#         self.btn_exportar.disabled = len(self.gestor_favoritos.favoritos) == 0

#         # Actualizar tabla si estamos en modo favoritos
#         if self.mostrar_solo_favoritos:
#             self._refrescar_tabla()

#         # Mostrar notificación
#         mensaje = "✨ Añadido a favoritos" if es_favorito else "🗑️ Quitado de favoritos"
#         self.page.snack_bar = ft.SnackBar(
#             content=ft.Text(mensaje),
#             bgcolor=ft.Colors.GREEN_100 if es_favorito else ft.Colors.GREY_300,
#         )
#         self.page.snack_bar.open = True
#         self.page.update()

#     def _toggle_filtro_favoritos(self, e):
#         """Activa/desactiva el filtro de favoritos"""
#         self.mostrar_solo_favoritos = e.control.value
#         self._refrescar_tabla()

#     def _refrescar_tabla(self):
#         """Refresca la tabla general"""
#         self.cont_general.content.controls[0] = self._crear_tabla_general()
#         self.page.update()
    
#     def _exportar_favoritos(self, e):
#         """Exporta las licitaciones favoritas a un archivo Excel"""
#         try:
#             # Obtener IDs de favoritos
#             ids_favoritos = self.gestor_favoritos.obtener_todos()
            
#             if not ids_favoritos:
#                 self.page.snack_bar = ft.SnackBar(
#                     content=ft.Text("⚠️ No hay favoritos para exportar"),
#                     bgcolor=ft.Colors.AMBER_300,
#                 )
#                 self.page.snack_bar.open = True
#                 self.page.update()
#                 return
            
#             # Filtrar DataFrames por favoritos
#             df_general_fav = self.df_general[
#                 self.df_general["ID"].astype(str).isin(ids_favoritos)
#             ].copy()
            
#             # Preparar datos para exportar
#             with pd.ExcelWriter('Licitaciones_Favoritas.xlsx', engine='openpyxl') as writer:
#                 # Hoja 1: Información General
#                 df_general_fav.to_excel(writer, sheet_name='General', index=False)
                
#                 # Hoja 2: Requisitos de las licitaciones favoritas
#                 df_req_fav = self.df_requisitos[
#                     self.df_requisitos["pliego_id"].astype(str).isin(ids_favoritos)
#                 ]
#                 if not df_req_fav.empty:
#                     df_req_fav.to_excel(writer, sheet_name='Requisitos', index=False)
                
#                 # Hoja 3: Criterios de las licitaciones favoritas
#                 df_crit_fav = self.df_criterios[
#                     self.df_criterios["pliego_id"].astype(str).isin(ids_favoritos)
#                 ]
#                 if not df_crit_fav.empty:
#                     df_crit_fav.to_excel(writer, sheet_name='Criterios', index=False)
                
#                 # Hoja 4: Documentos de las licitaciones favoritas
#                 df_docs_fav = self.df_docs[
#                     self.df_docs["pliego_id"].astype(str).isin(ids_favoritos)
#                 ]
#                 if not df_docs_fav.empty:
#                     df_docs_fav.to_excel(writer, sheet_name='Documentos', index=False)
            
#             # Crear metadatos del archivo
#             timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
#             self.page.snack_bar = ft.SnackBar(
#                 content=ft.Text(
#                     f"✅ Archivo exportado: Licitaciones_Favoritas.xlsx\n"
#                     f"📊 {len(df_general_fav)} licitaciones exportadas"
#                 ),
#                 bgcolor=ft.Colors.GREEN_100,
#                 duration=5000,
#             )
#             self.page.snack_bar.open = True
#             self.page.update()
            
#         except Exception as ex:
#             self.page.snack_bar = ft.SnackBar(
#                 content=ft.Text(f"❌ Error al exportar: {str(ex)}"),
#                 bgcolor=ft.Colors.RED_100,
#             )
#             self.page.snack_bar.open = True
#             self.page.update()

#     def _go_to_details(self, e):
#         """Abre la página de detalles pasando la fila seleccionada"""
#         if self.selected_row is not None:
#             self.on_detalles(self.selected_row.to_dict())
#         else:
#             self.page.snack_bar = ft.SnackBar(
#                 content=ft.Text("⚠️ Selecciona una fila antes de continuar."),
#                 bgcolor=ft.Colors.AMBER_300,
#             )
#             self.page.snack_bar.open = True
#             self.page.update()

# ----------------------------------------------------------------


import flet as ft
import pandas as pd
import json
import os
from datetime import datetime
from pathlib import Path
from chatbot_licitacion import BotonChatbotFlotante 

class GestorFavoritos:
    """Clase para manejar el almacenamiento de favoritos de forma persistente"""
    
    def __init__(self, page: ft.Page):
        self.page = page
        self.archivo_favoritos = self._get_archivo_path()
        self.favoritos = self._cargar_favoritos()
    
    def _get_archivo_path(self):
        """Obtiene la ruta del archivo de favoritos"""
        config_dir = Path.home() / ".licitaciones_app"
        config_dir.mkdir(exist_ok=True)
        return config_dir / "favoritos.json"
    
    def _cargar_favoritos(self):
        """Carga los favoritos desde archivo JSON"""
        try:
            if self.archivo_favoritos.exists():
                with open(self.archivo_favoritos, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    favoritos_set = set(data.get("favoritos", []))
                    print(f"✓ Favoritos cargados desde archivo: {favoritos_set}")
                    return favoritos_set
            else:
                print("ℹ️ No se encontró archivo de favoritos, iniciando vacío")
                return set()
        except Exception as e:
            print(f"⚠️ Error al cargar favoritos: {e}")
            return set()
    
    def _guardar_favoritos(self):
        """Guarda los favoritos en archivo JSON de forma persistente"""
        try:
            data = {
                "favoritos": list(self.favoritos),
                "fecha_actualizacion": datetime.now().isoformat()
            }
            with open(self.archivo_favoritos, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            print(f"✓ Favoritos guardados en: {self.archivo_favoritos}")
            print(f"  Total: {len(self.favoritos)} favoritos")
        except Exception as e:
            print(f"❌ Error al guardar favoritos: {e}")
    
    def agregar(self, id_licitacion):
        """Agrega una licitación a favoritos"""
        self.favoritos.add(str(id_licitacion))
        self._guardar_favoritos()
    
    def quitar(self, id_licitacion):
        """Quita una licitación de favoritos"""
        self.favoritos.discard(str(id_licitacion))
        self._guardar_favoritos()
    
    def es_favorito(self, id_licitacion):
        """Verifica si una licitación está en favoritos"""
        return str(id_licitacion) in self.favoritos
    
    def toggle(self, id_licitacion):
        """Alterna el estado de favorito"""
        if self.es_favorito(id_licitacion):
            self.quitar(id_licitacion)
            return False
        else:
            self.agregar(id_licitacion)
            return True
    
    def obtener_todos(self):
        """Retorna la lista de todos los IDs favoritos"""
        return list(self.favoritos)


class PaginaResultados(ft.Container):
    def __init__(self, page: ft.Page, df_general: pd.DataFrame, df_requisitos: pd.DataFrame, 
                 df_criterios: pd.DataFrame, df_docs: pd.DataFrame, on_detalles, 
                 filtros_aplicados=None, on_aplicar_filtros=None, df_completo=None):
        super().__init__()
        self.page = page
        self.df_general = df_general
        self.df_general_completo = df_completo if df_completo is not None else df_general
        self.df_requisitos = df_requisitos
        self.df_criterios = df_criterios
        self.df_docs = df_docs
        self.on_detalles = on_detalles
        self.on_aplicar_filtros = on_aplicar_filtros
        
        # Guardar filtros aplicados
        self.filtros_aplicados = filtros_aplicados or {}
        
        # Controles de filtros editables
        self.filtro_controls = {}

        # Gestor de favoritos
        self.gestor_favoritos = GestorFavoritos(page)
        
        # Estado de filtro
        self.mostrar_solo_favoritos = False
        
        # Estado de la barra lateral
        self.sidebar_visible = True

        # Crear botón flotante
        self.btn_chatbot_flotante = BotonChatbotFlotante(page)

        # Agregarlo a la página
        if self.btn_chatbot_flotante not in page.overlay:
            page.overlay.append(self.btn_chatbot_flotante)

        self.selected_row = None

        self._build_ui()

    def _crear_sidebar(self):
        """Crea la barra lateral con filtros y favoritos"""
        
        # Sección de filtros EDITABLES
        filtros_widgets = [
            ft.Text("🔍 Filtros de Búsqueda", 
                   size=16, 
                   weight=ft.FontWeight.BOLD,
                   color=ft.Colors.BLUE_700)
        ]
        
        # Crear controles editables para cada tipo de filtro común
        self.filtro_controls = {}
        
        # Filtro de texto: Nombre del proyecto
        self.filtro_controls['nombre_proyecto'] = ft.TextField(
            label="Nombre del proyecto",
            value=self.filtros_aplicados.get('nombre_proyecto', ''),
            hint_text="Buscar por nombre...",
            border_color=ft.Colors.BLUE_300,
            dense=True,
        )
        
        # Filtro de presupuesto
        self.filtro_controls['presupuesto_min'] = ft.TextField(
            label="Presupuesto mínimo",
            value=self.filtros_aplicados.get('presupuesto_min', ''),
            hint_text="Ej: 50000",
            border_color=ft.Colors.BLUE_300,
            dense=True,
            keyboard_type=ft.KeyboardType.NUMBER,
        )
        
        self.filtro_controls['presupuesto_max'] = ft.TextField(
            label="Presupuesto máximo",
            value=self.filtros_aplicados.get('presupuesto_max', ''),
            hint_text="Ej: 500000",
            border_color=ft.Colors.BLUE_300,
            dense=True,
            keyboard_type=ft.KeyboardType.NUMBER,
        )
        
        # Filtro de fechas
        self.filtro_controls['fecha_desde'] = ft.TextField(
            label="Fecha desde",
            value=self.filtros_aplicados.get('fecha_desde', ''),
            hint_text="YYYY-MM-DD",
            border_color=ft.Colors.BLUE_300,
            dense=True,
        )
        
        self.filtro_controls['fecha_hasta'] = ft.TextField(
            label="Fecha hasta",
            value=self.filtros_aplicados.get('fecha_hasta', ''),
            hint_text="YYYY-MM-DD",
            border_color=ft.Colors.BLUE_300,
            dense=True,
        )
        
        # Filtro de categoría/tipo
        self.filtro_controls['categoria'] = ft.TextField(
            label="Categoría",
            value=self.filtros_aplicados.get('categoria', ''),
            hint_text="Ej: Obras, Servicios...",
            border_color=ft.Colors.BLUE_300,
            dense=True,
        )
        
        # Añadir todos los controles a la lista
        for control in self.filtro_controls.values():
            filtros_widgets.append(control)
        
        # Botones de acción para filtros
        btn_aplicar_filtros = ft.ElevatedButton(
            "Aplicar filtros",
            icon=ft.Icons.SEARCH,
            on_click=self._aplicar_filtros_editados,
            style=ft.ButtonStyle(
                bgcolor=ft.Colors.BLUE_600,
                color=ft.Colors.WHITE,
            ),
        )
        
        btn_limpiar_filtros = ft.OutlinedButton(
            "Limpiar todo",
            icon=ft.Icons.CLEAR,
            on_click=self._limpiar_filtros,
            style=ft.ButtonStyle(
                color=ft.Colors.RED_600,
            ),
        )
        
        filtros_widgets.append(
            ft.Row([btn_aplicar_filtros, btn_limpiar_filtros], spacing=5)
        )
        
        # Sección de favoritos
        self.contador_favoritos_sidebar = ft.Text(
            f"⭐ {len(self.gestor_favoritos.favoritos)} favoritos",
            size=14,
            weight=ft.FontWeight.BOLD,
            color=ft.Colors.AMBER_700,
        )
        
        self.switch_filtro_sidebar = ft.Switch(
            label="Solo favoritos",
            value=False,
            on_change=self._toggle_filtro_favoritos,
        )
        
        self.btn_exportar_sidebar = ft.ElevatedButton(
            "Exportar favoritos",
            icon=ft.Icons.DOWNLOAD,
            on_click=self._exportar_favoritos,
            style=ft.ButtonStyle(
                bgcolor=ft.Colors.GREEN_600,
                color=ft.Colors.WHITE,
            ),
            disabled=len(self.gestor_favoritos.favoritos) == 0,
        )
        
        # Botón para agregar/quitar favorito
        self.btn_favorito_sidebar = ft.ElevatedButton(
            "Marcar como favorito",
            icon=ft.Icons.STAR_BORDER,
            icon_color=ft.Colors.AMBER,
            on_click=self._toggle_favorito,
            disabled=True,
            style=ft.ButtonStyle(
                bgcolor=ft.Colors.BLUE_50,
            ),
        )
        
        # Construir la sidebar
        sidebar = ft.Container(
            content=ft.Column([
                ft.Text("⚙️ Panel de Control", 
                       size=18, 
                       weight=ft.FontWeight.BOLD,
                       color=ft.Colors.BLUE_900),
                ft.Divider(height=20, color=ft.Colors.BLUE_200),
                
                # Filtros editables
                ft.Container(
                    content=ft.Column(
                        filtros_widgets,
                        spacing=8,
                        scroll=ft.ScrollMode.AUTO,
                    ),
                    height=380,
                ),
                
                ft.Divider(height=20, color=ft.Colors.BLUE_200),
                
                # Favoritos
                ft.Text("⭐ Gestión de Favoritos", 
                       size=16, 
                       weight=ft.FontWeight.BOLD,
                       color=ft.Colors.AMBER_700),
                self.contador_favoritos_sidebar,
                self.btn_favorito_sidebar,
                self.switch_filtro_sidebar,
                self.btn_exportar_sidebar,
                
            ], spacing=10, scroll=ft.ScrollMode.AUTO),
            width=300,
            padding=15,
            bgcolor=ft.Colors.GREY_50,
            border=ft.border.only(right=ft.BorderSide(1, ft.Colors.GREY_300)),
        )
        
        return sidebar

    def _build_ui(self):
        # Botón para toggle de sidebar
        self.btn_toggle_sidebar = ft.IconButton(
            icon=ft.Icons.MENU,
            icon_color=ft.Colors.BLUE_700,
            tooltip="Mostrar/Ocultar panel lateral",
            on_click=self._toggle_sidebar,
        )
        
        # Crear sidebar
        self.sidebar = self._crear_sidebar()
        
        # -------- TABLA PRINCIPAL (GENERAL) --------
        self.cont_general = ft.Container(
            content=ft.Column(
                [self._crear_tabla_general()], 
                scroll=ft.ScrollMode.ALWAYS, 
                expand=True
            ),
            height=self.page.height * 0.6,
            border=ft.border.all(1, ft.Colors.GREY_400),
            border_radius=10,
            padding=10,
        )

        # self.cont_general = ft.Container(
        #     content=ft.Scrollable(
        #         content = self._crear_tabla_general(), 
        #         scroll=ft.ScrollMode.ALWAYS, 
        #         expand=True
        #     ),
        #     height=self.page.height * 0.6,
        #     border=ft.border.all(1, ft.Colors.GREY_400),
        #     border_radius=10,
        #     padding=10,
        # )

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

        # -------- CONTENIDO PRINCIPAL --------
        contenido_principal = ft.Column(
            [
                ft.Row([
                    self.btn_toggle_sidebar,
                    ft.Text("📄 Resultados de Búsqueda", size=22, weight=ft.FontWeight.BOLD),
                ], spacing=10),
                self.cont_general,
                ft.Row([cont_requisitos, cont_criterios], expand=True),
                ft.Row([self.boton_detalles], alignment=ft.MainAxisAlignment.END),
            ],
            spacing=15,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )

        # -------- ESTRUCTURA FINAL CON SIDEBAR --------
        self.content = ft.Row(
            [
                self.sidebar,
                ft.Container(
                    content=contenido_principal,
                    expand=True,
                    padding=10,
                )
            ],
            spacing=0,
            expand=True,
        )

    def _toggle_sidebar(self, e):
        """Muestra u oculta la barra lateral"""
        self.sidebar_visible = not self.sidebar_visible
        self.sidebar.visible = self.sidebar_visible
        self.btn_toggle_sidebar.icon = ft.Icons.MENU_OPEN if self.sidebar_visible else ft.Icons.MENU
        self.page.update()

    def _crear_tabla_general(self):
        """Crea la tabla general con indicadores de favoritos"""
        if self.mostrar_solo_favoritos:
            df_filtrado = self.df_general[
                self.df_general["ID"].astype(str).isin(self.gestor_favoritos.favoritos)
            ]
            if df_filtrado.empty:
                return ft.Text(
                    "⭐ No tienes licitaciones favoritas aún",
                    size=16,
                    color=ft.Colors.GREY_600,
                    text_align=ft.TextAlign.CENTER,
                )
        else:
            df_filtrado = self.df_general

        return ft.DataTable(
            data_row_min_height=20,
            data_row_max_height=80,
            column_spacing=15,
            columns=[
                ft.DataColumn(ft.Text("⭐")),
                # ft.DataColumn(ft.Text("ID", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("NOMBRE_PROYECTO", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("ENTIDAD", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("IMPORTE", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("FECHA PUBLICACIÓN", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("FECHA LIMITE", weight=ft.FontWeight.BOLD)),
            ],
            rows=[
                ft.DataRow(
                    cells=[
                        ft.DataCell(
                            ft.Icon(
                                ft.Icons.STAR if self.gestor_favoritos.es_favorito(row["ID"]) 
                                else ft.Icons.STAR_BORDER,
                                color=ft.Colors.AMBER if self.gestor_favoritos.es_favorito(row["ID"]) 
                                else ft.Colors.GREY_400,
                                size=20,
                            )
                        ),
                        # ft.DataCell(ft.Text(str(row["ID"]))),
                        ft.DataCell(
                            ft.Container(
                                content=ft.Text(
                                    str(row["NOMBRE_PROYECTO"]),
                                    max_lines=None,
                                    overflow=ft.TextOverflow.VISIBLE,
                                ),
                                width =( self.page.width*.92)*.39
                                # width=350,  # Ancho aquí
                            )
                        ),
                        ft.DataCell(
                            ft.Container(
                                content=ft.Text(
                                    str(row["ENTIDAD"]),
                                    max_lines=None,
                                    overflow=ft.TextOverflow.VISIBLE,
                                ),
                                width =( self.page.width*.92)*.24
                            )
                        ),
                        ft.DataCell(
                            ft.Container(
                                content=ft.Text(str(row["IMPORTE"])),
                                width =( self.page.width*.92)*.15
                            )
                        ),
                        ft.DataCell(
                            ft.Container(
                                content=ft.Text(str(row["FECHA_ACTUALIZACION"]).split("T")[0]),
                                width =( self.page.width*.92)*.11
                            )
                        ),
                        ft.DataCell(
                            ft.Container(
                                content=ft.Text(str(row["FECHA_LIMITE"])),
                                width =( self.page.width*.92)*.11
                            )
                        ),
                    ],
                    data=row,
                    on_select_changed=self._on_row_click,
                )
                for _, row in df_filtrado.iterrows()
            ],
        )

    def _make_table(self, df, columnas):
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
        """Guarda la fila seleccionada y actualiza el botón de favorito"""
        self.selected_row = e.control.data

        # Actualizar botón de favorito en sidebar
        es_favorito = self.gestor_favoritos.es_favorito(self.selected_row["ID"])
        self.btn_favorito_sidebar.text = "Quitar de favoritos" if es_favorito else "Marcar como favorito"
        self.btn_favorito_sidebar.icon = ft.Icons.STAR if es_favorito else ft.Icons.STAR_BORDER
        self.btn_favorito_sidebar.disabled = False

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

    def _toggle_favorito(self, e):
        """Agrega o quita de favoritos la fila seleccionada"""
        if self.selected_row is None:
            return

        id_licitacion = self.selected_row["ID"]
        es_favorito = self.gestor_favoritos.toggle(id_licitacion)

        # Actualizar botón en sidebar
        self.btn_favorito_sidebar.text = "Quitar de favoritos" if es_favorito else "Marcar como favorito"
        self.btn_favorito_sidebar.icon = ft.Icons.STAR if es_favorito else ft.Icons.STAR_BORDER

        # Actualizar contador
        self.contador_favoritos_sidebar.value = f"⭐ {len(self.gestor_favoritos.favoritos)} favoritos"
        
        # Actualizar botón de exportar
        self.btn_exportar_sidebar.disabled = len(self.gestor_favoritos.favoritos) == 0

        # Actualizar tabla si estamos en modo favoritos
        if self.mostrar_solo_favoritos:
            self._refrescar_tabla()

        # Mostrar notificación
        mensaje = "✨ Añadido a favoritos" if es_favorito else "🗑️ Quitado de favoritos"
        self.page.snack_bar = ft.SnackBar(
            content=ft.Text(mensaje),
            bgcolor=ft.Colors.GREEN_100 if es_favorito else ft.Colors.GREY_300,
        )
        self.page.snack_bar.open = True
        self.page.update()

    def _toggle_filtro_favoritos(self, e):
        """Activa/desactiva el filtro de favoritos"""
        self.mostrar_solo_favoritos = e.control.value
        self._refrescar_tabla()

    def _refrescar_tabla(self):
        """Refresca la tabla general"""
        self.cont_general.content.controls[0] = self._crear_tabla_general()
        self.page.update()
    
    def _exportar_favoritos(self, e):
        """Exporta las licitaciones favoritas a un archivo Excel"""
        try:
            ids_favoritos = self.gestor_favoritos.obtener_todos()
            
            if not ids_favoritos:
                self.page.snack_bar = ft.SnackBar(
                    content=ft.Text("⚠️ No hay favoritos para exportar"),
                    bgcolor=ft.Colors.AMBER_300,
                )
                self.page.snack_bar.open = True
                self.page.update()
                return
            
            df_general_fav = self.df_general[
                self.df_general["ID"].astype(str).isin(ids_favoritos)
            ].copy()
            
            with pd.ExcelWriter('Licitaciones_Favoritas.xlsx', engine='openpyxl') as writer:
                df_general_fav.to_excel(writer, sheet_name='General', index=False)
                
                df_req_fav = self.df_requisitos[
                    self.df_requisitos["pliego_id"].astype(str).isin(ids_favoritos)
                ]
                if not df_req_fav.empty:
                    df_req_fav.to_excel(writer, sheet_name='Requisitos', index=False)
                
                df_crit_fav = self.df_criterios[
                    self.df_criterios["pliego_id"].astype(str).isin(ids_favoritos)
                ]
                if not df_crit_fav.empty:
                    df_crit_fav.to_excel(writer, sheet_name='Criterios', index=False)
                
                df_docs_fav = self.df_docs[
                    self.df_docs["pliego_id"].astype(str).isin(ids_favoritos)
                ]
                if not df_docs_fav.empty:
                    df_docs_fav.to_excel(writer, sheet_name='Documentos', index=False)
            
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            self.page.snack_bar = ft.SnackBar(
                content=ft.Text(
                    f"✅ Archivo exportado: Licitaciones_Favoritas.xlsx\n"
                    f"📊 {len(df_general_fav)} licitaciones exportadas"
                ),
                bgcolor=ft.Colors.GREEN_100,
                duration=5000,
            )
            self.page.snack_bar.open = True
            self.page.update()
            
        except Exception as ex:
            self.page.snack_bar = ft.SnackBar(
                content=ft.Text(f"❌ Error al exportar: {str(ex)}"),
                bgcolor=ft.Colors.RED_100,
            )
            self.page.snack_bar.open = True
            self.page.update()

    def _go_to_details(self, e):
        """Abre la página de detalles pasando la fila seleccionada"""
        if self.selected_row is not None:
            self.on_detalles(self.selected_row.to_dict())
        else:
            self.page.snack_bar = ft.SnackBar(
                content=ft.Text("⚠️ Selecciona una fila antes de continuar."),
                bgcolor=ft.Colors.AMBER_300,
            )
            self.page.snack_bar.open = True
            self.page.update()

    def _aplicar_filtros_editados(self, e):
        """Aplica los filtros editados en la barra lateral"""
        # Recoger valores de los controles
        nuevos_filtros = {}
        for key, control in self.filtro_controls.items():
            if control.value and control.value.strip():
                nuevos_filtros[key] = control.value.strip()
        
        # Actualizar filtros aplicados
        self.filtros_aplicados = nuevos_filtros
        
        # Si hay un callback para aplicar filtros (para refiltrar desde la fuente original)
        if self.on_aplicar_filtros:
            try:
                # Llamar al callback que debería devolver nuevos dataframes filtrados
                nuevos_dfs = self.on_aplicar_filtros(nuevos_filtros)
                if nuevos_dfs:
                    self.df_general = nuevos_dfs.get('df_general', self.df_general)
                    self.df_requisitos = nuevos_dfs.get('df_requisitos', self.df_requisitos)
                    self.df_criterios = nuevos_dfs.get('df_criterios', self.df_criterios)
                    self.df_docs = nuevos_dfs.get('df_docs', self.df_docs)
            except Exception as ex:
                print(f"Error al aplicar filtros: {ex}")
        else:
            # Aplicar filtros localmente al dataframe completo
            self._aplicar_filtros_locales(nuevos_filtros)
        
        # Refrescar la vista
        self._refrescar_tabla()
        
        # Notificar al usuario
        self.page.snack_bar = ft.SnackBar(
            content=ft.Text(f"✅ Filtros aplicados ({len(nuevos_filtros)} activos)"),
            bgcolor=ft.Colors.GREEN_100,
        )
        self.page.snack_bar.open = True
        self.page.update()
    
    def _aplicar_filtros_locales(self, filtros):
        """Aplica filtros localmente al dataframe"""
        df_filtrado = self.df_general_completo.copy()
        
        # Filtrar por nombre de proyecto
        if 'nombre_proyecto' in filtros and filtros['nombre_proyecto']:
            df_filtrado = df_filtrado[
                df_filtrado['NOMBRE_PROYECTO'].str.contains(
                    filtros['nombre_proyecto'], 
                    case=False, 
                    na=False
                )
            ]
        
        # Filtrar por presupuesto mínimo
        if 'presupuesto_min' in filtros and filtros['presupuesto_min']:
            try:
                min_val = float(filtros['presupuesto_min'])
                if 'PRESUPUESTO' in df_filtrado.columns:
                    df_filtrado = df_filtrado[df_filtrado['PRESUPUESTO'] >= min_val]
            except ValueError:
                pass
        
        # Filtrar por presupuesto máximo
        if 'presupuesto_max' in filtros and filtros['presupuesto_max']:
            try:
                max_val = float(filtros['presupuesto_max'])
                if 'PRESUPUESTO' in df_filtrado.columns:
                    df_filtrado = df_filtrado[df_filtrado['PRESUPUESTO'] <= max_val]
            except ValueError:
                pass
        
        # Filtrar por fecha desde
        if 'fecha_desde' in filtros and filtros['fecha_desde']:
            try:
                if 'FECHA_LIMITE' in df_filtrado.columns:
                    df_filtrado['FECHA_LIMITE'] = pd.to_datetime(df_filtrado['FECHA_LIMITE'], errors='coerce')
                    fecha_desde = pd.to_datetime(filtros['fecha_desde'])
                    df_filtrado = df_filtrado[df_filtrado['FECHA_LIMITE'] >= fecha_desde]
            except:
                pass
        
        # Filtrar por fecha hasta
        if 'fecha_hasta' in filtros and filtros['fecha_hasta']:
            try:
                if 'FECHA_LIMITE' in df_filtrado.columns:
                    df_filtrado['FECHA_LIMITE'] = pd.to_datetime(df_filtrado['FECHA_LIMITE'], errors='coerce')
                    fecha_hasta = pd.to_datetime(filtros['fecha_hasta'])
                    df_filtrado = df_filtrado[df_filtrado['FECHA_LIMITE'] <= fecha_hasta]
            except:
                pass
        
        # Filtrar por categoría
        if 'categoria' in filtros and filtros['categoria']:
            if 'CATEGORIA' in df_filtrado.columns:
                df_filtrado = df_filtrado[
                    df_filtrado['CATEGORIA'].str.contains(
                        filtros['categoria'], 
                        case=False, 
                        na=False
                    )
                ]
        
        self.df_general = df_filtrado
    
    def _limpiar_filtros(self, e):
        """Limpia todos los filtros y restaura los datos originales"""
        # Limpiar controles
        for control in self.filtro_controls.values():
            control.value = ""
        
        # Limpiar filtros aplicados
        self.filtros_aplicados = {}
        
        # Restaurar dataframe original
        self.df_general = self.df_general_completo.copy()
        
        # Refrescar vista
        self._refrescar_tabla()
        
        # Notificar
        self.page.snack_bar = ft.SnackBar(
            content=ft.Text("🧹 Filtros limpiados - Mostrando todos los resultados"),
            bgcolor=ft.Colors.BLUE_100,
        )
        self.page.snack_bar.open = True
        self.page.update()