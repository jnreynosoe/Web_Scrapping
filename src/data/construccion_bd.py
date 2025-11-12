import pandas as pd
import json
import os

from jsonpath_ng.ext import parse
from jsonpath_ng import parse

import traceback
import re

from datetime import datetime, date

def unificar_pliegos_en_df(ruta_base="Pliegos"):
    df_general = pd.DataFrame()
    df_tendering_general= pd.DataFrame()
    df_awarding_general= pd.DataFrame()
    df_docs_general = pd.DataFrame()

    ##Se aplica el filtro de geografia, por la facilidad de busqueda en carpetas.
    for carpeta, subcarpetas, archivos in os.walk(ruta_base):
        # print(f"carpeta {carpeta}, subcarpetas {subcarpetas}")
        # if len(filtro_ENETIC['geografia'])>0 :
        #     # print("ENTRO",filtro_ENETIC['geografia'],subcarpetas)
        #     if not any(filtro in carpeta for filtro in filtro_ENETIC['geografia']):
        #     # if not list(set(subcarpetas) & set(filtro_ENETIC["geografia"])):
        #         continue

        if "info.json" in archivos:
            ruta_json = os.path.join(carpeta, "info.json")

            try:
                with open(ruta_json, "r", encoding="utf-8") as f:
                    data_json = json.load(f)

                # Procesar con tu función actual
                df_temp, df_tendering, df_awarding, df_docs = extraccion_data_relevante(data_json)
                # if df_temp["FECHA_LIMITE"]:
                    # fecha_str = df_temp["FECHA_LIMITE"]

                    # # Convertir el string a un objeto date
                    # fecha = datetime.strptime(fecha_str, "%Y-%m-%d").date()

                    # # Obtener la fecha actual
                    # hoy = date.today()

                    # # Comparar
                    # if fecha < hoy:
                    #     print("📅 La fecha ya pasó.")
                    # else:

                # Añadir info contextual (nombre carpeta o ruta)
                df_temp["carpeta_origen"] = os.path.basename(carpeta)
                df_temp['Ubicacion'] = ruta_json.split(os.sep)[-3]
                df_temp["ruta_json"] = ruta_json

                # Concatenar al dataframe general
                df_general = pd.concat([df_general, df_temp], ignore_index=True)
                # Concatenar al dataframe tendering general
                df_tendering_general = pd.concat([df_tendering_general, df_tendering], ignore_index=True)
                # Concatenar al dataframe awarding general
                df_awarding_general = pd.concat([df_awarding_general, df_awarding], ignore_index=True)
                # Concatenar al dataframe de docs general
                df_docs_general = pd.concat([df_docs_general, df_docs], ignore_index= True)

                print(f"✅ Procesado: {ruta_json}")

            except Exception as e:
                print(f"⚠️ Error en {ruta_json}: {e}")
                tb = traceback.extract_tb(e.__traceback__)
                for archivo, linea, funcion, texto in tb:
                    print(f"📌 Archivo: {archivo}, Línea: {linea}, Función: {funcion}")
                    print(f"👉 Código: {texto}")
                tb = traceback.extract_tb(e.__traceback__)
                for archivo, linea, funcion, texto in tb:
                    print(f"📌 Archivo: {archivo}, Línea: {linea}, Función: {funcion}")
                    print(f"👉 Código: {texto}")

    print(f"\n📊 Total de registros combinados: {len(df_general)}")
    return df_general, df_tendering_general, df_awarding_general, df_docs_general


