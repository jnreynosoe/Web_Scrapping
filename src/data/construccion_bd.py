# import pandas as pd
# import json
# import os

# from jsonpath_ng.ext import parse
# from jsonpath_ng import parse

# import traceback
# import re

# from datetime import datetime, date

# def unificar_pliegos_en_df(ruta_base="Pliegos"):
#     df_general = pd.DataFrame()
#     df_tendering_general= pd.DataFrame()
#     df_awarding_general= pd.DataFrame()
#     df_docs_general = pd.DataFrame()

#     ##Se aplica el filtro de geografia, por la facilidad de busqueda en carpetas.
#     for carpeta, subcarpetas, archivos in os.walk(ruta_base):
#         # print(f"carpeta {carpeta}, subcarpetas {subcarpetas}")
#         # if len(filtro_ENETIC['geografia'])>0 :
#         #     # print("ENTRO",filtro_ENETIC['geografia'],subcarpetas)
#         #     if not any(filtro in carpeta for filtro in filtro_ENETIC['geografia']):
#         #     # if not list(set(subcarpetas) & set(filtro_ENETIC["geografia"])):
#         #         continue

#         if "info.json" in archivos:
#             ruta_json = os.path.join(carpeta, "info.json")

#             try:
#                 with open(ruta_json, "r", encoding="utf-8") as f:
#                     data_json = json.load(f)

#                 # Procesar con tu función actual
#                 df_temp, df_tendering, df_awarding, df_docs = extraccion_data_relevante(data_json)
#                 # if df_temp["FECHA_LIMITE"]:
#                     # fecha_str = df_temp["FECHA_LIMITE"]

#                     # # Convertir el string a un objeto date
#                     # fecha = datetime.strptime(fecha_str, "%Y-%m-%d").date()

#                     # # Obtener la fecha actual
#                     # hoy = date.today()

#                     # # Comparar
#                     # if fecha < hoy:
#                     #     print("📅 La fecha ya pasó.")
#                     # else:

#                 # Añadir info contextual (nombre carpeta o ruta)
#                 df_temp["carpeta_origen"] = os.path.basename(carpeta)
#                 df_temp['Ubicacion'] = ruta_json.split(os.sep)[-3]
#                 df_temp["ruta_json"] = ruta_json

#                 # Concatenar al dataframe general
#                 df_general = pd.concat([df_general, df_temp], ignore_index=True)
#                 # Concatenar al dataframe tendering general
#                 df_tendering_general = pd.concat([df_tendering_general, df_tendering], ignore_index=True)
#                 # Concatenar al dataframe awarding general
#                 df_awarding_general = pd.concat([df_awarding_general, df_awarding], ignore_index=True)
#                 # Concatenar al dataframe de docs general
#                 df_docs_general = pd.concat([df_docs_general, df_docs], ignore_index= True)

#                 print(f"✅ Procesado: {ruta_json}")

#             except Exception as e:
#                 print(f"⚠️ Error en {ruta_json}: {e}")
#                 tb = traceback.extract_tb(e.__traceback__)
#                 for archivo, linea, funcion, texto in tb:
#                     print(f"📌 Archivo: {archivo}, Línea: {linea}, Función: {funcion}")
#                     print(f"👉 Código: {texto}")
#                 tb = traceback.extract_tb(e.__traceback__)
#                 for archivo, linea, funcion, texto in tb:
#                     print(f"📌 Archivo: {archivo}, Línea: {linea}, Función: {funcion}")
#                     print(f"👉 Código: {texto}")

#     print(f"\n📊 Total de registros combinados: {len(df_general)}")
#     return df_general, df_tendering_general, df_awarding_general, df_docs_general


# def extraccion_data_relevante(json):
#     registros=[]
#     fecha_limite = None
#     ## Summary
#     datos = json['summary'][0].split(";")

#     ##Updated
#     updated = json["updated"][0]

#     for i in range(len(datos)):
#         datos[i]= datos[i].split(":")[1]

#     id_, entidad, importe, estado = datos

#     ## TenderSubmissionDeadlinePeriod
#     # fecha_limite = json["TenderSubmissionDeadlinePeriod"][0][0]["EndDate"]
#     jsonpath_expr_data = parse('$..TenderSubmissionDeadlinePeriod[*].EndDate')
#     fecha_res = [match.value for match in jsonpath_expr_data.find(json)]#[0]
#     if len(fecha_res)>0:
#         fecha_limite = fecha_res[0]
#     # print(codes)
#     # data=json["TenderSubmissionDeadlinePeriod"][0]    
#     # fecha_limite= next((d["EndDate"] for d in data if "EndDate" in d), None)

#     ## ProcurementProject
#     data = json["ProcurementProject"][0]  # accede a la lista interna
#     name = next((d["Name"] for d in data if "Name" in d), None)

#     jsonpath_expr = parse('$.ProcurementProject[*]')

#     procurement = [match.value for match in jsonpath_expr.find(data)]
#     jsonpath_expr = parse('$..RequiredCommodityClassification[*].ItemClassificationCode')
#     codes = [match.value for match in jsonpath_expr.find(data)]
#     # print("CODIGOS PARA FILTRADO",list(set(codes)))
#     contador=0
#     # if ((set(codes) & set(filtro_ENETIC["CPV"])) and float(re.findall(r'\d+\.?\d*', importe)[0])>filtro_ENETIC["import_maximo"]) or True:
#         # print("APTO ENETIC", list(set(codes) & set(filtro_ENETIC)))
#     # print("APTOS ENETIC", contador)


