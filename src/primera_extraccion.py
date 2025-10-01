import requests, pandas as pd
import requests
from bs4 import BeautifulSoup

from pathlib import Path
import fitz  # pip install pymupdf
import pprint

from datetime import date, timedelta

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
            with open(".\docs\salida.txt", "w", encoding="utf-8") as f:
                for registro in data_JSON:
                    f.write("-" * 100 + "\n")
                    f.write(str(registro) + "\n")
            # for registro in data_JSON:
            #     print('-'*100)
            #     print(registro)
        except Exception as e:
            print(f"Error, Muy probablemente sea Domingo {mes_formato} {dia_formateado}")


acceder_BOE(date(2025,9,29),date.today())
