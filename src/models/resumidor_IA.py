import fitz  # PyMuPDF
import re
import json
from sentence_transformers import SentenceTransformer, util
import torch
from rapidfuzz import fuzz

import io
import requests

def extract_text_from_pdf(path_or_url):
    """
    Extrae texto de un PDF, desde una ruta local o una URL.
    """
    try:
        # Detectar si es URL
        if path_or_url.startswith("http://") or path_or_url.startswith("https://"):
            print(f"Descargando PDF desde URL: {path_or_url}")
            response = requests.get(path_or_url, timeout=20)
            response.raise_for_status()
            pdf_bytes = io.BytesIO(response.content)
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        else:
            print(f"Abrir PDF local: {path_or_url}")
            doc = fitz.open(path_or_url)

        text = ""
        for page in doc:
            text += page.get_text("text") + "\n"

        text = re.sub(r"\s+", " ", text)
        return text.strip()

    except Exception as e:
        print(f"⚠️ Error leyendo PDF ({path_or_url}): {e}")
        return ""


# ==========================================
# 2️⃣  FUNCIÓN DE BÚSQUEDA SEMÁNTICA
# ==========================================
def find_semantic_snippet(text, query, model, window=250):
    """
    Busca el fragmento más relevante dentro del texto
    según una consulta semántica.
    """
    sentences = re.split(r"(?<=[\.\n])\s+", text)
    embeddings = model.encode(sentences, convert_to_tensor=True)
    query_emb = model.encode(query, convert_to_tensor=True)
    cos_scores = util.cos_sim(query_emb, embeddings)[0]
    best_idx = torch.argmax(cos_scores).item()
    snippet = " ".join(sentences[max(0, best_idx - 1): best_idx + 2])
    return snippet.strip()


# ==========================================
# 3️⃣  FUNCIÓN DE BÚSQUEDA HEURÍSTICA (REGEX + FUZZY)
# ==========================================
def search_value(patterns, text):
    for pat in patterns:
        m = re.search(pat, text, flags=re.I)
        if m:
            return m.group(1).strip() if m.groups() else m.group(0).strip()
    return None


# ==========================================
# 4️⃣  EXTRACCIÓN DE PRESUPUESTOS
# ==========================================
def extract_presupuesto(text):
    """Extracción robusta de presupuesto con contexto"""
    patterns = [
        r"presupuesto\s+(?:base\s+)?(?:de\s+)?licitación[:\s]+(\d{1,3}(?:\.\d{3})*(?:,\d{2})?)\s*€",
        r"valor\s+estimado[:\s]+(\d{1,3}(?:\.\d{3})*(?:,\d{2})?)\s*€",
        r"importe\s+(?:total|máximo)[:\s]+(\d{1,3}(?:\.\d{3})*(?:,\d{2})?)\s*€",
        r"(?:€|EUR)\s*(\d{1,3}(?:\.\d{3})*(?:,\d{2})?)"
    ]
    
    for pat in patterns:
        matches = re.finditer(pat, text, re.I)
        # Devolver el valor más alto encontrado (suele ser el correcto)
        valores = []
        for m in matches:
            val_str = m.group(1).replace('.', '').replace(',', '.')
            try:
                valores.append(float(val_str))
            except:
                continue
        if valores:
            return f"{max(valores):,.2f} €".replace(',', 'X').replace('.', ',').replace('X', '.')
    
    return None