#     ## Guardar en lista de registros
#     registros.append({  
#         "ID": id_,
#         "ENTIDAD": entidad,
#         "CPV": codes,
#         "IMPORTE": importe,
#         "ESTADO": estado,
#         # "Ubicacion":
#         "NOMBRE_PROYECTO": name,
#         "FECHA_ACTUALIZACION": updated,
#         "FECHA_LIMITE": fecha_limite
#     })

#     ## Crear DataFrame
#     df = pd.DataFrame(registros)

#     # ## Mostrar en forma de tabla
#     # print("\n=== Datos del Pliego ===")
#     # print(df.to_string(index=False))
    
#     ##TendererQualificationRequest
#     if len(json["TendererQualificationRequest"])>0:
#         tenderer = extraccion_tenderer(json['TendererQualificationRequest'][0], id_)
#     else:
#         tenderer=pd.DataFrame([])
#     if len(json["AwardingTerms"])>0:
#         awarding = extraccion_awarding(json["AwardingTerms"][0],id_)
#     else:
#         awarding=pd.DataFrame([])
#     docs = extraccion_docs(json, id_)
#     return df, tenderer, awarding, docs
#     print(f'ID: {id}, Entidad: {entidad}, Importe: {importe}. Estado: {estado}, Nombre: {name}, Fecha Actualizacion: {updated}, Fecha Limite: {fecha_limite}')

# ## Método de construcción tabla TendererQualificationRequest
# def extraccion_tenderer(info_tenderer, id):
#     registros = []
#     tipo=None
#     descripcion=None
#     code_type = None

#     jsonpath_expr_data = parse('$..TechnicalEvaluationCriteria[*]')
#     technical_criteria = [match.value for match in jsonpath_expr_data.find(info_tenderer)]
#     print("DIRECTO TECHNICALCRITERIA",technical_criteria)
#     print(len(technical_criteria))
#     jsonpath_expr_data = parse('$..FinancialEvaluationCriteria[*]')
#     financial_criteria = [match.value for match in jsonpath_expr_data.find(info_tenderer)]
#     # print("DIRECTO FINANCIALCRITERIA",financial_criteria)
#     print('LEN CRITERIOA FINANCIAL',len(financial_criteria))
#     jsonpath_expr_data = parse('$..SpecificTendererRequirement[*]')
#     specific_tendering = [match.value for match in jsonpath_expr_data.find(info_tenderer)]
#     # print("DIRECTO SPECIFICTENDER",specific_tendering)
#     print("LEN SPECIFIC TENDERING",len(specific_tendering))

#     if len(technical_criteria)>0:
#         for i in range(int(len(technical_criteria)/2)):
#             print("TIPO: ", technical_criteria[i*2].values()," NOMBRE: ", technical_criteria[(i*2)+1].values())
#             descripcion = list(technical_criteria[(i*2)+1].values())[0]
#             code_type = list(technical_criteria[(i*2)].values())[0]
#             registros.append({
#                 "pliego_id": id,
#                 "TIPO":"Criterios Tecnicos",
#                 "DESCRIPCION":descripcion,
#                 "CODIGO_TIPO": code_type
#             })
#     if len(financial_criteria)>0:
#         for i in range(int(len(financial_criteria)/2)):
#             print("TIPO: ", financial_criteria[i*2].values()," NOMBRE: ", financial_criteria[(i*2)+1].values())
#             descripcion = list(financial_criteria[(i*2)+1].values())[0]
#             code_type = list(financial_criteria[(i*2)].values())[0]
#             registros.append({
#                 "pliego_id": id,
#                 "TIPO":"Criterios Financieros",
#                 "DESCRIPCION":descripcion,
#                 "CODIGO_TIPO": code_type
#             })
            
#     if len(specific_tendering)>0:
#         for i in range(int(len(specific_tendering)/2)):
#             print("TIPO: ", specific_tendering[i*2].values()," NOMBRE: ", specific_tendering[(i*2)+1].values())
#             descripcion = list(specific_tendering[(i*2)+1].values())[0]
#             code_type = list(specific_tendering[(i*2)].values())[0]
#             registros.append({
#                 "pliego_id": id,
#                 "TIPO":"Requisitos",
#                 "DESCRIPCION":descripcion,
#                 "CODIGO_TIPO": code_type
#             })
    
    
#     df = pd.DataFrame(registros)
#     from tabulate import tabulate
#     print(tabulate(df,tablefmt='fancy_grid'))

#     # ## Mostrar en forma de tabla
#     # print("\n=== Datos de requisitos de calificación del licitador ===")
#     # print(df.to_string(index=False))
#     return df

# def extraccion_docs(info_docs, id):
#     expediente_id = id
#     registros = []
#     tipo=None
#     descripcion=None
#     code_type = None

#     legal_expr_data = parse('$..LegalDocumentReference[*]')
#     legal_document = [match.value for match in legal_expr_data.find(info_docs)]
#     print("Documentacion Legal",legal_document)
#     additional_expr_data = parse('$..AdditionalDocumentReference[*]')
#     additional_document = [match.value for match in additional_expr_data.find(info_docs)]
#     print("Documentacion Adicional",additional_document)
#     technical_expr_data = parse('$..TechnicalDocumentReference[*]')
#     technical_document = [match.value for match in technical_expr_data.find(info_docs)]
#     print("Documentacion Tecnica",technical_document)