def extraccion_data_relevante(json):
    registros=[]
    fecha_limite = None
    ## Summary
    datos = json['summary'][0].split(";")

    ##Updated
    updated = json["updated"][0]

    for i in range(len(datos)):
        datos[i]= datos[i].split(":")[1]

    id_, entidad, importe, estado = datos

    ## TenderSubmissionDeadlinePeriod
    # fecha_limite = json["TenderSubmissionDeadlinePeriod"][0][0]["EndDate"]
    jsonpath_expr_data = parse('$..TenderSubmissionDeadlinePeriod[*].EndDate')
    fecha_res = [match.value for match in jsonpath_expr_data.find(json)]#[0]
    if len(fecha_res)>0:
        fecha_limite = fecha_res[0]
    # print(codes)
    # data=json["TenderSubmissionDeadlinePeriod"][0]    
    # fecha_limite= next((d["EndDate"] for d in data if "EndDate" in d), None)

    ## ProcurementProject
    data = json["ProcurementProject"][0]  # accede a la lista interna
    name = next((d["Name"] for d in data if "Name" in d), None)

    jsonpath_expr = parse('$.ProcurementProject[*]')

    procurement = [match.value for match in jsonpath_expr.find(data)]
    jsonpath_expr = parse('$..RequiredCommodityClassification[*].ItemClassificationCode')
    codes = [match.value for match in jsonpath_expr.find(data)]
    # print("CODIGOS PARA FILTRADO",list(set(codes)))
    contador=0
    # if ((set(codes) & set(filtro_ENETIC["CPV"])) and float(re.findall(r'\d+\.?\d*', importe)[0])>filtro_ENETIC["import_maximo"]) or True:
        # print("APTO ENETIC", list(set(codes) & set(filtro_ENETIC)))
    # print("APTOS ENETIC", contador)


    ## Guardar en lista de registros
    registros.append({  
        "ID": id_,
        "ENTIDAD": entidad,
        "CPV": codes,
        "IMPORTE": importe,
        "ESTADO": estado,
        # "Ubicacion":
        "NOMBRE_PROYECTO": name,
        "FECHA_ACTUALIZACION": updated,
        "FECHA_LIMITE": fecha_limite
    })

    ## Crear DataFrame
    df = pd.DataFrame(registros)

    # ## Mostrar en forma de tabla
    # print("\n=== Datos del Pliego ===")
    # print(df.to_string(index=False))
    
    ##TendererQualificationRequest
    if len(json["TendererQualificationRequest"])>0:
        tenderer = extraccion_tenderer(json['TendererQualificationRequest'][0], id_)
    else:
        tenderer=pd.DataFrame([])
    if len(json["AwardingTerms"])>0:
        awarding = extraccion_awarding(json["AwardingTerms"][0],id_)
    else:
        awarding=pd.DataFrame([])
    docs = extraccion_docs(json, id_)
    return df, tenderer, awarding, docs
    print(f'ID: {id}, Entidad: {entidad}, Importe: {importe}. Estado: {estado}, Nombre: {name}, Fecha Actualizacion: {updated}, Fecha Limite: {fecha_limite}')

## Método de construcción tabla TendererQualificationRequest
def extraccion_tenderer(info_tenderer, id):
    registros = []
    tipo=None
    descripcion=None
    code_type = None

    jsonpath_expr_data = parse('$..TechnicalEvaluationCriteria[*]')
    technical_criteria = [match.value for match in jsonpath_expr_data.find(info_tenderer)]
    print("DIRECTO TECHNICALCRITERIA",technical_criteria)
    print(len(technical_criteria))
    jsonpath_expr_data = parse('$..FinancialEvaluationCriteria[*]')
    financial_criteria = [match.value for match in jsonpath_expr_data.find(info_tenderer)]
    # print("DIRECTO FINANCIALCRITERIA",financial_criteria)
    print('LEN CRITERIOA FINANCIAL',len(financial_criteria))
    jsonpath_expr_data = parse('$..SpecificTendererRequirement[*]')
    specific_tendering = [match.value for match in jsonpath_expr_data.find(info_tenderer)]
    # print("DIRECTO SPECIFICTENDER",specific_tendering)
    print("LEN SPECIFIC TENDERING",len(specific_tendering))

    if len(technical_criteria)>0:
        for i in range(int(len(technical_criteria)/2)):
            print("TIPO: ", technical_criteria[i*2].values()," NOMBRE: ", technical_criteria[(i*2)+1].values())
            descripcion = list(technical_criteria[(i*2)+1].values())[0]
            code_type = list(technical_criteria[(i*2)].values())[0]
            registros.append({
                "pliego_id": id,
                "TIPO":"Criterios Tecnicos",
                "DESCRIPCION":descripcion,
                "CODIGO_TIPO": code_type
            })
    if len(financial_criteria)>0:
        for i in range(int(len(financial_criteria)/2)):
            print("TIPO: ", financial_criteria[i*2].values()," NOMBRE: ", financial_criteria[(i*2)+1].values())
            descripcion = list(financial_criteria[(i*2)+1].values())[0]
            code_type = list(financial_criteria[(i*2)].values())[0]
            registros.append({
                "pliego_id": id,
                "TIPO":"Criterios Financieros",
                "DESCRIPCION":descripcion,
                "CODIGO_TIPO": code_type
            })
            
    if len(specific_tendering)>0:
        for i in range(int(len(specific_tendering)/2)):
            print("TIPO: ", specific_tendering[i*2].values()," NOMBRE: ", specific_tendering[(i*2)+1].values())
            descripcion = list(specific_tendering[(i*2)+1].values())[0]
            code_type = list(specific_tendering[(i*2)].values())[0]
            registros.append({
                "pliego_id": id,
                "TIPO":"Requisitos",
                "DESCRIPCION":descripcion,
                "CODIGO_TIPO": code_type
            })
    
    
    df = pd.DataFrame(registros)
    from tabulate import tabulate
    print(tabulate(df,tablefmt='fancy_grid'))

    # ## Mostrar en forma de tabla
    # print("\n=== Datos de requisitos de calificación del licitador ===")
    # print(df.to_string(index=False))
    return df

