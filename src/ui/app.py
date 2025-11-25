import flet as ft
import pandas as pd
try:
    # Cuando se ejecuta desde main.py
    from filtros import PanelFiltros
    from resultados import PaginaResultados
    from detalle import PaginaDetalle
    from busquedas_guardadas import DialogoGuardarBusqueda, GestorBusquedas, PanelBusquedasGuardadas
except ImportError:
    # Cuando se ejecuta desde src/ui/
    from .filtros import PanelFiltros
    from .resultados import PaginaResultados
    from .detalle import PaginaDetalle
    from .busquedas_guardadas import DialogoGuardarBusqueda, GestorBusquedas, PanelBusquedasGuardadas


import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.filtrador import filtrar_bd
# from utils.filtrador import filtrar_bd

class AppLicitaciones:
    def __init__(self, page: ft.Page, df_general, df_requisitos, df_criterios, df_docs, df_cpv):
        self.page = page
        self.page.title = "Explorador de Licitaciones"
        self.page.scroll = "adaptive"
        self.page.padding = 20
        self.page.theme_mode = ft.ThemeMode.LIGHT

        self.gestor_busquedas = GestorBusquedas()


        # Estado persistente
        self.estado = {
            "filtros": {},
            "df_filtrado": None,
        }

        # Asignar datasets
        self.df_general = df_general
        self.df_requisitos = df_requisitos
        self.df_criterios = df_criterios
        self.df_docs = df_docs
        self.df_cpv = df_cpv

        # # Datos simulados
        # self.df_general = pd.DataFrame({
        #     "ID": [1, 2, 3],
        #     "NOMBRE_PROYECTO": ["Manicura para la Yolanda Diaz","Servicio de Auditoría de Cuentas Anuales de Mataderos Insulares de Gran Canaria S.L.U.", "Establecimiento de Sistema dinámico de adquisición para el suministro en régimen de alquiler temporal de vehículos / maquinaria para SAG."],
        #     "ENTIDAD": ["Ministerio de Cultura", "Ayuntamiento de Madrid", "Junta de Andalucía"],
        #     "IMPORTE": ["100000 EUR", "250000 EUR", "85000 EUR"],
        #     "FECHA_LIMITE": ["2025-06-30", "2025-07-10", "2025-08-05"]
        # })
        # self.df_requisitos = pd.DataFrame({
        #     "pliego_id": [1, 2, 3],
        #     "TIPO": ["Ministerio de Cultura", "Ayuntamiento de Madrid", "Junta de Andalucía"],
        #     "DESCRIPCION": ["100000 EUR", "250000 EUR", "85000 EUR"],
        #     # "FECHA_LIMITE": ["2025-06-30", "2025-07-10", "2025-08-05"]
        # })
        # self.df_criterios = pd.DataFrame({
        #     "pliego_id": [1, 2, 3],
        #     "TIPO": ["Ministerio de Cultura", "Ayuntamiento de Madrid", "Junta de Andalucía"],
        #     "DESCRIPCION": ["100000 EUR", "250000 EUR", "85000 EUR"],
        #     "PESO": ["2025-06-30", "2025-07-10", "2025-08-05"]
        # })
        # self.df_docs = pd.DataFrame({
        #     "pliego_id": [1, 1],
        #     "tipo": ["Documento Legal", "Documento Tecnico"],
        #     "descripcion": ["D22_2025_18_Mediacion_de_seguros_PCAP", "Pliego_de_prescripciones_tecnicas__PPT__contrato_Mediacion_Seguros"],
        #     "ubicacion": [r"Pliegos\ENTIDADES LOCALES\Comunidad Valenciana\D22_2025_18\LegalDocumentReference\D22_2025_18_Mediacion_de_seguros_PCAP.pdf",r"Pliegos\ENTIDADES LOCALES\Comunidad Valenciana\D22_2025_18\TechnicalDocumentReference\Pliego_de_prescripciones_tecnicas__PPT__contrato_Mediacion_Seguros.pdf"],
        #     "URI": ["https://contrataciondelestado.es/FileSystem/servlet/GetDocumentByIdServlet?DocumentIdParam=m9t1F73gX22ok0N70SbGheMuwM01a5uDplNBXFufz5pfCS1JcaRLpdBSHsWih1HvKFUCRWakgo%2BndsMj4Sfwn1h2Kb/wnRzjqsmHbiIdSXh7QB3HKyQaFUExmUVQCerk&cifrado=QUC1GjXXSiLkydRHJBmbpw%3D%3D", "https://contrataciondelestado.es/FileSystem/servlet/GetDocumentByIdServlet?DocumentIdParam=8KmuU9zvc5%2BbYl1Byo4pmBqJmmwghseiHrtfJEcii3Ts4mACF7798Al6stxOJfJZU5HbVOJShnN8MXcFHL/JkBuo5NYCCy0/9vZZnuj4SUN45ClyWkoJ44mKM70IFcOu&cifrado=QUC1GjXXSiLkydRHJBmbpw%3D%3D"]
        # })
        # self.df_cpv = pd.DataFrame({
        #     "codigo": ["30200000-1", "30200000-2", "30210000-4", "48200000-6"],
        #     "descripcion": ["Equipos informáticos Y esto sera innecesariamente largo a proposito... BLALBLALBLALBLA", "Equipos 2 informáticos Y esto sera innecesariamente largo a proposito... BLALBLALBLALBLA", "Ordenadores personales", "Software de gestión"]
        # })

        self.mostrar_inicio()

    # -------------------------
    # PÁGINA DE INICIO (FILTROS)
    # -------------------------
    def mostrar_inicio(self):
        self.page.clean()
        self.panel_filtros = PanelFiltros(
            self.df_cpv,
            self.aplicar_filtros
            #valores_previos=self.estado.get("filtros", {})
        )

        bienvenida = ft.Column(
            [
                ft.Text("🧾 Bienvenido al Explorador de Licitaciones", size=24, weight="bold"),
                ft.Text(
                    "Filtre las licitaciones por código CPV, entidad, ubicación o importe.",
                    size=16,
                    color=ft.Colors.GREY_700,
                ),
            ],
            spacing=5,
        )

        layout = ft.ResponsiveRow(
            [
                ft.Container(bienvenida, col={"xs": 12}),
                ft.Container(self.panel_filtros, col={"xs": 20, "md": 10, "lg": 18}, expand=True),
            ]
        )

        self.page.add(layout)
        self.page.update()

    # -------------------------
    # FILTRADO Y RESULTADOS
    # -------------------------
    def aplicar_filtros(self, filtros):
        self.estado["filtros"] = filtros
        # print(self.estado)

        # Filtro simulado (puedes conectar tu lógica real)
        df_filtrado = self.df_general.copy()
        
        df_filtrado = filtrar_bd(self.df_general, self.df_criterios,self.df_requisitos,self.df_docs,self.estado["filtros"])

        # Ejemplo: filtrar por entidad
        # if filtros["entidades"]:
        #     df_filtrado = df_filtrado[df_filtrado["ENTIDAD"].isin(filtros["entidades"])]

        self.estado["df_filtrado"] = df_filtrado[0]
        self.df_filtrado = df_filtrado[0]
        self.df_requisito_fil = df_filtrado[2]
        self.df_criterios_fil = df_filtrado[1]
        self.mostrar_resultados()

    def mostrar_resultados(self):
        self.page.clean()
        df = self.estado["df_filtrado"]

        resumen = ft.Row(
            [
                ft.Text(
                    f"Resultados filtrados: {len(df)} / {len(self.df_general)} licitaciones",
                    size=18,
                    weight="bold",
                ),
                ft.IconButton(
                    icon=ft.Icons.ARROW_BACK,
                    tooltip="Volver a filtros",
                    on_click=lambda e: self.mostrar_inicio(),
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        )

        resultados = PaginaResultados(
            page=self.page,
            df_general=self.df_filtrado,
            df_requisitos= self.df_requisito_fil,
            df_criterios= self.df_criterios_fil,
            df_docs= self.df_docs, 
            on_detalles=self.mostrar_detalle,
            filtros_aplicados= self.estado["filtros"],
            on_aplicar_filtros= self.aplicar_filtros,
            df_completo= self.df_general)#, documentacion)
        # resultados.
        layout = ft.Column([resumen, resultados], spacing=20, expand=True)

        self.page.add(layout)
        self.page.update()

    # -------------------------
    # DETALLE DE LICITACIÓN
    # -------------------------
    def mostrar_detalle(self, row):
        self.page.clean()

        detalle_vista = PaginaDetalle(
            page=self.page,
            row=row,
            docs=self.df_docs[self.df_docs["pliego_id"] == row["ID"]],
        )

        detalle = ft.Column(
            [
                # ft.Text("📄 Detalle de Licitación", size=22, weight="bold"),
                # *[ft.Text(f"{col}: {val}") for col, val in row.items()],
                detalle_vista,
                ft.ElevatedButton(
                    "⬅️ Volver a resultados",
                    on_click=lambda e: self.mostrar_resultados(),
                ),
            ],
            spacing=10,
            scroll="auto",
        )

        self.page.add(detalle)
        self.page.update()
import sys
import os

# Agregar la carpeta padre de /src al PATH
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.load_data import load_datasets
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