#     tipos = {
#         "Documentacion Legal": legal_document,
#         "Documentacion Adicional": additional_document,
#         "Documentacion Tecnica": technical_document
#     }    
    
#     for tipo, documentos in tipos.items():
#         for doc in documentos:
#             # A veces el JSON tiene sublistas anidadas, las normalizamos
#             if isinstance(doc, list):
#                 # Inicializamos listas vacías
#                 ids_extraidos = []
#                 uris_extraidos = []
#                 for elemento in doc:
#                     if isinstance(elemento,dict):
#                         id_data = parse('$..ID[*]')
#                         ids = [match.value for match in id_data.find(elemento)]
#                         URI_data = parse('$..URI[*]')
#                         uris = [match.value for match in URI_data.find(elemento)]

#                         # print("EXTRAIDO A LA FUERZA",id,URI)

#                         if ids:
#                             ids_extraidos.extend(ids)
#                         if uris:
#                             uris_extraidos.extend(uris)

#                 # Emparejar ID ↔ URI por posición
#                 for i in range(max(len(ids_extraidos), len(uris_extraidos))):
#                     descripcion = ids_extraidos[i] if i < len(ids_extraidos) else None
#                     uri = uris_extraidos[i] if i < len(uris_extraidos) else None

#                     if descripcion or uri:
#                         registros.append({
#                             "pliego_id": expediente_id,
#                             "TIPO": tipo,
#                             "DESCRIPCION": descripcion,
#                             "URI": uri,
#                             "CODIGO_TIPO": tipo.split()[-1],
#                         })

#             elif isinstance(doc, dict) and 'ID' in doc:
#                 registros.append({
#                     "pliego_id": expediente_id,
#                     "TIPO": tipo,
#                     "DESCRIPCION": doc.get('ID'),
#                     "URI": doc.get('URI'),
#                     "CODIGO_TIPO": tipo.split()[-1],
#                 })
                        
#             #         if isinstance(elemento, dict) and 'ID' in elemento:
#             #             descripcion = elemento['ID']
#             #             # uri = elemento['Attachment']['ExternalReference'][0]['URI']
#             #             registros.append({
#             #                 "tipo": tipo,
#             #                 "descripcion": descripcion,
#             #                 "code_type": tipo.split()[-1],  # Ej: 'Legal' o 'Adicional'
#             #                 "pliego_id": expediente_id,
#             #                 # "URI":"https://contrataciondelestado.es/FileSystem/servlet/GetDocumentByIdServlet?DocumentIdParam=wRdx42YK7ORiAgHYjBHdd/uMjEPXGIBiCZUgvGSvTLbYmi1O%2B6KkJw5FPATujJ2R9Nfirnk1KfldEl2JwW/v1brg5hfG0SzpEzObtIf5XesC1/zDIE0Kw/PWNnLS0Z0z&cifrado=QUC1GjXXSiLkydRHJBmbpw%3D%3D"
#             #                 # "URI": uri
#             #             })
#             #         # if isinstance(elemento, dict) and 'URI' in elemento:
#             #         #     URI = elemento['URI']
#             #         #     registros.append({
#             #         #         "tipo": tipo,
#             #         #         "descripcion": descripcion,
#             #         #         "code_type": tipo.split()[-1],  # Ej: 'Legal' o 'Adicional'
#             #         #         "pliego_id": expediente_id,
#             #         #         "URI":None
#             #         #     })
#             # elif isinstance(doc, dict) and 'ID' in doc:
#             #     registros.append({
#             #         "pliego_id": expediente_id,
#             #         "tipo": tipo,
#             #         "descripcion": doc['ID'],
#             #         "code_type": tipo.split()[-1],
#             #         "URI":None
#             #     })

#     # Convertimos a DataFrame (opcional)
#     df = pd.DataFrame(registros)
#     # print(df)
#     return df

# ## Método de construcción tabla AwardingCriteria
# def extraccion_awarding(info_wanderer, id):
#     registros = []
#     tipo=None
#     descripcion=None
#     code_type=None
#     weight_numeric=None
#     notas=None
#     # legal_document=
#     for sub_info in info_wanderer:
#         # print('SUBINFO',sub_info)
#         for criterio in sub_info.values():
#             # print(criterio)
#             for criter in criterio:
#                 # print('CRITER',criter)

#                 if list(criter.keys())[0]=="Description":
#                     # print(f"{list(sub_info.keys())[0]}-------{list(criter.values())[0]}")
#                     # tipo = list(sub_info.keys())[0]
#                     descripcion = list(criter.values())[0]
#                 if list(criter.keys())[0]in["RequirementTypeCode","EvaluationCriteriaTypeCode","AwardingCriteriaSubTypeCode"]:
#                     # print(f"{list(sub_info.keys())[0]}-------{list(criter.values())[0]}")
#                     # code_type = list(sub_info.keys())[0]
#                     code_type = list(criter.values())[0]
                
