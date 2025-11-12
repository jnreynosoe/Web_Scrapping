# import flet as ft
# import json
# import os
# from datetime import datetime

# # ===============================================================
# # COMPONENTE: Diálogo para guardar una búsqueda
# # ===============================================================
# class DialogoGuardarBusqueda(ft.AlertDialog):
#     def __init__(self, filtros, on_guardar):
#         super().__init__()
#         self.filtros = filtros
#         self.on_guardar = on_guardar
#         self._build_ui()

#     def _build_ui(self):
#         self.txt_nombre = ft.TextField(
#             label="Nombre de la búsqueda",
#             hint_text="Ej. Licitaciones de tecnología Madrid",
#             width=400,
#             autofocus=True
#         )

#         self.txt_descripcion = ft.TextField(
#             label="Descripción (opcional)",
#             multiline=True,
#             min_lines=2,
#             width=400
#         )

#         self.txt_categoria = ft.TextField(
#             label="Categoría (opcional)",
#             hint_text="Ej. Tecnología, Construcción, Servicios...",
#             width=400
#         )

#         self.title = ft.Text("💾 Guardar búsqueda actual", size=18, weight="bold")

#         self.content = ft.Container(
#             ft.Column(
#                 [
#                     self.txt_nombre,
#                     self.txt_categoria,
#                     self.txt_descripcion,
#                 ],
#                 spacing=10
#             ),
#             width=420
#         )

#         self.actions = [
#             ft.TextButton("Cancelar", on_click=self._cancelar),
#             ft.ElevatedButton(
#                 "Guardar",
#                 icon=ft.Icons.SAVE,
#                 on_click=self._guardar,
#                 style=ft.ButtonStyle(
#                     bgcolor=ft.Colors.BLUE_500,
#                     color=ft.Colors.WHITE
#                 )
#             )
#         ]

#     def _guardar(self, e):
#         nombre = self.txt_nombre.value.strip()
#         if not nombre:
#             self.txt_nombre.error_text = "El nombre es obligatorio"
#             self.txt_nombre.update()
#             return

#         busqueda = {
#             "nombre": nombre,
#             "descripcion": self.txt_descripcion.value.strip(),
#             "categoria": self.txt_categoria.value.strip(),
#             "filtros": self.filtros,
#             "fecha": datetime.now().strftime("%Y-%m-%d %H:%M")
#         }

#         self.on_guardar(busqueda)
#         self.open = False
#         self.update()

#     def _cancelar(self, e):
#         self.open = False
#         self.update()


# # ===============================================================
# # COMPONENTE: Gestor de búsquedas guardadas
# # ===============================================================
# class GestorBusquedas:
#     def __init__(self, archivo="busquedas_guardadas.json"):
#         self.archivo = archivo
#         self.busquedas = self._cargar()

#     def _cargar(self):
#         if os.path.exists(self.archivo):
#             with open(self.archivo, "r", encoding="utf-8") as f:
#                 return json.load(f)
#         return []

#     def guardar_busqueda(self, busqueda):
#         # Evitar duplicados por nombre
#         for i, b in enumerate(self.busquedas):
#             if b["nombre"].lower() == busqueda["nombre"].lower():
#                 self.busquedas[i] = busqueda
#                 break
#         else:
#             self.busquedas.append(busqueda)
#         self._guardar_archivo()

#     def eliminar_busqueda(self, nombre):
#         self.busquedas = [b for b in self.busquedas if b["nombre"] != nombre]
#         self._guardar_archivo()

#     def _guardar_archivo(self):
#         with open(self.archivo, "w", encoding="utf-8") as f:
#             json.dump(self.busquedas, f, ensure_ascii=False, indent=2)

#     def obtener_busquedas(self):
#         return self.busquedas


# # ===============================================================
# # COMPONENTE: Panel de búsquedas guardadas
# # ===============================================================
# class PanelBusquedasGuardadas(ft.Container):
#     def __init__(self, gestor: GestorBusquedas, on_aplicar, on_eliminar):
#         super().__init__()
#         self.gestor = gestor
#         self.on_aplicar = on_aplicar
#         self.on_eliminar = on_eliminar
#         self._build_ui()

#     def _build_ui(self):
#         self.lista = ft.Column(spacing=5, scroll=ft.ScrollMode.AUTO)
#         self.actualizar_lista()

#         self.content = ft.Column(
#             [
#                 ft.Text("🔖 Búsquedas guardadas", size=16, weight="bold"),
#                 self.lista
#             ],
#             spacing=10
#         )

