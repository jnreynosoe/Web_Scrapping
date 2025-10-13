# pcsp_demo_localname.py
from auxiliar_pandas import extraccion_data_relevante

import requests
from lxml import etree
from html import unescape
import sys
from contextlib import redirect_stdout

import os
import json
import re
from urllib.parse import urlparse, unquote

import pprint

#Por medio de este link se obtienen las licitaciones mas actuales.
FEED = "https://contrataciondelsectorpublico.gob.es/sindicacion/sindicacion_643/licitacionesPerfilesContratanteCompleto3.atom"
parser = etree.XMLParser(recover=True)

NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "cac": "urn:dgpe:names:draft:codice:schema:xsd:CommonAggregateComponents-2",
    "cbc": "urn:dgpe:names:draft:codice:schema:xsd:CommonBasicComponents-2",
    "place": "urn:dgpe:names:draft:codice-place-ext:schema:xsd:CommonAggregateComponents-2",
}

def mostrar_elementos(nodo, sangria=1,extra=''):
    tag = etree.QName(nodo).localname
    text = nodo.text.strip() if nodo.text else None
    # print(f"{'  '*sangria} {extra}{tag} TEXTO:{text}")
    return tag,text

def get_codice_root_from_entry(entry):
    """
    Devuelve (codice_root, how, extra_info) siendo 'codice_root' un elemento XML.
    No dependemos de namespaces: parseamos hijo, texto escapado o recurso enlazado.
    """
    # 1) XML como hijo directo de atom:content
    nodes = entry.xpath("atom:content/*", namespaces={"atom": "http://www.w3.org/2005/Atom"})
    if nodes:
        return nodes[0], "content_child", ""

    # 2) XML como texto (posiblemente HTML-escapado) en atom:content
    ctext = entry.xpath("string(atom:content)", namespaces={"atom": "http://www.w3.org/2005/Atom"}).strip()
    if ctext:
        sample = unescape(ctext).strip()
        if sample.startswith("<") and "</" in sample:
            try:
                return etree.fromstring(sample.encode("utf-8"), parser=parser), "content_text", f"len={len(sample)}"
            except Exception as e:
                return None, "content_text_parse_error", str(e)

    # 3) Último recurso: seguir el link
    href = entry.xpath("string(atom:link/@href)", namespaces={"atom": "http://www.w3.org/2005/Atom"})
    if href:
        resp = requests.get(href, timeout=60, allow_redirects=True)
        resp.raise_for_status()
        try:
            return etree.fromstring(resp.content, parser=parser), f"fetched_via_link({resp.headers.get('Content-Type','')})", href
        except Exception as e:
            return None, f"link_not_xml({resp.headers.get('Content-Type','')})", f"{href} | {e}"

    return None, "not_found", ""

def text_l(el, path):
    """string() con local-name(): devuelve texto o '' si no hay."""
    return el.xpath(f"string({path})").strip()