#                 if list(criter.keys())[0]in["AwardingCriteriaTypeCode"]:
#                     # print(f"{list(sub_info.keys())[0]}-------{list(criter.values())[0]}")
#                     # code_type = list(sub_info.keys())[0]
#                     tipo = list(criter.values())[0]
#                 if list(criter.keys())[0]in["WeightNumeric"]:
#                     # print(f"{list(sub_info.keys())[0]}-------{list(criter.values())[0]}")
#                     # code_type = list(sub_info.keys())[0]
#                     weight_numeric = list(criter.values())[0]
#                 if list(criter.keys())[0]in["Note"]:
#                     # print(f"{list(sub_info.keys())[0]}-------{list(criter.values())[0]}")
#                     # code_type = list(sub_info.keys())[0]
#                     notas = list(criter.values())[0]
#             registros.append({
#                 "pliego_id": id,
#                 "TIPO":tipo,
#                 "DESCRIPCION":descripcion,
#                 "CODIGO_TIPO": code_type,
#                 "PESO": weight_numeric,
#                 "NOTAS": notas,
#             })

    
#     df = pd.DataFrame(registros)

#     return df

# def extraccion_CPV(info, id):
#     registros = []
#     tipo=None
#     descripcion=None
#     code_type = None
#     weight_numeric=None
#     notas = None
#     # print(len(info_wanderer))
#     for sub_info in info_wanderer:
#         # print('SUBINFO',sub_info)
#         for criterio in sub_info.values():
#             # print(criterio)
#             for criter in criterio:
#                 # print('CRITER',criter)

#                 if list(criter.keys())[0]=="Description":
#                     # print(f"{list(sub_info.keys())[0]}-------{list(criter.values())[0]}")
#                     # tipo = list(sub_info.keys())[0]
#                     descripcion = list(criter.values())[0]
#                 if list(criter.keys())[0]in["RequirementTypeCode","EvaluationCriteriaTypeCode","AwardingCriteriaSubTypeCode"]:
#                     # print(f"{list(sub_info.keys())[0]}-------{list(criter.values())[0]}")
#                     # code_type = list(sub_info.keys())[0]
#                     code_type = list(criter.values())[0]
                
#                 if list(criter.keys())[0]in["AwardingCriteriaTypeCode"]:
#                     # print(f"{list(sub_info.keys())[0]}-------{list(criter.values())[0]}")
#                     # code_type = list(sub_info.keys())[0]
#                     tipo = list(criter.values())[0]
#                 if list(criter.keys())[0]in["WeightNumeric"]:
#                     # print(f"{list(sub_info.keys())[0]}-------{list(criter.values())[0]}")
#                     # code_type = list(sub_info.keys())[0]
#                     weight_numeric = list(criter.values())[0]
#                 if list(criter.keys())[0]in["Note"]:
#                     # print(f"{list(sub_info.keys())[0]}-------{list(criter.values())[0]}")
#                     # code_type = list(sub_info.keys())[0]
#                     notas = list(criter.values())[0]
#             registros.append({
#                 "pliego_id": id,
#                 "TIPO":tipo,
#                 "DESCRIPCION":descripcion,
#                 "CODIGO_TIPO": code_type,
#                 "PESO": weight_numeric,
#                 "NOTAS": notas,
#             })
#     # pprint.pprint(registros)

    
#     df = pd.DataFrame(registros)

#     # ## Mostrar en forma de tabla
#     # print("\n=== Datos de requisitos de calificación del licitador ===")
#     # print(df.to_string(index=False))
#     return df

# def lectura_de_parquets(general="Pliegos_general", requisitos="Requisitos_general", criterios= "Criterios_general"):
#     df_criterios = pd.read_parquet(criterios+".parquet", engine="pyarrow")
#     df_requisitos = pd.read_parquet(requisitos+".parquet", engine="pyarrow")
#     df_general = pd.read_parquet(general+".parquet", engine="pyarrow")
#     return df_general, df_requisitos, df_criterios

# def aplicar_filtro(df_general_P="", df_criterios_P="", df_requisitos_P="", filtros=""):
#     with open('Pliegos\Vehículosparalali\info.json', "r", encoding='utf-8') as file:
#         data = json.load(file)
#     df_general, df_requisitos, df_criterios=lectura_de_parquets()
#     # print(data)
    
#     jsonpath_expr = parse('$.ProcurementProject[*]')

#     procurement = [match.value for match in jsonpath_expr.find(data)]
#     jsonpath_expr = parse('$..RequiredCommodityClassification[*].ItemClassificationCode')
#     codes = [match.value for match in jsonpath_expr.find(procurement)]
#     # print(list(set(codes)))



# # aplicar_filtro()

# ## Método de construcción tabla ContractExecutionRequirement

# import json
# from tabulate import tabulate
# import sys
# # Redirigir todo lo que se imprime a un archivo
# sys.stdout = open("debug_log_construccion_bd.txt", "w", encoding="utf-8")
# sys.stderr = sys.stdout  # Opcional: también guarda errores

# # === Uso ===
# df_general, df_tendering, df_awarding, df_docs = unificar_pliegos_en_df("Pliegos")
# # print("==== DATOS GENERAL ====")
# # print(tabulate(df_general,tablefmt='fancy_grid'))

# # print("==== DATOS REQUISITOS CLASIFICACIÓN ====")
# # print(tabulate(df_tendering,tablefmt='fancy_grid'))

# # print("==== DATOS CRITERIOS DE ADJUDICACIÓN ====")
# # print(tabulate(df_awarding,tablefmt='fancy_grid'))

# # print("==== DOCUMENTACION ======")
# # print(tabulate(df_docs,tablefmt='fancy_grid'))