# ==========================================
# 4️⃣  PIPELINE PRINCIPAL DE ANÁLISIS
# ==========================================
def analizar_pliego(path_pdf):
    # Extraer texto
    print(path_pdf)

    text = extract_text_from_pdf(path_pdf)
    # text = extract_text_from_pdf()

    # Cargar modelo semántico
    # model = SentenceTransformer("all-MiniLM-L6-v2")
    model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

    # --- OBJETO DEL CONTRATO ---
    objeto = find_semantic_snippet(text, "objeto del contrato", model)

    # --- PRESUPUESTO ---
    presupuesto = search_value([
        r"presupuesto.*?([\d\.,]+\s*(€|euros))",
        r"importe\s+total.*?([\d\.,]+\s*(€|euros))",
        r"valor\s+estimado.*?([\d\.,]+\s*(€|euros))"
    ], text)

    # --- DURACIÓN / PLAZO ---
    duracion = search_value([
        r"(?:duración|plazo).{0,50}?(\d+\s*(años|meses|días))"
    ], text)

    presupuesto_mejorado = extract_presupuesto(text)

    # --- CRITERIOS DE ADJUDICACIÓN ---
    criterios = find_semantic_snippet(text, "criterios de adjudicación", model)

    # --- REQUISITOS DEL LICITADOR ---
    requisitos = find_semantic_snippet(text, "requisitos del licitador", model)

    # --- CRITERIOS DE VALORACIÓN ---
    valoracion = find_semantic_snippet(text, "criterios de valoración", model)

    # --- BUSCAR CERTIFICACIONES / ISO ---
    palabras_cert = ["certificación", "ISO", "ENS", "LINCE", "acreditación"]
    certificaciones = []
    for p in palabras_cert:
        if fuzz.partial_ratio(p.lower(), text.lower()) > 80:
            frag = find_semantic_snippet(text, p, model)
            certificaciones.append(frag)

    # --- CONSTRUCCIÓN DEL RESULTADO JSON ---
    data = {
        "contrato": {
            "objeto": objeto,
            "duracion": duracion,
            "presupuesto_estimado": presupuesto,
        },
        "criterios": {
            "criterios_adjudicacion": criterios,
            "criterios_valoracion": valoracion,
        },
        "requisitos": {
            "requisitos_licitador": requisitos,
            "certificaciones_detectadas": certificaciones,
        },
        'presupuesto_procesado': presupuesto_mejorado,
    }

    return data


# ==========================================
# 5️⃣  RESUMEN AUTOMÁTICO CON MODELO LOCAL
# ==========================================
def resumir_texto(text, model="deepseek:14b"):
    """
    Llama a un modelo local (por ejemplo DeepSeek o Groq)
    usando Ollama o HuggingFace. 
    Aquí se deja preparado para DeepSeek en Ollama.
    """
    try:
        import subprocess, json
        # Correccion sobre el Prompt
        prompt = (
            f"Resume el siguiente texto en español, extrayendo los puntos más relevantes, "
            f"ignora los textos que tengan muchas lineas bajas, ya que estos son documentos para rellenar:\n\n"
            f"{text[:4000]}"
        )
        cmd = ["ollama", "run", model, "--json"]
        proc = subprocess.run(cmd, input=prompt.encode("utf-8"), capture_output=True)
        out = proc.stdout.decode("utf-8")
        # algunos modelos devuelven JSON, otros texto plano
        try:
            response = json.loads(out)
            resumen = response.get("response", out)
        except Exception:
            resumen = out
        return resumen.strip()
    except Exception as e:
        return f"[No se pudo resumir automáticamente: {e}]"


# ==========================================
# 6️⃣  EJECUCIÓN PRINCIPAL
# ==========================================
if __name__ == "__main__":
    path = "Pliegos\ENTIDADES LOCALES\Comunidad Valenciana\112_2025\TechnicalDocumentReference\PPT.pdf"  # 🔧 coloca aquí tu archivo
    url_pdf = "https://contrataciondelestado.es/FileSystem/servlet/GetDocumentByIdServlet?DocumentIdParam=m9t1F73gX22ok0N70SbGheMuwM01a5uDplNBXFufz5pfCS1JcaRLpdBSHsWih1HvKFUCRWakgo%2BndsMj4Sfwn1h2Kb/wnRzjqsmHbiIdSXh7QB3HKyQaFUExmUVQCerk&cifrado=QUC1GjXXSiLkydRHJBmbpw%3D%3D"


    resultado = analizar_pliego(url_pdf)

    print("\n🔹 Información estructurada detectada:\n")
    print(json.dumps(resultado, indent=2, ensure_ascii=False))

    # print("\n🔹 Resumen general:\n")
    # resumen = resumir_texto(resultado["contrato"]["objeto"] or "")
    # print(resumen)

    # Guardar a JSON
    with open("pliego_resumen.json", "w", encoding="utf-8") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=2)