#     def actualizar_lista(self):
#         self.lista.controls.clear()
#         busquedas = self.gestor.obtener_busquedas()

#         if not busquedas:
#             self.lista.controls.append(
#                 ft.Text("No hay búsquedas guardadas", color=ft.Colors.GREY_600)
#             )
#         else:
#             for busq in busquedas:
#                 self.lista.controls.append(
#                     self._crear_tarjeta(busq)
#                 )
#         self.update()

#     def _crear_tarjeta(self, busqueda):
#         return ft.Container(
#             content=ft.Row(
#                 [
#                     ft.Column(
#                         [
#                             ft.Text(busqueda["nombre"], weight="bold"),
#                             ft.Text(
#                                 f"{busqueda.get('categoria', '')} — {busqueda['fecha']}",
#                                 size=12,
#                                 color=ft.Colors.GREY_600
#                             ),
#                         ],
#                         expand=True
#                     ),
#                     ft.IconButton(
#                         icon=ft.Icons.PLAY_ARROW,
#                         tooltip="Aplicar búsqueda",
#                         on_click=lambda e, b=busqueda: self.on_aplicar(b)
#                     ),
#                     ft.IconButton(
#                         icon=ft.Icons.DELETE,
#                         tooltip="Eliminar",
#                         icon_color=ft.Colors.RED_400,
#                         on_click=lambda e, b=busqueda: self._confirmar_eliminar(b)
#                     ),
#                 ],
#                 alignment=ft.MainAxisAlignment.SPACE_BETWEEN
#             ),
#             border=ft.border.all(1, ft.Colors.GREY_300),
#             border_radius=8,
#             padding=10
#         )

#     def _confirmar_eliminar(self, busqueda):
#         self.on_eliminar(busqueda)
#         self.actualizar_lista()

# import flet as ft
# import json
# import os
# from datetime import datetime

# # ===============================================================
# # COMPONENTE: Diálogo mejorado para guardar una búsqueda
# # ===============================================================
# class DialogoGuardarBusqueda(ft.AlertDialog):
#     def __init__(self, filtros, on_guardar):
#         super().__init__()
#         self.filtros = filtros
#         self.on_guardar = on_guardar
#         self._build_ui()

#     def _build_ui(self):
#         # Campos de entrada
#         self.txt_nombre = ft.TextField(
#             label="Nombre de la búsqueda",
#             hint_text="Ej. Licitaciones de tecnología Madrid",
#             width=500,
#             autofocus=True
#         )

#         self.txt_descripcion = ft.TextField(
#             label="Descripción (opcional)",
#             multiline=True,
#             min_lines=2,
#             width=500
#         )

#         self.txt_categoria = ft.TextField(
#             label="Categoría (opcional)",
#             hint_text="Ej. Tecnología, Construcción, Servicios...",
#             width=500
#         )

#         # Crear resumen visual de filtros
#         resumen_filtros = self._crear_resumen_filtros()

#         self.title = ft.Text("💾 Guardar búsqueda actual", size=18, weight="bold")

#         self.content = ft.Container(
#             ft.Column(
#                 [
#                     ft.Text("📋 Resumen de filtros a guardar:", 
#                            size=14, weight="bold", 
#                            color=ft.Colors.BLUE_700),
#                     resumen_filtros,
#                     ft.Divider(),
#                     self.txt_nombre,
#                     self.txt_categoria,
#                     self.txt_descripcion,
#                 ],
#                 spacing=10,
#                 scroll=ft.ScrollMode.AUTO,
#             ),
#             width=550,
#             height=500,
#         )

#         self.actions = [
#             ft.TextButton("Cancelar", on_click=self._cancelar),
#             ft.ElevatedButton(
#                 "Guardar",
#                 icon=ft.Icons.SAVE,
#                 on_click=self._guardar,
#                 style=ft.ButtonStyle(
#                     bgcolor=ft.Colors.BLUE_500,
#                     color=ft.Colors.WHITE
#                 )
#             )
#         ]

#     def _crear_resumen_filtros(self):
#         """Crea un resumen visual de los filtros actuales"""
#         items = []