# df_general.to_parquet("src\data\Pliegos_general.parquet", index=False, engine="pyarrow")
# df_tendering.to_parquet("src\data\Requisitos_general.parquet", index=False, engine="pyarrow")
# df_awarding.to_parquet("src\data\Criterios_general.parquet", index=False, engine="pyarrow")
# df_docs.to_parquet("src\data\Documentacion_general.parquet", index=False, engine= "pyarrow")
# # with open('Pliegos\Suministrodeproyec\info.json', "r", encoding='utf-8') as file:
# #     data = json.load(file)

# # extraccion_data_relevante(data)


"""
Sistema de Procesamiento de Pliegos de Contratación Pública
Versión mejorada con optimizaciones de rendimiento, validación robusta y mejor mantenibilidad
"""

import pandas as pd
import json
import os
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
from jsonpath_ng.ext import parse
from tabulate import tabulate


# ============================================================================
# CONFIGURACIÓN DE LOGGING
# ============================================================================

def setup_logging(log_file: str = "proceso_pliegos.log") -> logging.Logger:
    """Configura el sistema de logging con archivo y consola."""
    logger = logging.getLogger("ProcesadorPliegos")
    logger.setLevel(logging.INFO)
    
    # Evitar duplicación de handlers
    if logger.handlers:
        return logger
    
    # Formato del log
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Handler para archivo
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    
    # Handler para consola
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger


logger = setup_logging()


# ============================================================================
# DATACLASSES PARA ESTRUCTURAS DE DATOS
# ============================================================================

@dataclass
class PliegoGeneral:
    """Información general de un pliego."""
    ID: str
    ENTIDAD: str
    CPV: List[str]
    IMPORTE: str
    ESTADO: str
    NOMBRE_PROYECTO: str
    FECHA_ACTUALIZACION: str
    FECHA_LIMITE: Optional[str]
    carpeta_origen: str = ""
    Ubicacion: str = ""
    ruta_json: str = ""


@dataclass
class Requisito:
    """Requisito de calificación del licitador."""
    pliego_id: str
    TIPO: str
    DESCRIPCION: str
    CODIGO_TIPO: str


@dataclass
class CriterioAdjudicacion:
    """Criterio de adjudicación."""
    pliego_id: str
    TIPO: Optional[str]
    DESCRIPCION: Optional[str]
    CODIGO_TIPO: Optional[str]
    PESO: Optional[str]
    NOTAS: Optional[str]


@dataclass
class Documento:
    """Documento asociado al pliego."""
    pliego_id: str
    TIPO: str
    DESCRIPCION: Optional[str]
    URI: Optional[str]
    CODIGO_TIPO: str


# ============================================================================
# UTILIDADES
# ============================================================================

class JSONPathExtractor:
    """Utilidad para extraer datos con JSONPath de forma segura."""
    
    @staticmethod
    def extract(data: dict, path: str, default=None):
        """Extrae valores usando JSONPath."""
        try:
            expr = parse(path)
            matches = [match.value for match in expr.find(data)]
            return matches if matches else default
        except Exception as e:
            logger.warning(f"Error extrayendo path '{path}': {e}")
            return default
    
    @staticmethod
    def extract_first(data: dict, path: str, default=None):
        """Extrae el primer valor encontrado."""
        result = JSONPathExtractor.extract(data, path, default=[])
        return result[0] if result else default


# ============================================================================
# VALIDADORES
# ============================================================================

class ValidadorJSON:
    """Validador de estructura de JSON de pliegos."""
    
    @staticmethod
    def validar_estructura_basica(data: dict) -> bool:
        """Valida que el JSON tenga la estructura mínima esperada."""
        campos_requeridos = ['summary', 'ProcurementProject']
        for campo in campos_requeridos:
            if campo not in data or not data[campo]:
                logger.error(f"Campo requerido '{campo}' faltante o vacío")
                return False
        return True
    
    @staticmethod
    def validar_summary(summary_str: str) -> Tuple[bool, Optional[List[str]]]:
        """Valida y parsea el campo summary."""
        try:
            datos = summary_str.split(";")
            if len(datos) != 4:
                logger.error(f"Summary esperaba 4 campos, recibió {len(datos)}")
                return False, None
            
            resultado = []
            for dato in datos:
                if ":" not in dato:
                    logger.error(f"Formato incorrecto en summary: {dato}")
                    return False, None
                resultado.append(dato.split(":", 1)[1].strip())
            
            return True, resultado
        except Exception as e:
            logger.error(f"Error parseando summary: {e}")
            return False, None


# ============================================================================
# EXTRACTORES DE DATOS
# ============================================================================

