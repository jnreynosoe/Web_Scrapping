import requests, pandas as pd
import requests
from bs4 import BeautifulSoup

from pathlib import Path
import fitz  # pip install pymupdf
import pprint

from lxml import etree

from datetime import date, timedelta

import traceback
import re

URL_SUMARIO="https://www.boe.es/datosabiertos/api/boe/sumario/"

def acceder_BOE(fecha_inicio, fecha_final):
    """
    En esta funcion se accedera a los datos del BOE en un rango de tiempo.
    
    Params:
        - fecha_inicio: Tipo date, (aaaa, mm, dd)
        - fecha_final: Tipo date, (aaaa, mm, dd)

    return:
        - Links de los pdfs
    """
    
    delta = fecha_final-fecha_inicio
    publicaciones_licitaciones = []

    for i in range(delta.days +1):
        dia =fecha_inicio+timedelta(days=i)
        if dia.month/10<1:
            mes_formato =f'0{dia.month}'
        else:
            mes_formato = dia.month
        if dia.day/10<1:
            dia_formato =f'0{dia.day}'
        else:
            dia_formato=dia.day
        dia_formateado = f"{dia.year}{mes_formato}{dia_formato}"

        print(dia, dia_formateado)
        url = URL_SUMARIO+dia_formateado

        
        try:
            r = requests.get(url, headers={"Accept": "application/json"}, timeout=30)
            r.raise_for_status()
            # print(r.json())
            data = r.json()
            # print(data["data"])
            urls_BOE=[]
            data_JSON = data["data"].get("sumario").get("diario")[0].get("seccion")
            # for data, cont in data_JSON.items():
            #     print(data,cont)
            # with open(".\docs\salida_BOE.txt", "w", encoding="utf-8") as f:
            #     for registro in data_JSON:
            #         f.write("-" * 100 + "\n")
            #         f.write(str(registro) + "\n")
            for registro in data_JSON:
                if "CONTRATACIÓN DEL SECTOR PÚBLICO" in registro['nombre'].upper():
                    for dep in registro["departamento"]:
                        for item in dep['item']:
                            if isinstance(item,dict):
                                url_xml = item['url_xml']
                                response = requests.get(url_xml)
                                response.encoding = "utf-8"  # Asegura la codificación correcta
                                xml_content = response.text
                                link_pliego = buscar_enlace_pliegos(xml_content)
                                if link_pliego!= None:
                                    item['link_pliego']=link_pliego
                                    item['nombre_departamento']=dep['nombre']
                                    publicaciones_licitaciones.append(item)
            
        except Exception as e:
            print(f"Error, Muy probablemente sea Domingo {mes_formato} {dia_formateado} --------------------- {e}")
            traceback.print_exc()
        
    print("Publicaciones validas con modificaciones")
    pprint.pprint(publicaciones_licitaciones)
    return publicaciones_licitaciones

from bs4 import BeautifulSoup
def acceder_HTML(listas_licitaciones):
    # for publicacion in listas_licitaciones:
        
    html = listas_licitaciones[0]
    soup = BeautifulSoup(html, "html.parser")

    link_xml = None

    # Iterar por cada fila (<tr>)
    for fila in soup.find_all("tr"):
        tipo = fila.find("td", class_="tipoDocumento")
        if tipo and "Anuncio de Licitación" in tipo.get_text(strip=True):
            # Buscar el enlace <a> cuyo texto sea exactamente 'Xml'
            enlace_xml = fila.find("a", string=lambda s: s and "Xml" in s)
            if enlace_xml:
                link_xml = enlace_xml.get("href")
                break  # detenemos al encontrar el que nos interesa

    if link_xml:
        print("✅ Enlace al XML de Anuncio de Licitación:")
        print(link_xml)
    else:
        print("⚠️ No se encontró el XML de Anuncio de Licitación.")

# str="Acceso libre, directo, completo y gratuito a los pliegos de la contratación, en"

def buscar_enlace_pliegos(xml_content):
    # Parsear el XML
    parser = etree.XMLParser(recover=True)
    root = etree.fromstring(xml_content.encode('utf-8'), parser=parser)

    # Buscar nodos <dd> que contengan el texto buscado
    dd_elements = root.xpath("//dd[contains(., 'Acceso libre, directo, completo y gratuito a los pliegos de la contratación')]")

    for dd in dd_elements:
        texto = " ".join(dd.itertext()).strip()
        # Buscar la URL dentro del texto
        match = re.search(r"https?://\S+", texto)
        if match:
            return match.group(0)

    # Si no se encontró nada, devolvemos None
    return None

def buscador_XML(nodo, str_buscar):
    """
    Busca de forma recursiva si existe un texto que contenga `str_buscar`
    dentro del árbol XML.
    """
    # Normalizamos el texto buscado (minúsculas)
    str_buscar = str_buscar.lower()
    
    text = nodo.text.strip() if nodo.text else None
    # print('TEXTO',text)

    # Si el nodo tiene texto, lo comparamos
    if text and str_buscar in text.lower():
        # print(f"Encontrado en etiqueta <{etree.QName(nodo).localname}>: {nodo.text.strip()}")
        # for dd in dd_elements:
        # texto = " ".join(dd.itertext()).strip()
        # Buscar la URL dentro del texto
        match = re.search(r"https?://\S+", text)
        if match:
            return match.group(0)
        return True

    # Recorremos los hijos
    for hijo in nodo:
        if buscador_XML(hijo, str_buscar):  # Si lo encuentra en un hijo, corta
            return True

    return False

def mostrar_elementos(nodo, sangria=1,extra=''):
    tag = etree.QName(nodo).localname
    text = nodo.text.strip() if nodo.text else None
    print(f"{'  '*sangria} {extra}{tag} TEXTO:{text}")
    return tag,text

def recorrido_iterado(nodo, sangria=0):
    mostrar_elementos(nodo,sangria)
    for elemento in nodo:
        sangria+=1
        if len(elemento)>0:
            recorrido_iterado(elemento,sangria)
        else:
            mostrar_elementos(elemento,sangria)
    

acceder_BOE(date(2025,10,1),date.today())