#         # CPVs
#         if self.filtros.get("cpv"):
#             cpv_text = f"📦 CPVs seleccionados: {len(self.filtros['cpv'])}"
#             items.append(ft.Text(cpv_text, size=13, weight="bold"))
#             for cpv in self.filtros["cpv"][:3]:  # Mostrar solo los primeros 3
#                 items.append(ft.Text(f"  • {cpv}", size=12, color=ft.Colors.GREY_700))
#             if len(self.filtros["cpv"]) > 3:
#                 items.append(ft.Text(
#                     f"  ... y {len(self.filtros['cpv']) - 3} más",
#                     size=12,
#                     color=ft.Colors.GREY_600,
#                     italic=True
#                 ))

#         # Lugar
#         if self.filtros.get("lugar"):
#             items.append(ft.Text(
#                 f"📍 Lugar: {self.filtros['lugar']}", 
#                 size=13, 
#                 weight="bold"
#             ))

#         # Entidades
#         if self.filtros.get("entidades"):
#             ent_text = f"🏢 Entidades: {', '.join(self.filtros['entidades'])}"
#             items.append(ft.Text(ent_text, size=13, weight="bold"))

#         # Importe
#         importe_min = self.filtros.get("importe_min", 0)
#         importe_max = self.filtros.get("importe_max", 1_000_000)
#         if importe_min > 0 or importe_max < 1_000_000:
#             items.append(ft.Text(
#                 f"💰 Importe: {importe_min:,.0f} € - {importe_max:,.0f} €",
#                 size=13,
#                 weight="bold"
#             ))

#         if not items:
#             items.append(ft.Text(
#                 "⚠️ No hay filtros aplicados",
#                 color=ft.Colors.ORANGE_600
#             ))

#         return ft.Container(
#             content=ft.Column(items, spacing=5),
#             bgcolor=ft.Colors.GREY_100,
#             padding=15,
#             border_radius=8,
#             border=ft.border.all(1, ft.Colors.GREY_300),
#         )

#     def _guardar(self, e):
#         nombre = self.txt_nombre.value.strip()
#         if not nombre:
#             self.txt_nombre.error_text = "El nombre es obligatorio"
#             self.txt_nombre.update()
#             return

#         busqueda = {
#             "nombre": nombre,
#             "descripcion": self.txt_descripcion.value.strip(),
#             "categoria": self.txt_categoria.value.strip(),
#             "filtros": self.filtros,
#             "fecha": datetime.now().strftime("%Y-%m-%d %H:%M")
#         }

#         self.on_guardar(busqueda)
#         self.open = False
#         self.update()

#     def _cancelar(self, e):
#         self.open = False
#         self.update()


# # ===============================================================
# # COMPONENTE: Gestor de búsquedas guardadas
# # ===============================================================
# class GestorBusquedas:
#     def __init__(self, archivo="busquedas_guardadas.json"):
#         self.archivo = archivo
#         self.busquedas = self._cargar()

#     def _cargar(self):
#         if os.path.exists(self.archivo):
#             try:
#                 with open(self.archivo, "r", encoding="utf-8") as f:
#                     return json.load(f)
#             except json.JSONDecodeError:
#                 return []
#         return []

#     def guardar_busqueda(self, busqueda):
#         # Evitar duplicados por nombre
#         for i, b in enumerate(self.busquedas):
#             if b["nombre"].lower() == busqueda["nombre"].lower():
#                 self.busquedas[i] = busqueda
#                 break
#         else:
#             self.busquedas.append(busqueda)
#         self._guardar_archivo()

#     def eliminar_busqueda(self, nombre):
#         self.busquedas = [b for b in self.busquedas if b["nombre"] != nombre]
#         self._guardar_archivo()

#     def _guardar_archivo(self):
#         with open(self.archivo, "w", encoding="utf-8") as f:
#             json.dump(self.busquedas, f, ensure_ascii=False, indent=2)

#     def obtener_busquedas(self):
#         return self.busquedas


# # ===============================================================
# # COMPONENTE: Panel de búsquedas guardadas
# # ===============================================================
# class PanelBusquedasGuardadas(ft.Container):
#     def __init__(self, gestor: GestorBusquedas, on_aplicar, on_eliminar):
#         super().__init__()
#         self.gestor = gestor
#         self.on_aplicar = on_aplicar
#         self.on_eliminar = on_eliminar
#         self._build_ui()

#     def _build_ui(self):
#         self.lista = ft.Column(spacing=8, scroll=ft.ScrollMode.AUTO)
#         self._cargar_lista_inicial()  # Cargar sin llamar a update()

#         self.content = ft.Column(
#             [
#                 ft.Text("🔖 Búsquedas guardadas", size=16, weight="bold"),
#                 ft.Divider(),
#                 self.lista
#             ],
#             spacing=10
#         )
    