class ExtractorPliegoGeneral:
    """Extractor de datos generales del pliego."""
    
    @staticmethod
    def extraer(data: dict) -> Optional[PliegoGeneral]:
        """Extrae información general del pliego."""
        try:
            # Validar estructura
            if not ValidadorJSON.validar_estructura_basica(data):
                return None
            
            # Extraer y validar summary
            summary_str = data['summary'][0]
            valido, datos = ValidadorJSON.validar_summary(summary_str)
            if not valido:
                return None
            
            id_, entidad, importe, estado = datos
            
            # Extraer updated
            updated = data.get("updated", [None])[0]
            
            # Extraer fecha límite
            fecha_limite = JSONPathExtractor.extract_first(
                data, 
                '$..TenderSubmissionDeadlinePeriod[*].EndDate'
            )
            
            # Extraer nombre del proyecto
            procurement_data = data.get("ProcurementProject", [[]])[0]
            nombre = JSONPathExtractor.extract_first(
                procurement_data,
                '$[?(@.Name)].Name'
            )
            
            # Extraer códigos CPV
            cpv_codes = JSONPathExtractor.extract(
                procurement_data,
                '$..RequiredCommodityClassification[*].ItemClassificationCode',
                default=[]
            )
            
            return PliegoGeneral(
                ID=id_,
                ENTIDAD=entidad,
                CPV=cpv_codes,
                IMPORTE=importe,
                ESTADO=estado,
                NOMBRE_PROYECTO=nombre,
                FECHA_ACTUALIZACION=updated,
                FECHA_LIMITE=fecha_limite
            )
            
        except Exception as e:
            logger.error(f"Error extrayendo pliego general: {e}", exc_info=True)
            return None


class ExtractorRequisitos:
    """Extractor de requisitos de calificación."""
    
    @staticmethod
    def extraer(data: dict, pliego_id: str) -> List[Requisito]:
        """Extrae requisitos técnicos, financieros y específicos."""
        requisitos = []
        
        try:
            tenderer_data = data.get("TendererQualificationRequest", [])
            if not tenderer_data:
                return requisitos
            
            tenderer_data = tenderer_data[0]
            
            # Extraer criterios técnicos
            requisitos.extend(
                ExtractorRequisitos._extraer_criterios(
                    tenderer_data,
                    '$..TechnicalEvaluationCriteria[*]',
                    "Criterios Tecnicos",
                    pliego_id
                )
            )
            
            # Extraer criterios financieros
            requisitos.extend(
                ExtractorRequisitos._extraer_criterios(
                    tenderer_data,
                    '$..FinancialEvaluationCriteria[*]',
                    "Criterios Financieros",
                    pliego_id
                )
            )
            
            # Extraer requisitos específicos
            requisitos.extend(
                ExtractorRequisitos._extraer_criterios(
                    tenderer_data,
                    '$..SpecificTendererRequirement[*]',
                    "Requisitos",
                    pliego_id
                )
            )
            
        except Exception as e:
            logger.error(f"Error extrayendo requisitos para {pliego_id}: {e}")
        
        return requisitos
    
    @staticmethod
    def _extraer_criterios(data: dict, path: str, tipo: str, pliego_id: str) -> List[Requisito]:
        """Extrae criterios de un tipo específico."""
        requisitos = []
        criterios = JSONPathExtractor.extract(data, path, default=[])
        
        # Procesar en pares (código, descripción)
        for i in range(0, len(criterios), 2):
            if i + 1 < len(criterios):
                try:
                    codigo_item = criterios[i]
                    desc_item = criterios[i + 1]
                    
                    # Extraer valores del diccionario
                    codigo = None
                    descripcion = None
                    
                    if isinstance(codigo_item, dict):
                        # Buscar el código en las claves conocidas
                        for key in ['EvaluationCriteriaTypeCode', 'RequirementTypeCode']:
                            if key in codigo_item:
                                codigo = codigo_item[key]
                                break
                    
                    if isinstance(desc_item, dict) and 'Description' in desc_item:
                        descripcion = desc_item['Description']
                    
                    if codigo and descripcion:
                        requisitos.append(Requisito(
                            pliego_id=pliego_id,
                            TIPO=tipo,
                            DESCRIPCION=descripcion,
                            CODIGO_TIPO=codigo
                        ))
                except Exception as e:
                    logger.warning(f"Error procesando criterio individual: {e}")
        
        return requisitos


class ExtractorCriterios:
    """Extractor de criterios de adjudicación."""
    
    @staticmethod
    def extraer(data: dict, pliego_id: str) -> List[CriterioAdjudicacion]:
        """Extrae criterios de adjudicación."""
        criterios = []
        
        try:
            awarding_data = data.get("AwardingTerms", [])
            if not awarding_data:
                return criterios
            
            awarding_data = awarding_data[0]
            
            for item in awarding_data:
                if not isinstance(item, dict):
                    continue
                
                for key, value in item.items():
                    if key == "AwardingCriteria" and isinstance(value, list):
                        criterio = ExtractorCriterios._procesar_criterio(value, pliego_id)
                        if criterio:
                            criterios.append(criterio)
        
        except Exception as e:
            logger.error(f"Error extrayendo criterios para {pliego_id}: {e}")
        
        return criterios
    
    @staticmethod
    def _procesar_criterio(criterio_list: list, pliego_id: str) -> Optional[CriterioAdjudicacion]:
        """Procesa un criterio individual."""
        try:
            criterio_data = {
                'tipo': None,
                'descripcion': None,
                'codigo_tipo': None,
                'peso': None,
                'notas': None
            }
            
            for item in criterio_list:
                if not isinstance(item, dict):
                    continue
                
                if 'AwardingCriteriaTypeCode' in item:
                    criterio_data['tipo'] = item['AwardingCriteriaTypeCode']
                elif 'Description' in item:
                    criterio_data['descripcion'] = item['Description']
                elif 'AwardingCriteriaSubTypeCode' in item:
                    criterio_data['codigo_tipo'] = item['AwardingCriteriaSubTypeCode']
                elif 'WeightNumeric' in item:
                    criterio_data['peso'] = item['WeightNumeric']
                elif 'Note' in item:
                    criterio_data['notas'] = item['Note']
            
            return CriterioAdjudicacion(
                pliego_id=pliego_id,
                TIPO=criterio_data['tipo'],
                DESCRIPCION=criterio_data['descripcion'],
                CODIGO_TIPO=criterio_data['codigo_tipo'],
                PESO=criterio_data['peso'],
                NOTAS=criterio_data['notas']
            )
        
        except Exception as e:
            logger.warning(f"Error procesando criterio individual: {e}")
            return None


