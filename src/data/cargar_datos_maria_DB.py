import mariadb
from datetime import datetime, date
import os
import pandas as pd
import statistics

# Detalles de la conexión
db_config = {
    'user': 'BI',
    'password': 'masterkey',
    'host': '192.168.49.79',
    'database': 'bbddlicitaciones',
    'port': 3307 
}

# Establecer la conexión
conn = mariadb.connect(**db_config)

# Crear un cursor para ejecutar consultas
cursor = conn.cursor()

# Probar escritura y lectura
query = "SELECT * FROM pliegos"
query2 = """
        INSERT INTO pliegos (
            ID, ENTIDAD, IMPORTE, ESTADO, NOMBRE, FECHA_ACTUALIZACION, FECHA_LIMITE
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
    """

valores = (
        "PLG-001",                   # ID
        "Ministerio de Salud",       # ENTIDAD
        125000.50,                   # IMPORTE
        "ABIERTO",                   # ESTADO
        "Compra de insumos médicos", # NOMBRE
        datetime.now(),              # FECHA_ACTUALIZACION
        date(2025, 11, 30)           # FECHA_LIMITE
    )


cursor = conn.cursor()
cursor.execute("SELECT * FROM pliegos")
results = cursor.fetchall()   

for result in results:
    print(result)

cursor.execute("SHOW TABLES")
tablas = cursor.fetchall()

for tabla in tablas:
    print(tabla)

def verificacion_tipo_datos(n_tabla):
    conn = connect_db()
    tabla =n_tabla
    query = f"""
    SELECT COLUMN_NAME, COLUMN_TYPE
    FROM INFORMATION_SCHEMA.COLUMNS
    WHERE TABLE_SCHEMA = DATABASE()
    AND TABLE_NAME = '{tabla}';
    """

    cursor = conn.cursor()
    cursor.execute(query)

    # --- Imprimir resultados ---
    for columna, tipo in cursor.fetchall():
        print(f"{columna:<30} {tipo}")
    cursor.close()
    conn.close()


# cursor.execute("SELECT DATABASE(), @@hostname;")
# print(cursor.fetchall())


def connect_db():
    conn = mariadb.connect(**db_config)
    return conn

def cargar_datos(n_table, valores_tabla_df):
    conn = connect_db()
    valores = (
        "PLG-001",                   # ID
        "Ministerio de Salud",       # ENTIDAD
        125000.50,                   # IMPORTE
        "ABIERTO",                   # ESTADO
        "Compra de insumos médicos", # NOMBRE
        datetime.now(),              # FECHA_ACTUALIZACION
        date(2025, 11, 30)           # FECHA_LIMITE
    )
    filas = valores_tabla_df.values.tolist()
    # print(filas)
    valores_list = []
    largos=[]
    for fila in filas:
        # print(fila[5])
        # largos.append(len(fila[5]))

        # --- ID y ENTIDAD ---
        id_ = fila[0].strip() or None
        entidad = fila[1].strip() or None

        # --- IMPORTE ---
        try:
            importe = float(fila[3].split()[0]) if fila[3] else None
        except Exception:
            importe = None

        # --- ESTADO y NOMBRE ---
        estado = fila[4].strip() or None
        nombre = fila[5].strip() or None

        # --- FECHA_ACTUALIZACION ---
        try:
            fecha_actualizacion = (
                datetime.fromisoformat(fila[6])
                if fila[6]
                else datetime(2000, 1, 1)
            )
        except Exception:
            fecha_actualizacion = datetime(2000, 1, 1)

        # --- FECHA_LIMITE ---
        try:
            fecha_limite = (
                datetime.strptime(fila[7], "%Y-%m-%d").date()
                if fila[7]
                else date(2000, 1, 1)
            )
        except Exception:
            fecha_limite = None

         # --- Tupla final ---
        valor_tuple = (
            id_,
            entidad,
            importe,
            estado,
            nombre,
            fecha_actualizacion,
            fecha_limite,
        )

        valores_list.append(valor_tuple)
    print('Media de Longitud de nombre',statistics.mean(largos))
    query = """
    INSERT INTO pliegos
    (ID, ENTIDAD, IMPORTE, ESTADO, NOMBRE, FECHA_ACTUALIZACION, FECHA_LIMITE) 
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    """

    cursor = conn.cursor()
    cursor.executemany(query, valores_list)
    conn.commit()

    print(cursor.rowcount, "registros insertados.")
    cursor.close()
    conn.close()

def limpiar_espacios_tabla(conn, tabla):
    """
    Limpia espacios al inicio y final de todos los campos de texto
    en los registros existentes de la tabla.
    """
    conn = connect_db()
    query = f"""
    UPDATE {tabla}
    SET ENTIDAD = TRIM(ENTIDAD),
        ESTADO = TRIM(ESTADO),
        NOMBRE = TRIM(NOMBRE)
    WHERE ENTIDAD != TRIM(ENTIDAD)
       OR ESTADO != TRIM(ESTADO)
       OR NOMBRE != TRIM(NOMBRE);
    """
    
    cursor = conn.cursor()
    cursor.execute(query)
    filas_actualizadas = cursor.rowcount
    conn.commit()
    cursor.close()
    
    print(f"✅ {filas_actualizadas} registros limpiados correctamente.")
    return filas_actualizadas

# Uso:
# limpiar_espacios_tabla(conn, 'pliegos')


    # print(filas)
base_path = r"src\data"
db_general=pd.read_parquet(os.path.join(base_path, "Pliegos_general.parquet"), engine="pyarrow")
print(db_general.columns)
db_criterios=pd.read_parquet(os.path.join(base_path, "Criterios_general.parquet"), engine="pyarrow")
db_requisitos=pd.read_parquet(os.path.join(base_path, "Requisitos_general.parquet"), engine="pyarrow")
db_documentacion=pd.read_parquet(os.path.join(base_path, "Documentacion_general.parquet"), engine="pyarrow")

verificacion_tipo_datos("pliegos")
print("=============== Criterios ====================")
verificacion_tipo_datos("crit_pliegos")
print(db_criterios.columns)
print("=============== Requisitos ====================")
verificacion_tipo_datos("req_pliegos")
print(db_requisitos.columns)
print("=============== Documentación ====================")
verificacion_tipo_datos("doc_pliegos")
print(db_documentacion.columns)
# cargar_datos("pliegos",db_general)