#     def _cargar_lista_inicial(self):
#         """Carga la lista inicial sin llamar a update()"""
#         self.lista.controls.clear()
#         busquedas = self.gestor.obtener_busquedas()

#         if not busquedas:
#             self.lista.controls.append(
#                 ft.Container(
#                     content=ft.Text(
#                         "No hay búsquedas guardadas.\nGuarda tus filtros para acceder rápidamente.",
#                         color=ft.Colors.GREY_600,
#                         text_align=ft.TextAlign.CENTER,
#                         size=12,
#                     ),
#                     alignment=ft.alignment.center,
#                     padding=20,
#                 )
#             )
#         else:
#             for busq in busquedas:
#                 self.lista.controls.append(
#                     self._crear_tarjeta(busq)
#                 )

#     def actualizar_lista(self):
#         """Actualiza la lista después de que el componente esté en la página"""
#         self._cargar_lista_inicial()
#         # Solo llamar a update() si ya está en la página
#         if self.page:
#             self.update()

#     def _crear_tarjeta(self, busqueda):
#         # Crear resumen de filtros
#         filtros = busqueda.get("filtros", {})
#         detalles = []
        
#         if filtros.get("cpv"):
#             detalles.append(f"{len(filtros['cpv'])} CPVs")
#         if filtros.get("lugar"):
#             detalles.append(filtros["lugar"])
#         if filtros.get("entidades"):
#             detalles.append(f"{len(filtros['entidades'])} entidades")
        
#         detalle_text = " • ".join(detalles) if detalles else "Sin filtros específicos"

#         return ft.Container(
#             content=ft.Column(
#                 [
#                     ft.Row(
#                         [
#                             ft.Column(
#                                 [
#                                     ft.Text(
#                                         busqueda["nombre"], 
#                                         weight="bold",
#                                         size=14,
#                                     ),
#                                     ft.Text(
#                                         detalle_text,
#                                         size=11,
#                                         color=ft.Colors.GREY_600,
#                                     ),
#                                 ],
#                                 expand=True,
#                                 spacing=2,
#                             ),
#                             ft.Row(
#                                 [
#                                     ft.IconButton(
#                                         icon=ft.Icons.PLAY_ARROW,
#                                         tooltip="Aplicar búsqueda",
#                                         icon_size=20,
#                                         icon_color=ft.Colors.BLUE_600,
#                                         on_click=lambda e, b=busqueda: self.on_aplicar(b)
#                                     ),
#                                     ft.IconButton(
#                                         icon=ft.Icons.DELETE_OUTLINE,
#                                         tooltip="Eliminar",
#                                         icon_size=20,
#                                         icon_color=ft.Colors.RED_400,
#                                         on_click=lambda e, b=busqueda: self._confirmar_eliminar(b)
#                                     ),
#                                 ],
#                                 spacing=0,
#                             ),
#                         ],
#                         alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
#                     ),
#                     # Categoría y fecha
#                     ft.Row(
#                         [
#                             ft.Container(
#                                 content=ft.Text(
#                                     busqueda.get("categoria", "Sin categoría"),
#                                     size=10,
#                                     color=ft.Colors.BLUE_700,
#                                 ),
#                                 bgcolor=ft.Colors.BLUE_50,
#                                 padding=ft.padding.symmetric(horizontal=8, vertical=2),
#                                 border_radius=4,
#                             ) if busqueda.get("categoria") else ft.Container(),
#                             ft.Text(
#                                 busqueda.get("fecha", ""),
#                                 size=10,
#                                 color=ft.Colors.GREY_500,
#                             ),
#                         ],
#                         spacing=5,
#                     ),
#                 ],
#                 spacing=5,
#             ),
#             border=ft.border.all(1, ft.Colors.GREY_300),
#             border_radius=8,
#             padding=12,
#             bgcolor=ft.Colors.WHITE,
#             ink=True,
#         )

#     def _confirmar_eliminar(self, busqueda):
#         self.on_eliminar(busqueda)
#         self.actualizar_lista()

import flet as ft
import json
import os
from datetime import datetime