def main(max_items=50):
    # Descarga feed
    r = requests.get(FEED, timeout=60)
    r.raise_for_status()
    root = etree.fromstring(r.content, parser=parser)

    entries = root.xpath("//atom:entry", namespaces={"atom": "http://www.w3.org/2005/Atom"})
    print(f"Entradas encontradas en el feed: {len(entries)}\n")

    list_info_entries = []

    for i, entry in enumerate(entries[:max_items], start=1):
        # Metadatos ATOM
        titulo  = entry.xpath("string(atom:title)",  namespaces={"atom": "http://www.w3.org/2005/Atom"}).strip()
        summary = entry.xpath("string(atom:summary)",namespaces={"atom": "http://www.w3.org/2005/Atom"}).strip()
        enlace  = entry.xpath("string(atom:link/@href)",namespaces={"atom": "http://www.w3.org/2005/Atom"})
        updated = entry.xpath("string(atom:updated)",namespaces={"atom": "http://www.w3.org/2005/Atom"})
        autor   = entry.xpath("string(atom:author/atom:name)",namespaces={"atom": "http://www.w3.org/2005/Atom"}).strip()
        print('-'*100)
        tenderer_qualification = entry.xpath("string(atom:TenderingTerms/atom:TendererQualificationRequest/atom:TechnicalEvaluationCriteria/atom:Description/text())",namespaces={"atom": "http://www.w3.org/2005/Atom"}).strip()
        print("tenderer",tenderer_qualification)
        print('-'*100)
        # mostrar_elementos(entry,1)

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
    

        if "ESTADO: RES" in summary.upper() or "ESTADO: ADJ" in summary.upper():
            print("LICITACION RESUELTA")
        else:      
            dict_info=extraer_info(entry, claves)  
            list_info_entries.append(dict_info)    

            
            folder_path = save_json(dict_info)
            guardar_documentos(dict_info,folder_path)

            # for nod in entry:
            #     if len(nod)>0:
            #         mostrar_elementos(nod, 2, '\033[1m')
            #         for no in nod:
            #             if len(no)>0:
            #                 mostrar_elementos(no, 3, '\033[1m')
            #                 for n in no:
            #                     if len(n)>0:
            #                         mostrar_elementos(n, 4, '\033[1m')
            #                         for on in n:
            #                             if len(on)>0:
            #                                 mostrar_elementos(on, 5, '\033[1m')
            #                                 for don in on:
            #                                     if len(don)>0:
            #                                         mostrar_elementos(don, 6, '\033[1m')
            #                                     else:
            #                                         mostrar_elementos(don, 6 )
            #                             else:
            #                                 mostrar_elementos(on, 5 )
            #                     else:
            #                         mostrar_elementos(n, 4 )
                                    
            #             else:
            #                 mostrar_elementos(no, 3 )
            #     else:
            #         mostrar_elementos(nod, 2,'')

        # CODICE robusto
        nodo, how, extra = get_codice_root_from_entry(entry)

        expediente = organo = objeto = cpv = pbl_sin = pbl_con = ""
        docs = []

        if nodo is not None:
            # ====== EXTRACCIÓN SIN NAMESPACES (local-name()) ======
            expediente = text_l(nodo, ".//*[local-name()='ContractFolderID']")
            organo     = text_l(nodo, ".//*[local-name()='ContractingParty']//*[local-name()='PartyName']/*[local-name()='Name']")
            objeto     = text_l(nodo, ".//*[local-name()='ProcurementProject']/*[local-name()='Name']")
            if not objeto:
                objeto = titulo
            cpv       = text_l(nodo, ".//*[local-name()='ProcurementProject']//*[local-name()='RequiredCommodityClassification']/*[local-name()='ItemClassificationCode']")
            pbl_sin   = text_l(nodo, ".//*[local-name()='ProcurementProject']//*[local-name()='BudgetAmount']/*[local-name()='TotalAmount']")
            pbl_con   = text_l(nodo, ".//*[local-name()='ProcurementProject']//*[local-name()='BudgetAmount']/*[local-name()='TaxExclusiveAmount']")
            
            

            # Documentos: ID + URI (ignorando namespaces)
            for adr in nodo.xpath(".//*[local-name()='AdditionalDocumentReference']"):
                # print(adr)
                # mostrar_elementos(adr,3)
                doc_id = text_l(adr, ".//*[local-name()='ID']")
                uri    = text_l(adr, ".//*[local-name()='Attachment']/*[local-name()='ExternalReference']/*[local-name()='URI']")
                if not uri:
                    # fallback por si aparece sin <Attachment>
                    uri = text_l(adr, ".//*[local-name()='ExternalReference']/*[local-name()='URI']")
                if doc_id or uri:
                    docs.append({"id": doc_id, "uri": uri})

        # ====== IMPRESIÓN ======
        print(f"[{i}] {objeto or titulo}")
        if enlace:  print(f"    Detalle: {enlace}")
        if autor:   print(f"    Autor: {autor}")
        if summary: print(f"    Resumen: {summary}")
        if updated: print(f"    Updated: {updated}")
        if expediente: print(f"    Expediente: {expediente}")
        if organo:     print(f"    Órgano: {organo}")
        if cpv:        print(f"    CPV: {cpv}")
        if pbl_sin or pbl_con:
            print(f"    PBL (sin imp.): {pbl_sin or '-'} | (con imp.): {pbl_con or '-'}")
        if nodo is None:
            print(f"    [Aviso] No se pudo obtener XML CODICE (how={how}, extra={extra})")
        if docs:
            print("    Documentos:")
            for j, d in enumerate(docs, start=1):
                id_txt = f"ID='{d['id']}' " if d['id'] else ""
                print(f"      - {id_txt}URI={d['uri']}")

        pprint.pprint(list_info_entries)
        # print()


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


def save_json(info, base_dir="Pliegos"):
    data = info["ProcurementProject"][0]  # accede a la lista interna
    name = next((d["Name"] for d in data if "Name" in d), None)
    name = name[:20]
    title_clean = re.sub(r'[\\/*?:"<>|]', "_", name or "Sin_Titulo")
    folder_path = os.path.join(base_dir, title_clean)
    os.makedirs(folder_path, exist_ok=True)

    # Guardar JSON con la info
    extraccion_data_relevante(info)
    json_path = os.path.join(folder_path, "info.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(info, f, ensure_ascii=False, indent=4)

    return folder_path


## MÉTODO PARA DESCARGAR DOCUMENTOS EXTERNOS
def guardar_documentos(data, base_path="docs"):
    subcarpetas_importantes = ['LegalDocumentReference', 'TechnicalDocumentReference', "AdditionalDocumentReference"]
    os.makedirs(base_path, exist_ok=True)

    for key, items in data.items():
        # Detectar si se topa con una lista. sino, ignorar
        if key in subcarpetas_importantes:
            if not isinstance(items, list):
                continue

            folder_path = os.path.join(base_path, key)
            os.makedirs(folder_path, exist_ok=True)

            #Buscar dentro de las claves las listas anidadas con la info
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
                        resp = requests.get(url)
                        resp.raise_for_status()

                        file_path = os.path.join(folder_path, nombre)
                        with open(file_path, "wb") as f:
                            f.write(resp.content)

                        print(f"✅ Guardado: {file_path}")

                    except Exception as e:
                        print(f"⚠️ Error con {nombre}: {e}")



if __name__ == "__main__":
    # with open("salida.txt", "w", encoding="utf-8") as f:
    #     with redirect_stdout(f):
            main(max_items=10)