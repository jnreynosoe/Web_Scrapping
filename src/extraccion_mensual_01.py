import requests
from lxml import etree
from html import unescape
import sys
from contextlib import redirect_stdout

from pathlib import Path

from jsonpath_ng.ext import parse
from jsonpath_ng import parse

import os
import shutil

import json
import re
from urllib.parse import urlparse, unquote

import zipfile
import io

import pprint


# CONFIGURACIÓN DE RUTA BASE REMOTA
BASE_DIR_REMOTE = r"\\192.168.49.79\c$\Pliegos"

# FEEDZIP = "https://contrataciondelsectorpublico.gob.es/sindicacion/sindicacion_643/licitacionesPerfilesContratanteCompleto3_202510.zip"
FEEDZIP = "https://contrataciondelsectorpublico.gob.es/sindicacion/sindicacion_643/licitacionesPerfilesContratanteCompleto3_202511.zip"
# FEEDZIP = "https://contrataciondelsectorpublico.gob.es/sindicacion/sindicacion_1143/contratosMenoresPerfilesContratantes_202510.zip"
# FEEDZIP = "https://contrataciondelsectorpublico.gob.es/sindicacion/sindicacion_1044/PlataformasAgregadasSinMenores_202510.zip"

parser = etree.XMLParser(recover=True)
response = requests.get(FEEDZIP)
zip_data = zipfile.ZipFile(io.BytesIO(response.content))

NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "cac": "urn:dgpe:names:draft:codice:schema:xsd:CommonAggregateComponents-2",
    "cbc": "urn:dgpe:names:draft:codice:schema:xsd:CommonBasicComponents-2",
    "place": "urn:dgpe:names:draft:codice-place-ext:schema:xsd:CommonAggregateComponents-2",
}

# Listar archivos dentro
print(zip_data.namelist())

def recorrer_xml(nodo):
    """
    Recorre un nodo XML y devuelve una estructura anidada tipo dict.

    attrib: Nodo el cual se desea recorrer por completo.
    """
    tag = etree.QName(nodo).localname
    texto = nodo.text.strip() if nodo.text and nodo.text.strip() else None

    # Si el nodo no tiene hijos, devolvemos directamente el texto (hoja)
    if len(nodo) == 0:
        return {tag: texto}

    # Si tiene hijos, construimos un dict con sus subnodos
    contenido = []
    for hijo in nodo:
        contenido.append(recorrer_xml(hijo))

    # También guardamos el texto del nodo si existe además de los hijos
    if texto:
        contenido.insert(0, {"_text": texto})

    return {tag: contenido}

def save_json(info, folder_path):
    """Guarda el JSON en la ruta especificada (local o remota)"""
    try:
        os.makedirs(folder_path, exist_ok=True)

        # Guardar JSON con la info
        json_path = os.path.join(folder_path, "info.json")
        print(f"Guardando JSON en: {json_path}")
        
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(info, f, ensure_ascii=False, indent=4)
        
        print(f"✅ JSON guardado correctamente en: {json_path}")
    except Exception as e:
        print(f"⚠️ Error al guardar JSON en {folder_path}: {e}")


def extraer_info(xml_root, claves_interes):
    """
    Recorre el XML y extrae solo las secciones relevantes (por etiqueta).
    """
    info = {k: [] for k in claves_interes}

    for elem in xml_root.iter():
        tag = etree.QName(elem).localname
        if tag in claves_interes:
            info[tag].append(recorrer_xml(elem)[tag])

    return info