# ===============================================================
# COMPONENTE: Diálogo mejorado para guardar una búsqueda
# ===============================================================
class DialogoGuardarBusqueda(ft.AlertDialog):
    def __init__(self, filtros, on_guardar):
        super().__init__()
        self.filtros = filtros
        self.on_guardar = on_guardar
        self._build_ui()

    def _build_ui(self):
        # Campos de entrada
        self.txt_nombre = ft.TextField(
            label="Nombre de la búsqueda",
            hint_text="Ej. Licitaciones de tecnología Madrid",
            width=500,
            autofocus=True
        )

        self.txt_descripcion = ft.TextField(
            label="Descripción (opcional)",
            multiline=True,
            min_lines=2,
            width=500
        )

        self.txt_categoria = ft.TextField(
            label="Categoría (opcional)",
            hint_text="Ej. Tecnología, Construcción, Servicios...",
            width=500
        )

        # Crear resumen visual de filtros
        resumen_filtros = self._crear_resumen_filtros()

        self.title = ft.Text("💾 Guardar búsqueda actual", size=18, weight="bold")

        self.content = ft.Container(
            ft.Column(
                [
                    ft.Text("📋 Resumen de filtros a guardar:", 
                           size=14, weight="bold", 
                           color=ft.Colors.BLUE_700),
                    resumen_filtros,
                    ft.Divider(),
                    self.txt_nombre,
                    self.txt_categoria,
                    self.txt_descripcion,
                ],
                spacing=10,
                scroll=ft.ScrollMode.AUTO,
            ),
            width=550,
            height=500,
        )

        self.actions = [
            ft.TextButton("Cancelar", on_click=self._cancelar),
            ft.ElevatedButton(
                "Guardar",
                icon=ft.Icons.SAVE,
                on_click=self._guardar,
                style=ft.ButtonStyle(
                    bgcolor=ft.Colors.BLUE_500,
                    color=ft.Colors.WHITE
                )
            )
        ]

    def _crear_resumen_filtros(self):
        """Crea un resumen visual de los filtros actuales"""
        items = []

        # CPVs
        if self.filtros.get("cpv"):
            cpv_text = f"📦 CPVs seleccionados: {len(self.filtros['cpv'])}"
            items.append(ft.Text(cpv_text, size=13, weight="bold"))
            for cpv in self.filtros["cpv"][:3]:  # Mostrar solo los primeros 3
                items.append(ft.Text(f"  • {cpv}", size=12, color=ft.Colors.GREY_700))
            if len(self.filtros["cpv"]) > 3:
                items.append(ft.Text(
                    f"  ... y {len(self.filtros['cpv']) - 3} más",
                    size=12,
                    color=ft.Colors.GREY_600,
                    italic=True
                ))

        # Lugar
        if self.filtros.get("lugar"):
            items.append(ft.Text(
                f"📍 Lugar: {self.filtros['lugar']}", 
                size=13, 
                weight="bold"
            ))

        # Entidades
        if self.filtros.get("entidades"):
            ent_text = f"🏢 Entidades: {', '.join(self.filtros['entidades'])}"
            items.append(ft.Text(ent_text, size=13, weight="bold"))

        # Importe
        importe_min = self.filtros.get("importe_min", 0)
        importe_max = self.filtros.get("importe_max", 1_000_000)
        if importe_min > 0 or importe_max < 1_000_000:
            items.append(ft.Text(
                f"💰 Importe: {importe_min:,.0f} € - {importe_max:,.0f} €",
                size=13,
                weight="bold"
            ))

        if not items:
            items.append(ft.Text(
                "⚠️ No hay filtros aplicados",
                color=ft.Colors.ORANGE_600
            ))

        return ft.Container(
            content=ft.Column(items, spacing=5),
            bgcolor=ft.Colors.GREY_100,
            padding=15,
            border_radius=8,
            border=ft.border.all(1, ft.Colors.GREY_300),
        )

    def _guardar(self, e):
        nombre = self.txt_nombre.value.strip()
        if not nombre:
            self.txt_nombre.error_text = "El nombre es obligatorio"
            self.txt_nombre.update()
            return

        busqueda = {
            "nombre": nombre,
            "descripcion": self.txt_descripcion.value.strip(),
            "categoria": self.txt_categoria.value.strip(),
            "filtros": self.filtros,
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M")
        }

        self.on_guardar(busqueda)
        self.open = False
        self.update()

    def _cancelar(self, e):
        self.open = False
        self.update()