class ExtractorDocumentos:
    """Extractor de documentos asociados."""
    
    TIPOS_DOCUMENTOS = {
        "Legal": '$..LegalDocumentReference[*]',
        "Adicional": '$..AdditionalDocumentReference[*]',
        "Tecnica": '$..TechnicalDocumentReference[*]'
    }
    
    @staticmethod
    def extraer(data: dict, pliego_id: str) -> List[Documento]:
        """Extrae todos los documentos asociados al pliego."""
        documentos = []
        
        for tipo, path in ExtractorDocumentos.TIPOS_DOCUMENTOS.items():
            docs_tipo = JSONPathExtractor.extract(data, path, default=[])
            
            for doc in docs_tipo:
                docs_procesados = ExtractorDocumentos._procesar_documento(
                    doc, tipo, pliego_id
                )
                documentos.extend(docs_procesados)
        
        return documentos
    
    @staticmethod
    def _procesar_documento(doc, tipo: str, pliego_id: str) -> List[Documento]:
        """Procesa un documento individual o lista de documentos."""
        documentos = []
        
        try:
            # Si es una lista, procesamos cada elemento
            if isinstance(doc, list):
                ids_extraidos = []
                uris_extraidos = []
                
                for elemento in doc:
                    if isinstance(elemento, dict):
                        # Extraer IDs
                        id_vals = JSONPathExtractor.extract(elemento, '$..ID[*]', default=[])
                        ids_extraidos.extend(id_vals)
                        
                        # Extraer URIs
                        uri_vals = JSONPathExtractor.extract(elemento, '$..URI[*]', default=[])
                        uris_extraidos.extend(uri_vals)
                
                # Emparejar IDs con URIs
                max_len = max(len(ids_extraidos), len(uris_extraidos))
                for i in range(max_len):
                    descripcion = ids_extraidos[i] if i < len(ids_extraidos) else None
                    uri = uris_extraidos[i] if i < len(uris_extraidos) else None
                    
                    if descripcion or uri:
                        documentos.append(Documento(
                            pliego_id=pliego_id,
                            TIPO=f"Documentacion {tipo}",
                            DESCRIPCION=descripcion,
                            URI=uri,
                            CODIGO_TIPO=tipo
                        ))
            
            # Si es un diccionario con ID
            elif isinstance(doc, dict) and 'ID' in doc:
                documentos.append(Documento(
                    pliego_id=pliego_id,
                    TIPO=f"Documentacion {tipo}",
                    DESCRIPCION=doc.get('ID'),
                    URI=doc.get('URI'),
                    CODIGO_TIPO=tipo
                ))
        
        except Exception as e:
            logger.warning(f"Error procesando documento: {e}")
        
        return documentos


# ============================================================================
# PROCESADOR PRINCIPAL
# ============================================================================

