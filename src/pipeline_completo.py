import logging
from datetime import datetime
import os
import traceback

# === Importaciones de tus módulos ===
import extraccion_openPCSP as extractor
import auxiliar_pandas as database
# import analyzer  # si lo tienes
extractor.main(50)
# === SendGrid ===
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

# === CONFIGURACIÓN GENERAL ===
LOG_DIR = "data/reports"
os.makedirs(LOG_DIR, exist_ok=True)

log_filename = os.path.join(LOG_DIR, f"pipeline_{datetime.now():%Y-%m-%d}.log")

logging.basicConfig(
    filename=log_filename,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

# === CONFIGURA TU ENVÍO DE CORREOS (SendGrid) ===
SENDGRID_API_KEY = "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"   # ⚠️ pon aquí tu API Key real
REMITENTE = "pipeline@enetic.es"
DESTINATARIO = "jnreynoso@enetic.es"


def enviar_notificacion(asunto: str, mensaje: str):
    """Envía correo usando SendGrid."""
    try:
        message = Mail(
            from_email=REMITENTE,
            to_emails=DESTINATARIO,
            subject=asunto,
            plain_text_content=mensaje,
        )

        sg = SendGridAPIClient(SENDGRID_API_KEY)
        sg.send(message)

        logging.info("Correo de notificación enviado correctamente vía SendGrid.")
    except Exception as e:
        logging.error(f"Error al enviar notificación: {e}")


def ejecutar_pipeline():
    """Ejecuta todas las fases del pipeline y notifica el resultado."""
    inicio = datetime.now()
    logging.info("=== Inicio del proceso diario ===")

    try:
        # === 1️⃣ Descarga de pliegos ===
        logging.info("1️⃣ Descargando pliegos desde el feed...")
        extractor.main(max_items=50)
        logging.info("Feed descargado correctamente.")

        # === 2️⃣ Construcción / actualización de base de datos ===
        logging.info("2️⃣ Construyendo/actualizando base de datos...")
        df_general, df_tendering, df_awarding = database.unificar_pliegos_en_df("Pliegos")
        logging.info("Base de datos actualizada correctamente.")

        # === 3️⃣ (Opcional) Análisis de PDFs ===
        # logging.info("3️⃣ Analizando PDFs descargados...")
        # analyzer.analizar_todos_pdfs()
        # logging.info("Análisis completado con éxito.")

        duracion = datetime.now() - inicio
        mensaje = (
            f"✅ Pipeline completado correctamente.\n"
            f"Duración total: {duracion}\n"
            f"Log: {log_filename}"
        )

        enviar_notificacion("✅ Pipeline completado", mensaje)
        logging.info("Proceso finalizado sin errores.")

    except Exception as e:
        error_msg = traceback.format_exc()
        logging.error(f"❌ Error en el pipeline: {e}")
        logging.error(error_msg)

        mensaje = (
            f"❌ Error en el pipeline:\n\n{e}\n\n"
            f"Detalles:\n{error_msg}\n\nLog: {log_filename}"
        )

        enviar_notificacion("❌ Error en el pipeline", mensaje)
        logging.info("Notificación de error enviada.")


if __name__ == "__main__":
    ejecutar_pipeline()
