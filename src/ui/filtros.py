import flet as ft 
import pandas as pd
import datetime
from grupos_cpv import DialogoGrupoCPV, GestorGruposCPV, PanelGruposGuardados
from busquedas_guardadas import DialogoGuardarBusqueda, GestorBusquedas, PanelBusquedasGuardadas


class FiltroCPV(ft.Container):
    def __init__(self, df_cpv: pd.DataFrame, gestor_grupos: GestorGruposCPV):
        super().__init__()
        self.df_cpv = df_cpv
        self.gestor_grupos = gestor_grupos
        self.seleccionados = []
        self.opciones = [f"{row.codigo} - {row.descripcion}" for _, row in df_cpv.iterrows()]
        self.page = None

    def build(self):
        self.txt_busqueda = ft.TextField(
            label="Buscar CPV (mínimo 4 caracteres)",
            width=500,
            on_change=self.actualizar_lista,
        )
        self.lista_resultados = ft.ListView(height=200, spacing=3)
        self.chips_container = ft.Row(wrap=True, spacing=5, scroll="auto")
        
        btn_crear_grupo = ft.ElevatedButton(
            "Crear grupo de CPVs",
            icon=ft.Icons.CREATE_NEW_FOLDER,
            on_click=self._abrir_dialogo_grupo,
            style=ft.ButtonStyle(
                bgcolor=ft.Colors.BLUE_500,
                color=ft.Colors.WHITE,
            ),
        )
        
        self.panel_grupos = PanelGruposGuardados(
            gestor=self.gestor_grupos,
            on_aplicar_grupo=self._aplicar_grupo,
            on_editar_grupo=self._editar_grupo,
        )

        self.boton_borrar = ft.ElevatedButton(
            "Eliminar todos los CPVs",
            icon = ft.Icons.PHONELINK_ERASE,
            on_click = self.eliminar_todos_los_cpvs,
            )

        self.content = ft.Column(
            [
                ft.Text("Códigos CPV", size=16, weight="bold"),
                btn_crear_grupo,
                ft.Divider(),
                self.panel_grupos,
                ft.Divider(),
                self.txt_busqueda,
                self.lista_resultados,
                ft.Divider(),
                ft.Text("Seleccionados:", size=14),
                self.chips_container,
                self.boton_borrar,
            ],
            spacing=10,
            scroll="auto",
        )
        
    def eliminar_todos_los_cpvs(self,e):
        self.seleccionados.clear()
        self.chips_container.controls.clear()
        self.update()

    def actualizar_lista(self, e):
        texto = e.control.value.lower().strip()
        self.lista_resultados.controls.clear()

        if len(texto) < 4:
            self.lista_resultados.controls.append(
                ft.Text("🔎 Escribe al menos 4 caracteres para buscar.")
            )
        else:
            coincidencias = [op for op in self.opciones if texto in op.lower()]
            if coincidencias:
                for op in coincidencias[:50]:
                    self.lista_resultados.controls.append(
                        ft.TextButton(op, on_click=lambda e, op=op: self.agregar_chip(op))
                    )
            else:
                self.lista_resultados.controls.append(
                    ft.Text("⚠️ No se encontraron coincidencias.", color=ft.Colors.RED_400)
                )
        self.update()

    def agregar_chip(self, op):
        if op not in self.seleccionados:
            self.seleccionados.append(op)
            self.chips_container.controls.append(
                ft.Chip(label=ft.Text(op), on_delete=lambda e, op=op: self.eliminar_chip(op))
            )
        self.update()

    def eliminar_chip(self, op):
        self.seleccionados.remove(op)
        self.chips_container.controls[:] = [c for c in self.chips_container.controls if c.label.value != op]
        self.update()

    
    def _abrir_dialogo_grupo(self, e):
        if not self.page:
            return
        
        def guardar_grupo(grupo):
            self.gestor_grupos.guardar_grupo(grupo)
            self.panel_grupos.actualizar_lista()
            self.panel_grupos.update()
            
            self.page.snack_bar = ft.SnackBar(
                content=ft.Text(f"✅ Grupo '{grupo['nombre']}' guardado correctamente"),
                bgcolor=ft.Colors.GREEN_400,
            )
            self.page.snack_bar.open = True
            self.page.update()
        
        dialogo = DialogoGrupoCPV(
            df_cpv=self.df_cpv,
            on_guardar=guardar_grupo,
        )
        
        self.page.overlay.append(dialogo)
        dialogo.open = True
        self.page.update()
    
    def _editar_grupo(self, grupo):
        if not self.page:
            return
        
        def guardar_grupo_editado(grupo_actualizado):
            self.gestor_grupos.guardar_grupo(grupo_actualizado)
            self.panel_grupos.actualizar_lista()
            self.panel_grupos.update()
            
            self.page.snack_bar = ft.SnackBar(
                content=ft.Text(f"✅ Grupo '{grupo_actualizado['nombre']}' actualizado"),
                bgcolor=ft.Colors.GREEN_400,
            )
            self.page.snack_bar.open = True
            self.page.update()
        
        dialogo = DialogoGrupoCPV(
            df_cpv=self.df_cpv,
            on_guardar=guardar_grupo_editado,
            grupo_existente=grupo,
        )
        
        self.page.overlay.append(dialogo)
        dialogo.open = True
        self.page.update()
    
    def _aplicar_grupo(self, grupo):
        self.seleccionados.clear()
        self.chips_container.controls.clear()
        
        for cpv in grupo["cpvs"]:
            self.agregar_chip(cpv)
        
        if self.page:
            self.page.snack_bar = ft.SnackBar(
                content=ft.Text(f"✅ Grupo '{grupo['nombre']}' aplicado ({len(grupo['cpvs'])} CPVs)"),
                bgcolor=ft.Colors.BLUE_400,
            )
            self.page.snack_bar.open = True
            self.page.update()