def main(FEED, max_items=50):
    # Descarga feed
    r = requests.get(FEED, timeout=60)
    r.raise_for_status()
    root = etree.fromstring(r.content, parser=parser)

    entries = root.xpath("//atom:entry", namespaces={"atom": "http://www.w3.org/2005/Atom"})
    print(f"Entradas encontradas en el feed: {len(entries)}\n")
    print(root)

    list_info_entries = []

    ## Agregar la variable "max_items" en el caso que se desee hacer pruebas limitadas.
    # for i, entry in enumerate(entries[:max_items], start=1):
    for i, entry in enumerate(entries, start=1):
        # Metadatos ATOM
        titulo  = entry.xpath("string(atom:title)",  namespaces={"atom": "http://www.w3.org/2005/Atom"}).strip()
        summary = entry.xpath("string(atom:summary)",namespaces={"atom": "http://www.w3.org/2005/Atom"}).strip()
        enlace  = entry.xpath("string(atom:link/@href)",namespaces={"atom": "http://www.w3.org/2005/Atom"})
        updated = entry.xpath("string(atom:updated)",namespaces={"atom": "http://www.w3.org/2005/Atom"})
        autor   = entry.xpath("string(atom:author/atom:name)",namespaces={"atom": "http://www.w3.org/2005/Atom"}).strip()
        print('-'*100)
        
        claves = [
            "summary",
            "updated",
            "AwardingTerms",
            "TenderingTerms",
            "RequiredFinancialGuarantee",
            "ContractFolderStatus",
            "TendererQualificationRequest",
            "ExternalReference",
            "ProcurementProject",
            "Party",
            "ProcurementProjectLot",
            "ExternalData",
            "AdditionalDocumentReference",
            "LegalDocumentReference",
            "TechnicalDocumentReference",
            "TenderSubmissionDeadlinePeriod",
        ]
        print("ESTADO", summary[-3:])

        if "ESTADO: RES" in summary.upper() or "ESTADO: ADJ" in summary.upper() or "ESTADO: EV" in summary.upper():
            actualizador_de_estados(summary, base_dir=BASE_DIR_REMOTE)
            print("LICITACION RESUELTA")
        else:      
            datos = summary.split(";")
            for i in range(len(datos)):
                datos[i]= datos[i].split(":")[1]
            id_, entidad, importe, estado = datos
            id_=id_.replace("/","_")
            id_=id_.replace(" ","")
            resultados = [ruta for ruta in Path(BASE_DIR_REMOTE).rglob(id_) if ruta.is_dir()]
            if not resultados:
                dict_info=extraer_info(entry, claves)  

                list_info_entries.append(dict_info)    
                
                folder_path = generador_de_ruta(dict_info, base_dir=BASE_DIR_REMOTE)
                save_json(dict_info, folder_path)
                guardar_documentos(dict_info, folder_path)

        # IMPRESIÓN
        print(f"[{i}] {titulo}")
        if enlace:  print(f"    Detalle: {enlace}")
        if autor:   print(f"    Autor: {autor}")
        if summary: print(f"    Resumen: {summary}")
        if updated: print(f"    Updated: {updated}")


