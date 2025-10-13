import pandas as pd

def extraccion_data_relevante(json):
    ## Summary
    datos = json['summary'][0].split(";")

    ##Updated
    updated = json["updated"][0]

    for i in range(len(datos)):
        datos[i]= datos[i].split(":")[1]

    id, entidad, importe, estado = datos

    ## TenderSubmissionDeadlinePeriod
    # fecha_limite = json["TenderSubmissionDeadlinePeriod"][0][0]["EndDate"]
    data=json["TenderSubmissionDeadlinePeriod"][0]
    fecha_limite= next((d["EndDate"] for d in data if "EndDate" in d), None)

    ## ProcurementProject
    data = json["ProcurementProject"][0]  # accede a la lista interna
    name = next((d["Name"] for d in data if "Name" in d), None)
    # extraer_datos_summary(info_summary)

    
    print(f'ID: {id}, Entidad: {entidad}, Importe: {importe}. Estado: {estado}, Nombre: {name}, Fecha Actualizacion: {updated}, Fecha Limite: {fecha_limite}')