def extraccion_docs(info_docs, id):
    expediente_id = id
    registros = []
    tipo=None
    descripcion=None
    code_type = None

    legal_expr_data = parse('$..LegalDocumentReference[*]')
    legal_document = [match.value for match in legal_expr_data.find(info_docs)]
    print("Documentacion Legal",legal_document)
    additional_expr_data = parse('$..AdditionalDocumentReference[*]')
    additional_document = [match.value for match in additional_expr_data.find(info_docs)]
    print("Documentacion Adicional",additional_document)
    technical_expr_data = parse('$..TechnicalDocumentReference[*]')
    technical_document = [match.value for match in technical_expr_data.find(info_docs)]
    print("Documentacion Tecnica",technical_document)

    tipos = {
        "Documentacion Legal": legal_document,
        "Documentacion Adicional": additional_document,
        "Documentacion Tecnica": technical_document
    }    
    
    for tipo, documentos in tipos.items():
        for doc in documentos:
            # A veces el JSON tiene sublistas anidadas, las normalizamos
            if isinstance(doc, list):
                # Inicializamos listas vacías
                ids_extraidos = []
                uris_extraidos = []
                for elemento in doc:
                    if isinstance(elemento,dict):
                        id_data = parse('$..ID[*]')
                        ids = [match.value for match in id_data.find(elemento)]
                        URI_data = parse('$..URI[*]')
                        uris = [match.value for match in URI_data.find(elemento)]

                        # print("EXTRAIDO A LA FUERZA",id,URI)

                        if ids:
                            ids_extraidos.extend(ids)
                        if uris:
                            uris_extraidos.extend(uris)

                # Emparejar ID ↔ URI por posición
                for i in range(max(len(ids_extraidos), len(uris_extraidos))):
                    descripcion = ids_extraidos[i] if i < len(ids_extraidos) else None
                    uri = uris_extraidos[i] if i < len(uris_extraidos) else None

                    if descripcion or uri:
                        registros.append({
                            "pliego_id": expediente_id,
                            "TIPO": tipo,
                            "DESCRIPCION": descripcion,
                            "URI": uri,
                            "CODIGO_TIPO": tipo.split()[-1],
                        })

            elif isinstance(doc, dict) and 'ID' in doc:
                registros.append({
                    "pliego_id": expediente_id,
                    "TIPO": tipo,
                    "DESCRIPCION": doc.get('ID'),
                    "URI": doc.get('URI'),
                    "CODIGO_TIPO": tipo.split()[-1],
                })
                        
            #         if isinstance(elemento, dict) and 'ID' in elemento:
            #             descripcion = elemento['ID']
            #             # uri = elemento['Attachment']['ExternalReference'][0]['URI']
            #             registros.append({
            #                 "tipo": tipo,
            #                 "descripcion": descripcion,
            #                 "code_type": tipo.split()[-1],  # Ej: 'Legal' o 'Adicional'
            #                 "pliego_id": expediente_id,
            #                 # "URI":"https://contrataciondelestado.es/FileSystem/servlet/GetDocumentByIdServlet?DocumentIdParam=wRdx42YK7ORiAgHYjBHdd/uMjEPXGIBiCZUgvGSvTLbYmi1O%2B6KkJw5FPATujJ2R9Nfirnk1KfldEl2JwW/v1brg5hfG0SzpEzObtIf5XesC1/zDIE0Kw/PWNnLS0Z0z&cifrado=QUC1GjXXSiLkydRHJBmbpw%3D%3D"
            #                 # "URI": uri
            #             })
            #         # if isinstance(elemento, dict) and 'URI' in elemento:
            #         #     URI = elemento['URI']
            #         #     registros.append({
            #         #         "tipo": tipo,
            #         #         "descripcion": descripcion,
            #         #         "code_type": tipo.split()[-1],  # Ej: 'Legal' o 'Adicional'
            #         #         "pliego_id": expediente_id,
            #         #         "URI":None
            #         #     })
            # elif isinstance(doc, dict) and 'ID' in doc:
            #     registros.append({
            #         "pliego_id": expediente_id,
            #         "tipo": tipo,
            #         "descripcion": doc['ID'],
            #         "code_type": tipo.split()[-1],
            #         "URI":None
            #     })

    # Convertimos a DataFrame (opcional)
    df = pd.DataFrame(registros)
    # print(df)
    return df