def guardar_documentos(data, base_path):
    """
    Descarga y guarda documentos en carpetas remotas.
    
    Args:
        data: Diccionario con la información extraída
        base_path: Ruta base donde guardar (puede ser remota)
    """
    subcarpetas_importantes = ['LegalDocumentReference', 'TechnicalDocumentReference', "AdditionalDocumentReference"]
    
    try:
        os.makedirs(base_path, exist_ok=True)
        print(f"📁 Directorio base creado/verificado: {base_path}")
    except Exception as e:
        print(f"⚠️ Error al crear directorio base {base_path}: {e}")
        return

    for key, items in data.items():
        # Detectar si se topa con una lista, sino ignorar
        if key in subcarpetas_importantes:
            if not isinstance(items, list):
                continue

            folder_path = os.path.join(base_path, key)
            
            try:
                os.makedirs(folder_path, exist_ok=True)
                print(f"📁 Subcarpeta creada: {folder_path}")
            except Exception as e:
                print(f"⚠️ Error al crear subcarpeta {folder_path}: {e}")
                continue

            # Buscar dentro de las claves las listas anidadas con la info
            for grupo in items:
                if not isinstance(grupo, list):
                    continue

                # Buscamos el ID (nombre del archivo)
                nombre = None
                url = None

                for elemento in grupo:
                    if isinstance(elemento, dict):
                        if "ID" in elemento:
                            nombre = elemento["ID"]
                        elif "Attachment" in elemento:
                            try:
                                url = elemento["Attachment"][0]["ExternalReference"][0]["URI"]
                            except (KeyError, IndexError, TypeError):
                                pass

                if nombre and url:
                    try:
                        # Descarga del archivo
                        print(f"⬇️ Descargando: {nombre} desde {url}")
                        resp = requests.get(url, timeout=30)
                        resp.raise_for_status()

                        file_path = os.path.join(folder_path, nombre)
                        
                        with open(file_path, "wb") as f:
                            f.write(resp.content)

                        print(f"✅ Guardado: {file_path}")

                    except requests.exceptions.RequestException as e:
                        print(f"⚠️ Error de descarga para {nombre}: {e}")
                    except IOError as e:
                        print(f"⚠️ Error al escribir archivo {nombre} en {folder_path}: {e}")
                    except Exception as e:
                        print(f"⚠️ Error inesperado con {nombre}: {e}")


def generador_de_ruta(info, base_dir=BASE_DIR_REMOTE):
    """
    Genera la ruta completa para guardar los documentos.
    Ahora usa base_dir remota por defecto.
    """
    data = info["ProcurementProject"][0]
    name = next((d["Name"] for d in data if "Name" in d), None)
    
    country_expr = parse('$..RealizedLocation[*].CountrySubentity')
    city_res = [match.value for match in country_expr.find(data)]
    
    data_01 = info["ContractFolderStatus"][0]
    entidades_expr = parse('$..ParentLocatedParty[*].PartyName[*].Name')
    entidades_res = [match.value for match in entidades_expr.find(data_01)]
    
    ID_expr = parse('$..ContractFolderID')
    ID_res = [match.value for match in ID_expr.find(data_01)]
    
    print("-----" * 100)
    print("Entidades", entidades_res)
    
    try:
        jerarquia_path = entidades_res[-2]
        sub_jerarquia_path = entidades_res[-3]

        name = ID_res[0]
        name = name[:20].replace(' ','')
        
        title_clean = re.sub(r'[\\/*?:"<>|]', "_", name or "Sin_Titulo")
        folder_path = os.path.join(base_dir, jerarquia_path, sub_jerarquia_path, title_clean)
        
        print(f"Ruta generada: {folder_path}")

        return folder_path
    except Exception as e:
        print("ERROR", e)
        print(entidades_res)
    


def actualizador_de_estados(summary, base_dir=BASE_DIR_REMOTE):
    """
    Actualiza estados de licitaciones eliminando carpetas.
    Ahora trabaja con la ruta remota.
    """
    datos = summary.split(";")
    for i in range(len(datos)):
        datos[i] = datos[i].split(":")[1]
    
    id_, entidad, importe, estado = datos
    id_ = id_.replace("/", "_")
    id_ = id_.replace(" ", "")
    
    resultados = [ruta for ruta in Path(base_dir).rglob(id_) if ruta.is_dir()]
    
    if resultados:
        for r in resultados:
            try:
                print(f"🗑️ Licitación {id_} actualizada, eliminando: {r}")
                shutil.rmtree(r)
                print(f"✅ Eliminada correctamente: {r}")
            except Exception as e:
                print(f"⚠️ Error al eliminar {r}: {e}")


# Configuración de feeds
feed_base = "https://contrataciondelsectorpublico.gob.es/sindicacion/sindicacion_643/"

with open("salida_noviembre_11_05.txt", "w", encoding="utf-8") as f:
    with redirect_stdout(f):
        for fin_feed in zip_data.namelist():
            print(fin_feed)
            FEED = feed_base + fin_feed
            main(FEED)