# ===============================================================
# COMPONENTE: Diálogo para EDITAR una búsqueda guardada
# ===============================================================
class DialogoEditarBusqueda(ft.AlertDialog):
    def __init__(self, busqueda, on_guardar, df_cpv, lugares, entidades):
        super().__init__()
        self.busqueda = busqueda
        self.on_guardar = on_guardar
        self.df_cpv = df_cpv
        self.lugares = lugares
        self.entidades = entidades
        self.filtros_editados = busqueda["filtros"].copy()
        self._build_ui()

    def _build_ui(self):
        # Campos de metadatos
        self.txt_nombre = ft.TextField(
            label="Nombre de la búsqueda",
            value=self.busqueda["nombre"],
            width=600,
        )

        self.txt_descripcion = ft.TextField(
            label="Descripción",
            value=self.busqueda.get("descripcion", ""),
            multiline=True,
            min_lines=2,
            width=600,
        )

        self.txt_categoria = ft.TextField(
            label="Categoría",
            value=self.busqueda.get("categoria", ""),
            width=600,
        )

        # Sección de edición de filtros
        self.cpv_seleccionados = self.filtros_editados.get("cpv", []).copy()
        self.chips_cpv = ft.Row(wrap=True, spacing=5, scroll="auto")
        self._actualizar_chips_cpv()

        # Buscador de CPV
        self.txt_buscar_cpv = ft.TextField(
            label="Buscar y añadir CPVs",
            hint_text="Mínimo 4 caracteres",
            width=600,
            on_change=self._buscar_cpv,
        )
        self.lista_cpv = ft.ListView(height=150, spacing=3)

        # Dropdown de lugar
        self.dd_lugar = ft.Dropdown(
            label="Lugar de ejecución",
            options=[ft.dropdown.Option(l) for l in self.lugares],
            value=self.filtros_editados.get("lugar"),
            width=600,
        )

        # Checkboxes de entidades
        self.checks_entidades = []
        entidades_seleccionadas = self.filtros_editados.get("entidades", [])
        for ent in self.entidades:
            check = ft.Checkbox(
                label=ent,
                value=ent in entidades_seleccionadas
            )
            self.checks_entidades.append(check)

        # Slider de importe
        self.slider_importe = ft.RangeSlider(
            min=0,
            max=1_000_000,
            divisions=100,
            start_value=self.filtros_editados.get("importe_min", 0),
            end_value=self.filtros_editados.get("importe_max", 1_000_000),
            label="{value} €",
            width=600,
        )

        self.title = ft.Text("✏️ Editar búsqueda guardada", size=18, weight="bold")

        self.content = ft.Container(
            ft.Column(
                [
                    ft.Text("📝 Información general", size=14, weight="bold"),
                    self.txt_nombre,
                    self.txt_categoria,
                    self.txt_descripcion,
                    
                    ft.Divider(height=20),
                    
                    ft.Text("🔧 Editar filtros", size=14, weight="bold"),
                    
                    # CPVs
                    ft.Text("📦 Códigos CPV", size=13, weight="bold"),
                    self.chips_cpv,
                    self.txt_buscar_cpv,
                    self.lista_cpv,
                    
                    ft.Divider(),
                    
                    # Lugar
                    ft.Text("📍 Lugar de ejecución", size=13, weight="bold"),
                    self.dd_lugar,
                    
                    ft.Divider(),
                    
                    # Entidades
                    ft.Text("🏢 Entidades", size=13, weight="bold"),
                    ft.Row(self.checks_entidades, wrap=True),
                    
                    ft.Divider(),
                    
                    # Importe
                    ft.Text("💰 Rango de importe", size=13, weight="bold"),
                    self.slider_importe,
                    ft.Row(
                        [
                            ft.Text("0 €"),
                            ft.Text("1.000.000 €"),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                ],
                spacing=10,
                scroll=ft.ScrollMode.AUTO,
            ),
            width=650,
            height=600,
        )

        self.actions = [
            ft.TextButton("Cancelar", on_click=self._cancelar),
            ft.ElevatedButton(
                "Guardar cambios",
                icon=ft.Icons.SAVE,
                on_click=self._guardar,
                style=ft.ButtonStyle(
                    bgcolor=ft.Colors.GREEN_500,
                    color=ft.Colors.WHITE
                )
            )
        ]

    def _actualizar_chips_cpv(self):
        self.chips_cpv.controls.clear()
        if not self.cpv_seleccionados:
            self.chips_cpv.controls.append(
                ft.Text("No hay CPVs seleccionados", color=ft.Colors.GREY_600, size=12)
            )
        else:
            for cpv in self.cpv_seleccionados:
                self.chips_cpv.controls.append(
                    ft.Chip(
                        label=ft.Text(cpv, size=11),
                        on_delete=lambda e, c=cpv: self._eliminar_cpv(c)
                    )
                )

    def _eliminar_cpv(self, cpv):
        if cpv in self.cpv_seleccionados:
            self.cpv_seleccionados.remove(cpv)
            self._actualizar_chips_cpv()
            self.chips_cpv.update()

    def _buscar_cpv(self, e):
        texto = e.control.value.lower().strip()
        self.lista_cpv.controls.clear()

        if len(texto) < 4:
            self.lista_cpv.controls.append(
                ft.Text("🔎 Escribe al menos 4 caracteres", size=12)
            )
        else:
            opciones = [f"{row.codigo} - {row.descripcion}" for _, row in self.df_cpv.iterrows()]
            coincidencias = [op for op in opciones if texto in op.lower()]
            
            if coincidencias:
                for op in coincidencias[:30]:
                    self.lista_cpv.controls.append(
                        ft.TextButton(
                            op,
                            on_click=lambda e, o=op: self._agregar_cpv(o)
                        )
                    )
            else:
                self.lista_cpv.controls.append(
                    ft.Text("⚠️ No hay coincidencias", color=ft.Colors.RED_400)
                )
        
        self.lista_cpv.update()

    def _agregar_cpv(self, cpv):
        if cpv not in self.cpv_seleccionados:
            self.cpv_seleccionados.append(cpv)
            self._actualizar_chips_cpv()
            self.chips_cpv.update()

    def _guardar(self, e):
        nombre = self.txt_nombre.value.strip()
        if not nombre:
            self.txt_nombre.error_text = "El nombre es obligatorio"
            self.txt_nombre.update()
            return

        # Actualizar filtros editados
        entidades_seleccionadas = [c.label for c in self.checks_entidades if c.value]
        
        busqueda_actualizada = {
            "nombre": nombre,
            "descripcion": self.txt_descripcion.value.strip(),
            "categoria": self.txt_categoria.value.strip(),
            "filtros": {
                "cpv": self.cpv_seleccionados,
                "lugar": self.dd_lugar.value,
                "importe_min": self.slider_importe.start_value,
                "importe_max": self.slider_importe.end_value,
                "entidades": entidades_seleccionadas,
            },
            "fecha": self.busqueda.get("fecha"),  # Mantener fecha original
            "fecha_modificacion": datetime.now().strftime("%Y-%m-%d %H:%M")
        }

        self.on_guardar(busqueda_actualizada)
        self.open = False
        self.update()

    def _cancelar(self, e):
        self.open = False
        self.update()


# ===============================================================
# COMPONENTE: Gestor de búsquedas guardadas
# ===============================================================
class GestorBusquedas:
    def __init__(self, archivo="busquedas_guardadas.json"):
        self.archivo = archivo
        self.busquedas = self._cargar()

    def _cargar(self):
        if os.path.exists(self.archivo):
            try:
                with open(self.archivo, "r", encoding="utf-8") as f:
                    return json.load(f)
            except json.JSONDecodeError:
                return []
        return []

    def guardar_busqueda(self, busqueda):
        # Evitar duplicados por nombre
        for i, b in enumerate(self.busquedas):
            if b["nombre"].lower() == busqueda["nombre"].lower():
                self.busquedas[i] = busqueda
                break
        else:
            self.busquedas.append(busqueda)
        self._guardar_archivo()

    def eliminar_busqueda(self, nombre):
        self.busquedas = [b for b in self.busquedas if b["nombre"] != nombre]
        self._guardar_archivo()

    def _guardar_archivo(self):
        with open(self.archivo, "w", encoding="utf-8") as f:
            json.dump(self.busquedas, f, ensure_ascii=False, indent=2)

    def obtener_busquedas(self):
        return self.busquedas


# ===============================================================
# COMPONENTE: Panel de búsquedas guardadas
# ===============================================================
class PanelBusquedasGuardadas(ft.Container):
    def __init__(self, gestor: GestorBusquedas, on_aplicar, on_eliminar, on_editar=None):
        super().__init__()
        self.gestor = gestor
        self.on_aplicar = on_aplicar
        self.on_eliminar = on_eliminar
        self.on_editar = on_editar
        self._build_ui()

    def _build_ui(self):
        self.lista = ft.Column(spacing=8, scroll=ft.ScrollMode.AUTO)
        self._cargar_lista_inicial()

        self.content = ft.Column(
            [
                ft.Text("🔖 Búsquedas guardadas", size=16, weight="bold"),
                ft.Divider(),
                self.lista
            ],
            spacing=10
        )
    
    def _cargar_lista_inicial(self):
        """Carga la lista inicial sin llamar a update()"""
        self.lista.controls.clear()
        busquedas = self.gestor.obtener_busquedas()

        if not busquedas:
            self.lista.controls.append(
                ft.Container(
                    content=ft.Text(
                        "No hay búsquedas guardadas.\nGuarda tus filtros para acceder rápidamente.",
                        color=ft.Colors.GREY_600,
                        text_align=ft.TextAlign.CENTER,
                        size=12,
                    ),
                    alignment=ft.alignment.center,
                    padding=20,
                )
            )
        else:
            for busq in busquedas:
                self.lista.controls.append(
                    self._crear_tarjeta(busq)
                )

    def actualizar_lista(self):
        """Actualiza la lista después de que el componente esté en la página"""
        self._cargar_lista_inicial()
        if self.page:
            self.update()

    def _crear_tarjeta(self, busqueda):
        # Crear resumen de filtros
        filtros = busqueda.get("filtros", {})
        detalles = []
        
        if filtros.get("cpv"):
            detalles.append(f"{len(filtros['cpv'])} CPVs")
        if filtros.get("lugar"):
            detalles.append(filtros["lugar"])
        if filtros.get("entidades"):
            detalles.append(f"{len(filtros['entidades'])} entidades")
        
        detalle_text = " • ".join(detalles) if detalles else "Sin filtros específicos"

        # Mostrar fecha de modificación si existe
        fecha_mostrar = busqueda.get("fecha_modificacion", busqueda.get("fecha", ""))
        fecha_texto = f"Editado: {fecha_mostrar}" if "fecha_modificacion" in busqueda else fecha_mostrar

        return ft.Container(
            content=ft.Column(
                [
                    ft.Row(
                        [
                            ft.Column(
                                [
                                    ft.Text(
                                        busqueda["nombre"], 
                                        weight="bold",
                                        size=14,
                                    ),
                                    ft.Text(
                                        detalle_text,
                                        size=11,
                                        color=ft.Colors.GREY_600,
                                    ),
                                ],
                                expand=True,
                                spacing=2,
                            ),
                            ft.Row(
                                [
                                    ft.IconButton(
                                        icon=ft.Icons.PLAY_ARROW,
                                        tooltip="Aplicar búsqueda",
                                        icon_size=20,
                                        icon_color=ft.Colors.BLUE_600,
                                        on_click=lambda e, b=busqueda: self.on_aplicar(b)
                                    ),
                                    ft.IconButton(
                                        icon=ft.Icons.EDIT_OUTLINED,
                                        tooltip="Editar búsqueda",
                                        icon_size=20,
                                        icon_color=ft.Colors.ORANGE_600,
                                        on_click=lambda e, b=busqueda: self._editar_busqueda(b)
                                    ) if self.on_editar else ft.Container(),
                                    ft.IconButton(
                                        icon=ft.Icons.DELETE_OUTLINE,
                                        tooltip="Eliminar",
                                        icon_size=20,
                                        icon_color=ft.Colors.RED_400,
                                        on_click=lambda e, b=busqueda: self._confirmar_eliminar(b)
                                    ),
                                ],
                                spacing=0,
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    # Categoría y fecha
                    ft.Row(
                        [
                            ft.Container(
                                content=ft.Text(
                                    busqueda.get("categoria", "Sin categoría"),
                                    size=10,
                                    color=ft.Colors.BLUE_700,
                                ),
                                bgcolor=ft.Colors.BLUE_50,
                                padding=ft.padding.symmetric(horizontal=8, vertical=2),
                                border_radius=4,
                            ) if busqueda.get("categoria") else ft.Container(),
                            ft.Text(
                                fecha_texto,
                                size=10,
                                color=ft.Colors.GREY_500,
                            ),
                        ],
                        spacing=5,
                    ),
                ],
                spacing=5,
            ),
            border=ft.border.all(1, ft.Colors.GREY_300),
            border_radius=8,
            padding=12,
            bgcolor=ft.Colors.WHITE,
            ink=True,
        )

    def _editar_busqueda(self, busqueda):
        if self.on_editar:
            self.on_editar(busqueda)

    def _confirmar_eliminar(self, busqueda):
        self.on_eliminar(busqueda)
        self.actualizar_lista()