## Método de construcción tabla AwardingCriteria
def extraccion_awarding(info_wanderer, id):
    registros = []
    tipo=None
    descripcion=None
    code_type=None
    weight_numeric=None
    notas=None
    # legal_document=
    for sub_info in info_wanderer:
        # print('SUBINFO',sub_info)
        for criterio in sub_info.values():
            # print(criterio)
            for criter in criterio:
                # print('CRITER',criter)

                if list(criter.keys())[0]=="Description":
                    # print(f"{list(sub_info.keys())[0]}-------{list(criter.values())[0]}")
                    # tipo = list(sub_info.keys())[0]
                    descripcion = list(criter.values())[0]
                if list(criter.keys())[0]in["RequirementTypeCode","EvaluationCriteriaTypeCode","AwardingCriteriaSubTypeCode"]:
                    # print(f"{list(sub_info.keys())[0]}-------{list(criter.values())[0]}")
                    # code_type = list(sub_info.keys())[0]
                    code_type = list(criter.values())[0]
                
                if list(criter.keys())[0]in["AwardingCriteriaTypeCode"]:
                    # print(f"{list(sub_info.keys())[0]}-------{list(criter.values())[0]}")
                    # code_type = list(sub_info.keys())[0]
                    tipo = list(criter.values())[0]
                if list(criter.keys())[0]in["WeightNumeric"]:
                    # print(f"{list(sub_info.keys())[0]}-------{list(criter.values())[0]}")
                    # code_type = list(sub_info.keys())[0]
                    weight_numeric = list(criter.values())[0]
                if list(criter.keys())[0]in["Note"]:
                    # print(f"{list(sub_info.keys())[0]}-------{list(criter.values())[0]}")
                    # code_type = list(sub_info.keys())[0]
                    notas = list(criter.values())[0]
            registros.append({
                "pliego_id": id,
                "TIPO":tipo,
                "DESCRIPCION":descripcion,
                "CODIGO_TIPO": code_type,
                "PESO": weight_numeric,
                "NOTAS": notas,
            })

    
    df = pd.DataFrame(registros)

    return df