class PanelFiltros(ft.Container):
    def __init__(self, df_cpv: pd.DataFrame, on_filtrar):
        super().__init__()
        self.df_cpv = df_cpv
        self.on_filtrar = on_filtrar

        # Inicializar gestores
        self.gestor_grupos = GestorGruposCPV()
        self.gestor_busquedas = GestorBusquedas()

        # Subcomponentes
        self.filtro_cpv = FiltroCPV(self.df_cpv, self.gestor_grupos)

        self.lugares = [
            "Andalucía", "Aragón", "Asturias", "Baleares", "Canarias", "Cantabria",
            "Castilla y León", "Castilla - La Mancha", "Cataluña", "Ceuta", "Extremadura",
            "Galicia", "La Rioja", "Comunidad de Madrid", "Melilla", "Región de Murcia", "Navarra",
            "País Vasco", "Comunidad Valenciana"
        ]
        self.lugar_dropdown = ft.Dropdown(
            label="Lugar de ejecución",
            options=[ft.dropdown.Option(l) for l in self.lugares],
            width=400,
            autofocus=False,
        )

        self.entidades = [
            "AGE", "CCAA", "Entidades locales", "Otras entidades", "Universidades"
        ]
        self.checkboxes_entidades = [ft.Checkbox(label=e) for e in self.entidades]

        # Estados de licitación
        self.estados = {
            "PUB": "Publicado",
            "EV": "Evaluado", 
            "ADJ": "Adjudicado",
            "RES": "Resuelto",
            "PRE": "Anuncio Previo"
        }
        self.checkboxes_estados = [
            ft.Checkbox(label=f"{nombre}", value=False) 
            for codigo, nombre in self.estados.items()
        ]

        self.slider_importe = ft.RangeSlider(
            min=0,
            max=1_000_000,
            divisions=100,
            start_value=0,
            end_value=500_000,
            expand=True,
            label="{value} €",
        )

        self.slider_valores = ft.Row(
            [
                ft.Text("0 €"),
                ft.Text("1.000.000 €"),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        )

        # DatePickers
        self.fecha_desde_picker = ft.DatePicker(
            first_date=datetime.date(2000, 1, 1),
            last_date=datetime.date(2100, 12, 31),
            on_change=self._on_fecha_desde,
        )

        self.fecha_hasta_picker = ft.DatePicker(
            first_date=datetime.date(2000, 1, 1),
            last_date=datetime.date(2100, 12, 31),
            on_change=self._on_fecha_hasta,
        )

        self.fecha_desde = ft.TextField(
            label="Fecha límite desde",
            read_only=True,
            width=180,
            on_click=lambda e: self.page.open(self.fecha_desde_picker),
        )

        self.fecha_hasta = ft.TextField(
            label="Fecha límite hasta",
            read_only=True,
            width=180,
            on_click=lambda e: self.page.open(self.fecha_hasta_picker),
        )

        # Panel de búsquedas guardadas
        self.panel_busquedas = PanelBusquedasGuardadas(
            gestor=self.gestor_busquedas,
            on_aplicar=self._aplicar_busqueda_guardada,
            on_eliminar=self._eliminar_busqueda,
            on_editar=self._editar_busqueda_guardada,
        )

        # BUSCADOR RÁPIDO - Movido arriba
        self.txt_palabras_clave = ft.TextField(
            label="🔍 Búsqueda rápida por palabras clave",
            hint_text="Ej: mantenimiento, software, energía",
            expand=True,
        )

        self.chk_incluir_pdf = ft.Checkbox(
            label="Buscar también en los documentos asociados (PDFs)",
            value=False,
        )

        self.boton_guardar_busqueda = ft.ElevatedButton(
            "Guardar búsqueda",
            icon=ft.Icons.SAVE_AS_OUTLINED,
            on_click=self._abrir_dialogo_guardar_busqueda,
            style=ft.ButtonStyle(
                padding=20,
                bgcolor=ft.Colors.GREEN_500,
                color=ft.Colors.WHITE,
            ),
        )

        self.boton_filtrar = ft.ElevatedButton(
            "Ver licitaciones",
            icon=ft.Icons.SEARCH,
            on_click=lambda e: self.on_filtrar(self.get_filtros()),
            style=ft.ButtonStyle(padding=20),
        )

        # BARRA DE BÚSQUEDA RÁPIDA EN LA PARTE SUPERIOR
        barra_busqueda_rapida = ft.Container(
            content=ft.Row(
                [
                    self.txt_palabras_clave,
                    self.chk_incluir_pdf,
                    self.boton_filtrar,
                ],
                spacing=10,
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            padding=15,
            border=ft.border.all(2, ft.Colors.BLUE_400),
            border_radius=10,
            bgcolor=ft.Colors.BLUE_50,
        )

        # Estructura visual principal
        self.content = ft.Column(
            [
                # BUSCADOR RÁPIDO SUPERIOR
                barra_busqueda_rapida,
                
                ft.Divider(height=20, thickness=2),
                
                # FILA DE FILTROS DETALLADOS
                ft.Row(
                    [
                        # Columna izquierda — CPV
                        ft.Container(
                            content=ft.Column(
                                [
                                    ft.Text("🧾 Códigos CPV", size=18, weight="bold"),
                                    self.filtro_cpv,
                                ],
                                spacing=10,
                                scroll="auto"
                            ),
                            expand=2,
                            padding=10,
                            border=ft.border.all(1, ft.Colors.GREY_400),
                            border_radius=10,
                        ),

                        # Columna central — Otros filtros
                        ft.Container(
                            content=ft.Column(
                                [
                                    ft.Text("🎯 Otros filtros", size=18, weight="bold"),
                                    self.lugar_dropdown,
                                    
                                    # Sección de fechas
                                    ft.Text("📅 Fecha límite de presentación", size=16, weight="bold"),
                                    ft.Row([self.fecha_desde, self.fecha_hasta], spacing=10),
                                    
                                    # Sección de estados
                                    ft.Text("📊 Estado de la licitación", size=16, weight="bold"),
                                    ft.Row(self.checkboxes_estados, wrap=True, spacing=5),
                                    
                                    ft.Divider(),
                                    self.slider_importe,
                                    self.slider_valores,
                                    
                                    ft.Text("🏢 Tipo de entidad", size=16, weight="bold"),
                                    ft.Row(self.checkboxes_entidades, wrap=True),
                                    
                                    ft.Divider(),
                                    ft.Row(
                                        [self.boton_guardar_busqueda],
                                        alignment=ft.MainAxisAlignment.END,
                                    ),
                                ],
                                spacing=15,
                                scroll="auto"
                            ),
                            expand=1,
                            padding=10,
                            border=ft.border.all(1, ft.Colors.GREY_400),
                            border_radius=10,
                        ),

                        # Columna derecha — Búsquedas guardadas
                        ft.Container(
                            content=ft.Column(
                                [
                                    self.panel_busquedas,
                                ],
                                scroll="auto"
                            ),
                            expand=1,
                            padding=10,
                            border=ft.border.all(1, ft.Colors.GREY_400),
                            border_radius=10,
                        ),
                    ],
                    spacing=20,
                    alignment=ft.MainAxisAlignment.START,
                    expand=True,
                ),
            ],
            spacing=10,
            expand=True,
        )

        # Estilo del contenedor principal
        self.padding = 20
        self.border_radius = 15
        self.border = ft.border.all(1, ft.Colors.GREY_400)
        self.bgcolor = ft.Colors.WHITE
        self.expand = True
    
    def did_mount(self):
        # Asignar la página al filtro CPV cuando se monte el componente
        self.filtro_cpv.page = self.page

    def get_filtros(self):
        entidades = [c.label for c in self.checkboxes_entidades if c.value]
        
        # Extraer estados seleccionados
        estados_aux = [c.label.split(" - ")[0] for c in self.checkboxes_estados if c.value]
        invertido = {v: k for k, v in self.estados.items()}
        estados = [invertido[es] for es in estados_aux]
        
        palabras_clave = []
        if self.txt_palabras_clave.value:
            palabras_clave = [p.strip().lower() for p in self.txt_palabras_clave.value.split(",") if p.strip()]
        
        # Parsear fechas
        fecha_desde_dt = None
        fecha_hasta_dt = None
        
        if self.fecha_desde.value:
            try:
                fecha_desde_dt = datetime.datetime.strptime(self.fecha_desde.value, "%d/%m/%Y")
            except ValueError:
                pass
        
        if self.fecha_hasta.value:
            try:
                fecha_hasta_dt = datetime.datetime.strptime(self.fecha_hasta.value, "%d/%m/%Y")
            except ValueError:
                pass
        
        return {
            "cpv": self.filtro_cpv.seleccionados,
            "lugar": self.lugar_dropdown.value,
            "importe_min": self.slider_importe.start_value,
            "importe_max": self.slider_importe.end_value,
            "entidades": entidades,
            "estados": estados,
            "fecha_desde": fecha_desde_dt,
            "fecha_hasta": fecha_hasta_dt,
            "palabras_clave": palabras_clave,
            "incluir_pdf": self.chk_incluir_pdf.value,
        }
        
    def _abrir_dialogo_guardar_busqueda(self, e):
        """Abre el diálogo para guardar la búsqueda actual"""
        if not self.page:
            return
        
        # Obtener los filtros actuales
        filtros_actuales = self.get_filtros()
        
        # Verificar si hay filtros aplicados
        if not any([
            filtros_actuales["cpv"],
            filtros_actuales["lugar"],
            filtros_actuales["entidades"],
            filtros_actuales["estados"],
            filtros_actuales["fecha_desde"],
            filtros_actuales["fecha_hasta"],
            filtros_actuales["importe_min"] > 0 or filtros_actuales["importe_max"] < 1_000_000
        ]):
            self.page.snack_bar = ft.SnackBar(
                content=ft.Text("⚠️ No hay filtros aplicados para guardar"),
                bgcolor=ft.Colors.ORANGE_400,
            )
            self.page.snack_bar.open = True
            self.page.update()
            return
        
        def guardar_busqueda(busqueda):
            self.gestor_busquedas.guardar_busqueda(busqueda)
            self.panel_busquedas.actualizar_lista()
            self.panel_busquedas.update()
            
            # Mostrar notificación
            self.page.snack_bar = ft.SnackBar(
                content=ft.Text(f"✅ Búsqueda '{busqueda['nombre']}' guardada correctamente"),
                bgcolor=ft.Colors.GREEN_400,
            )
            self.page.snack_bar.open = True
            self.page.update()
        
        dialogo = DialogoGuardarBusqueda(
            filtros=filtros_actuales,
            on_guardar=guardar_busqueda,
        )
        
        self.page.overlay.append(dialogo)
        dialogo.open = True
        self.page.update()

    def _on_fecha_desde(self, e):
        self.fecha_desde.value = e.control.value.strftime("%d/%m/%Y")
        self.page.update()

    def _on_fecha_hasta(self, e):
        self.fecha_hasta.value = e.control.value.strftime("%d/%m/%Y")
        self.page.update()
    
    def _aplicar_busqueda_guardada(self, busqueda):
        """Aplica los filtros de una búsqueda guardada"""
        filtros = busqueda["filtros"]
        
        # Aplicar CPVs
        self.filtro_cpv.seleccionados.clear()
        self.filtro_cpv.chips_container.controls.clear()
        for cpv in filtros.get("cpv", []):
            self.filtro_cpv.agregar_chip(cpv)
        
        # Aplicar lugar
        if filtros.get("lugar"):
            self.lugar_dropdown.value = filtros["lugar"]
        
        # Aplicar entidades
        for checkbox in self.checkboxes_entidades:
            checkbox.value = checkbox.label in filtros.get("entidades", [])
        
        # Aplicar estados
        for checkbox in self.checkboxes_estados:
            estado_codigo = checkbox.label.split(" - ")[0]
            checkbox.value = estado_codigo in filtros.get("estados", [])
        
        # Aplicar rangos de importe
        self.slider_importe.start_value = filtros.get("importe_min", 0)
        self.slider_importe.end_value = filtros.get("importe_max", 1_000_000)
        
        # Aplicar fechas
        fecha_desde = filtros.get("fecha_desde")
        fecha_hasta = filtros.get("fecha_hasta")
        
        if fecha_desde:
            if isinstance(fecha_desde, str):
                self.fecha_desde.value = fecha_desde
            else:
                self.fecha_desde.value = fecha_desde.strftime("%d/%m/%Y")
        else:
            self.fecha_desde.value = ""
            
        if fecha_hasta:
            if isinstance(fecha_hasta, str):
                self.fecha_hasta.value = fecha_hasta
            else:
                self.fecha_hasta.value = fecha_hasta.strftime("%d/%m/%Y")
        else:
            self.fecha_hasta.value = ""
        
        # Actualizar la interfaz
        self.update()
        
        # Mostrar notificación
        if self.page:
            self.page.snack_bar = ft.SnackBar(
                content=ft.Text(f"✅ Búsqueda '{busqueda['nombre']}' aplicada"),
                bgcolor=ft.Colors.BLUE_400,
            )
            self.page.snack_bar.open = True
            self.page.update()
    
    def _eliminar_busqueda(self, busqueda):
        """Elimina una búsqueda guardada"""
        self.gestor_busquedas.eliminar_busqueda(busqueda["nombre"])
        self.panel_busquedas.actualizar_lista()
        
        if self.page:
            self.page.snack_bar = ft.SnackBar(
                content=ft.Text(f"🗑️ Búsqueda '{busqueda['nombre']}' eliminada"),
                bgcolor=ft.Colors.RED_400,
            )
            self.page.snack_bar.open = True
            self.page.update()

    def _editar_busqueda_guardada(self, busqueda):
        """Abre el diálogo para editar una búsqueda guardada"""
        if not self.page:
            return
        
        from busquedas_guardadas import DialogoEditarBusqueda
        
        def guardar_busqueda_editada(busqueda_actualizada):
            # Eliminar la búsqueda antigua si cambió el nombre
            if busqueda["nombre"] != busqueda_actualizada["nombre"]:
                self.gestor_busquedas.eliminar_busqueda(busqueda["nombre"])
            
            self.gestor_busquedas.guardar_busqueda(busqueda_actualizada)
            self.panel_busquedas.actualizar_lista()
            
            # Mostrar notificación
            self.page.snack_bar = ft.SnackBar(
                content=ft.Text(f"✅ Búsqueda '{busqueda_actualizada['nombre']}' actualizada"),
                bgcolor=ft.Colors.GREEN_400,
            )
            self.page.snack_bar.open = True
            self.page.update()
        
        dialogo = DialogoEditarBusqueda(
            busqueda=busqueda,
            on_guardar=guardar_busqueda_editada,
            df_cpv=self.df_cpv,
            lugares=self.lugares,
            entidades=self.entidades,
        )
        
        self.page.overlay.append(dialogo)
        dialogo.open = True
        self.page.update()