import pandas as pd
import ast  # para convertir texto en estructuras Python seguras
import re

def filtrando_df_general(df_general,filtros):
    df_filtrado = df_general.copy()

    # --- Filtro por CPV (lista de códigos dentro de cada celda) ---
    if filtros.get("cpv"):
        codigos_cpv = [c.split("-")[0] for c in filtros["cpv"]]
        # print("CODIGOS", codigos_cpv)

        # def tiene_cpv_en_filtros(cpv_list):
        #     # for c in codigos_cpv:
        #     #     print(c in cpv_list)
        #     print(df_filtrado["CPV"].iloc[0], type(df_filtrado["CPV"].iloc[0]))
        #     if not isinstance(cpv_list, (list, tuple)):
        #         return False
        #     return any(c in cpv_list for c in codigos_cpv)

        def tiene_cpv_en_filtros(cpv_list):
            if isinstance(cpv_list, str):
                try:
                    cpv_list = ast.literal_eval(cpv_list)  # convierte el texto en lista
                    # print(cpv_list)
                except Exception:
                    return False
            # if not isinstance(cpv_list, (list, tuple)):
            #     return False
            # for c in codigos_cpv:
            #     print(c in cpv_list)
            # print(c in cpv_list for c in codigos_cpv)
            return any(c in cpv_list for c in codigos_cpv)
        
        df_filtrado = df_filtrado[df_filtrado["CPV"].apply(tiene_cpv_en_filtros)]
        # print(df_filtrado["CPV"])

    # --- Filtro por lugar ---
    if filtros.get("lugar"):
        df_filtrado = df_filtrado[df_filtrado["Ubicacion"].str.contains(filtros["lugar"], case=False, na=False)]

    # --- Filtro por importe (limpia texto como "79.000 EUR" o "79 000 EUR") ---
    if "importe_min" in filtros and "importe_max" in filtros:
        def limpiar_importe(x):
            if isinstance(x, str):
                # Quita todo menos números y puntos
                limpio = re.sub(r"[^\d.,]", "", x)
                # Reemplaza coma por punto si aplica
                limpio = limpio.replace(",", ".")
                try:
                    return float(limpio)
                except ValueError:
                    return None
            return x

        df_filtrado["IMPORTE_NUM"] = df_filtrado["IMPORTE"].apply(limpiar_importe)

        df_filtrado = df_filtrado[
            (df_filtrado["IMPORTE_NUM"] >= filtros["importe_min"]) &
            (df_filtrado["IMPORTE_NUM"] <= filtros["importe_max"])
        ]


    # --- Filtro por entidad ---
    if filtros.get("entidades"):
        df_filtrado = df_filtrado[df_filtrado["ENTIDAD"].isin(filtros["entidades"])]

    return df_filtrado

def criterios_filtrado(criterios_general, df_filtrado):
    """
    Filtra la tabla de criterios en base a los pliegos del dataframe general filtrado.
    """
    if criterios_general is None or df_filtrado is None or df_filtrado.empty:
        return criterios_general.iloc[0:0]  # DataFrame vacío

    ids_validos = set(df_filtrado["ID"].unique())
    return criterios_general[criterios_general["pliego_id"].isin(ids_validos)]


def requisitos_filtrado(requisitos_general, df_filtrado):
    """
    Filtra la tabla de requisitos en base a los pliegos del dataframe general filtrado.
    """
    if requisitos_general is None or df_filtrado is None or df_filtrado.empty:
        return requisitos_general.iloc[0:0]

    ids_validos = set(df_filtrado["ID"].unique())
    return requisitos_general[requisitos_general["pliego_id"].isin(ids_validos)]


def documentos_filtrado(documentos_general, df_filtrado):
    """
    Filtra la tabla de documentos en base a los pliegos del dataframe general filtrado.
    """
    if documentos_general is None or df_filtrado is None or df_filtrado.empty:
        return documentos_general.iloc[0:0]

    ids_validos = set(df_filtrado["ID"].unique())
    return documentos_general[documentos_general["pliego_id"].isin(ids_validos)]


def filtrar_bd(df_general, df_criterios, df_requisitos, df_documentos, filtros):
    """
    Aplica todos los filtros sobre la base de datos principal y sus tablas relacionadas.
    """
    # Filtrado principal
    general_filtrado = filtrando_df_general(df_general, filtros)

    # Tablas relacionadas (solo las filas correspondientes a los IDs filtrados)
    criterios_filtrados = criterios_filtrado(df_criterios, general_filtrado)
    requisitos_filtrados = requisitos_filtrado(df_requisitos, general_filtrado)
    documentos_filtrados = documentos_filtrado(df_documentos, general_filtrado)

    return general_filtrado, criterios_filtrados, requisitos_filtrados, documentos_filtrados
# import os
# base_path = r"src\data"
# df_general = pd.read_parquet(os.path.join(base_path, "Pliegos_general.parquet"), engine="pyarrow")
# # print(df_general["CPV"], df_general["IMPORTE"])
# df_requisitos = pd.read_parquet(os.path.join(base_path, "Requisitos_general.parquet"), engine="pyarrow")
# df_criterios = pd.read_parquet(os.path.join(base_path, "Criterios_general.parquet"), engine="pyarrow")
# df_docs = pd.read_parquet(os.path.join(base_path, "Documentacion_general.parquet"), engine="pyarrow")

# # Supongamos:
# filtros = {
#     "cpv": ["34955100-7 - Redes"],
#     "lugar": [],
#     "importe_min": 0,
#     "importe_max": 500000,
#     "entidades": []
# }

# general_f, criterios_f, requisitos_f, docs_f = filtrar_bd(
#     df_general, df_criterios, df_requisitos, df_docs, filtros
# )

# print("General filtrado:", len(general_f))
# print("Criterios filtrados:", len(criterios_f))
# print("Requisitos filtrados:", len(requisitos_f))
# print("Docs filtrados:", len(docs_f))