class ProcesadorPliegos:
    """Procesador principal de pliegos."""
    
    def __init__(self, ruta_base: str = "Pliegos"):
        self.ruta_base = Path(ruta_base)
        self.stats = {
            'procesados': 0,
            'errores': 0,
            'omitidos': 0
        }
    
    def procesar_todos(self) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """Procesa todos los pliegos en la ruta base."""
        logger.info(f"Iniciando procesamiento desde: {self.ruta_base}")
        
        # Listas para acumular resultados
        listas = {
            'general': [],
            'requisitos': [],
            'criterios': [],
            'documentos': []
        }
        
        # Recorrer estructura de carpetas
        for carpeta, _, archivos in os.walk(self.ruta_base):
            if "info.json" not in archivos:
                continue
            
            ruta_json = Path(carpeta) / "info.json"
            
            try:
                resultado = self._procesar_archivo(ruta_json)
                
                if resultado:
                    # Añadir metadatos
                    resultado['general'].carpeta_origen = Path(carpeta).name
                    resultado['general'].ruta_json = str(ruta_json)
                    
                    # Extraer ubicación (3 niveles arriba)
                    partes = Path(carpeta).parts
                    resultado['general'].Ubicacion = partes[-3] if len(partes) >= 3 else ""
                    
                    # Acumular resultados
                    listas['general'].append(asdict(resultado['general']))
                    listas['requisitos'].extend([asdict(r) for r in resultado['requisitos']])
                    listas['criterios'].extend([asdict(c) for c in resultado['criterios']])
                    listas['documentos'].extend([asdict(d) for d in resultado['documentos']])
                    
                    self.stats['procesados'] += 1
                    logger.info(f"✅ Procesado: {ruta_json}")
                else:
                    self.stats['omitidos'] += 1
            
            except Exception as e:
                self.stats['errores'] += 1
                logger.error(f"⚠️ Error procesando {ruta_json}: {e}", exc_info=True)
        
        # Convertir a DataFrames
        df_general = pd.DataFrame(listas['general'])
        df_requisitos = pd.DataFrame(listas['requisitos'])
        df_criterios = pd.DataFrame(listas['criterios'])
        df_documentos = pd.DataFrame(listas['documentos'])
        
        # Mostrar estadísticas
        self._mostrar_estadisticas()
        
        return df_general, df_requisitos, df_criterios, df_documentos
    
    def _procesar_archivo(self, ruta_json: Path) -> Optional[Dict]:
        """Procesa un archivo JSON individual."""
        try:
            with open(ruta_json, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Extraer datos
            pliego_general = ExtractorPliegoGeneral.extraer(data)
            if not pliego_general:
                logger.warning(f"No se pudo extraer datos generales de {ruta_json}")
                return None
            
            pliego_id = pliego_general.ID
            
            requisitos = ExtractorRequisitos.extraer(data, pliego_id)
            criterios = ExtractorCriterios.extraer(data, pliego_id)
            documentos = ExtractorDocumentos.extraer(data, pliego_id)
            
            return {
                'general': pliego_general,
                'requisitos': requisitos,
                'criterios': criterios,
                'documentos': documentos
            }
        
        except json.JSONDecodeError as e:
            logger.error(f"Error de formato JSON en {ruta_json}: {e}")
            return None
        except Exception as e:
            logger.error(f"Error inesperado procesando {ruta_json}: {e}")
            return None
    
    def _mostrar_estadisticas(self):
        """Muestra estadísticas del procesamiento."""
        logger.info("=" * 60)
        logger.info("ESTADÍSTICAS DE PROCESAMIENTO")
        logger.info("=" * 60)
        logger.info(f"✅ Archivos procesados exitosamente: {self.stats['procesados']}")
        logger.info(f"⚠️  Archivos con errores: {self.stats['errores']}")
        logger.info(f"⏭️  Archivos omitidos: {self.stats['omitidos']}")
        logger.info(f"📊 Total de archivos: {sum(self.stats.values())}")
        logger.info("=" * 60)


# ============================================================================
# UTILIDADES DE PERSISTENCIA
# ============================================================================

class GestorPersistencia:
    """Gestor de persistencia de datos."""
    
    @staticmethod
    def guardar_parquets(
        df_general: pd.DataFrame,
        df_requisitos: pd.DataFrame,
        df_criterios: pd.DataFrame,
        df_documentos: pd.DataFrame,
        directorio: str = "src/data"
    ):
        """Guarda los DataFrames en formato Parquet."""
        try:
            # Crear directorio si no existe
            Path(directorio).mkdir(parents=True, exist_ok=True)
            
            # Guardar cada DataFrame
            archivos = {
                'Pliegos_general.parquet': df_general,
                'Requisitos_general.parquet': df_requisitos,
                'Criterios_general.parquet': df_criterios,
                'Documentacion_general.parquet': df_documentos
            }
            
            for nombre, df in archivos.items():
                ruta = Path(directorio) / nombre
                df.to_parquet(ruta, index=False, engine="pyarrow")
                logger.info(f"💾 Guardado: {ruta} ({len(df)} registros)")
            
            logger.info("✅ Todos los archivos guardados exitosamente")
        
        except Exception as e:
            logger.error(f"Error guardando archivos Parquet: {e}", exc_info=True)
    
    @staticmethod
    def leer_parquets(directorio: str = "src/data") -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """Lee los DataFrames desde archivos Parquet."""
        try:
            df_general = pd.read_parquet(Path(directorio) / "Pliegos_general.parquet")
            df_requisitos = pd.read_parquet(Path(directorio) / "Requisitos_general.parquet")
            df_criterios = pd.read_parquet(Path(directorio) / "Criterios_general.parquet")
            df_documentos = pd.read_parquet(Path(directorio) / "Documentacion_general.parquet")
            
            logger.info("✅ Archivos Parquet cargados exitosamente")
            return df_general, df_requisitos, df_criterios, df_documentos
        
        except Exception as e:
            logger.error(f"Error leyendo archivos Parquet: {e}", exc_info=True)
            raise


# ============================================================================
# FUNCIÓN PRINCIPAL
# ============================================================================

def main():
    """Función principal de ejecución."""
    logger.info("=" * 60)
    logger.info("SISTEMA DE PROCESAMIENTO DE PLIEGOS - INICIO")
    logger.info("=" * 60)
    
    # Procesar todos los pliegos
    procesador = ProcesadorPliegos("Pliegos")
    df_general, df_requisitos, df_criterios, df_documentos = procesador.procesar_todos()
    
    # Mostrar resumen de datos
    logger.info("\n📊 RESUMEN DE DATOS PROCESADOS:")
    logger.info(f"  - Pliegos generales: {len(df_general)}")
    logger.info(f"  - Requisitos: {len(df_requisitos)}")
    logger.info(f"  - Criterios de adjudicación: {len(df_criterios)}")
    logger.info(f"  - Documentos: {len(df_documentos)}")
    
    # Guardar en Parquet
    GestorPersistencia.guardar_parquets(
        df_general, df_requisitos, df_criterios, df_documentos
    )
    
    logger.info("=" * 60)
    logger.info("PROCESAMIENTO COMPLETADO EXITOSAMENTE")
    logger.info("=" * 60)
    
    return df_general, df_requisitos, df_criterios, df_documentos


if __name__ == "__main__":
    main()