def extraccion_CPV(info, id):
    registros = []
    tipo=None
    descripcion=None
    code_type = None
    weight_numeric=None
    notas = None
    # print(len(info_wanderer))
    for sub_info in info_wanderer:
        # print('SUBINFO',sub_info)
        for criterio in sub_info.values():
            # print(criterio)
            for criter in criterio:
                # print('CRITER',criter)

                if list(criter.keys())[0]=="Description":
                    # print(f"{list(sub_info.keys())[0]}-------{list(criter.values())[0]}")
                    # tipo = list(sub_info.keys())[0]
                    descripcion = list(criter.values())[0]
                if list(criter.keys())[0]in["RequirementTypeCode","EvaluationCriteriaTypeCode","AwardingCriteriaSubTypeCode"]:
                    # print(f"{list(sub_info.keys())[0]}-------{list(criter.values())[0]}")
                    # code_type = list(sub_info.keys())[0]
                    code_type = list(criter.values())[0]
                
                if list(criter.keys())[0]in["AwardingCriteriaTypeCode"]:
                    # print(f"{list(sub_info.keys())[0]}-------{list(criter.values())[0]}")
                    # code_type = list(sub_info.keys())[0]
                    tipo = list(criter.values())[0]
                if list(criter.keys())[0]in["WeightNumeric"]:
                    # print(f"{list(sub_info.keys())[0]}-------{list(criter.values())[0]}")
                    # code_type = list(sub_info.keys())[0]
                    weight_numeric = list(criter.values())[0]
                if list(criter.keys())[0]in["Note"]:
                    # print(f"{list(sub_info.keys())[0]}-------{list(criter.values())[0]}")
                    # code_type = list(sub_info.keys())[0]
                    notas = list(criter.values())[0]
            registros.append({
                "pliego_id": id,
                "TIPO":tipo,
                "DESCRIPCION":descripcion,
                "CODIGO_TIPO": code_type,
                "PESO": weight_numeric,
                "NOTAS": notas,
            })
    # pprint.pprint(registros)

    
    df = pd.DataFrame(registros)

    # ## Mostrar en forma de tabla
    # print("\n=== Datos de requisitos de calificación del licitador ===")
    # print(df.to_string(index=False))
    return df

def lectura_de_parquets(general="Pliegos_general", requisitos="Requisitos_general", criterios= "Criterios_general"):
    df_criterios = pd.read_parquet(criterios+".parquet", engine="pyarrow")
    df_requisitos = pd.read_parquet(requisitos+".parquet", engine="pyarrow")
    df_general = pd.read_parquet(general+".parquet", engine="pyarrow")
    return df_general, df_requisitos, df_criterios

def aplicar_filtro(df_general_P="", df_criterios_P="", df_requisitos_P="", filtros=""):
    with open('Pliegos\Vehículosparalali\info.json', "r", encoding='utf-8') as file:
        data = json.load(file)
    df_general, df_requisitos, df_criterios=lectura_de_parquets()
    # print(data)
    
    jsonpath_expr = parse('$.ProcurementProject[*]')

    procurement = [match.value for match in jsonpath_expr.find(data)]
    jsonpath_expr = parse('$..RequiredCommodityClassification[*].ItemClassificationCode')
    codes = [match.value for match in jsonpath_expr.find(procurement)]
    # print(list(set(codes)))



# aplicar_filtro()

## Método de construcción tabla ContractExecutionRequirement

import json
from tabulate import tabulate
import sys
# Redirigir todo lo que se imprime a un archivo
sys.stdout = open("debug_log_construccion_bd.txt", "w", encoding="utf-8")
sys.stderr = sys.stdout  # Opcional: también guarda errores

# === Uso ===
df_general, df_tendering, df_awarding, df_docs = unificar_pliegos_en_df("Pliegos")
# print("==== DATOS GENERAL ====")
# print(tabulate(df_general,tablefmt='fancy_grid'))

# print("==== DATOS REQUISITOS CLASIFICACIÓN ====")
# print(tabulate(df_tendering,tablefmt='fancy_grid'))

# print("==== DATOS CRITERIOS DE ADJUDICACIÓN ====")
# print(tabulate(df_awarding,tablefmt='fancy_grid'))

# print("==== DOCUMENTACION ======")
# print(tabulate(df_docs,tablefmt='fancy_grid'))

df_general.to_parquet("src\data\Pliegos_general.parquet", index=False, engine="pyarrow")
df_tendering.to_parquet("src\data\Requisitos_general.parquet", index=False, engine="pyarrow")
df_awarding.to_parquet("src\data\Criterios_general.parquet", index=False, engine="pyarrow")
df_docs.to_parquet("src\data\Documentacion_general.parquet", index=False, engine= "pyarrow")
# with open('Pliegos\Suministrodeproyec\info.json', "r", encoding='utf-8') as file:
#     data = json.load(file)

# extraccion_data_relevante(data)

