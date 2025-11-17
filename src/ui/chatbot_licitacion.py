import flet as ft
import pandas as pd
import threading
import sys
import os
import tempfile

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
# from models.resumidor_IA import analizar_pliego

# Imports de LangChain para RAG local
from langchain_community.document_loaders import PDFPlumberLoader
from langchain_community.vectorstores import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_ollama.llms import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
import requests

# ===============================================================
# COMPONENTE: ChatBot para consultas sobre PDFs (VERSION OLLAMA)
# ===============================================================
class ChatBotLicitacion(ft.AlertDialog):
    def __init__(self, page: ft.Page, df_docs: pd.DataFrame, nombre_licitacion: str):
        super().__init__()
        self.page = page
        self.df_docs = df_docs
        self.nombre_licitacion = nombre_licitacion
        self.historial_mensajes = []
        self.documentos_analizados = False
        self.vector_store = None
        
        # Inicializar componentes de LangChain
        self.embeddings = OllamaEmbeddings(model="nomic-embed-text")
        self.llm = OllamaLLM(model="llama3.2:3b", temperature=0.7)
        
        # Template del prompt
        self.template = """Eres un asistente experto en licitaciones públicas españolas.
Tu tarea es ayudar al usuario a entender los detalles de una licitación específica basándote ÚNICAMENTE en el contexto proporcionado.

INSTRUCCIONES:
- Responde SOLO basándote en la información del contexto
- Si no encuentras la información, indícalo claramente
- Sé conciso pero completo (máximo 7 oraciones)
- Usa un lenguaje claro y profesional
- Si detectas información importante, destácala con viñetas
- Siempre responde en español

Contexto de los documentos:
{context}

Pregunta del usuario: {question}

Respuesta en español:"""
        
        self._build_ui()
        self._iniciar_analisis()
    
    def _build_ui(self):
        # Título del diálogo
        self.modal = True
        self.title = ft.Row(
            [
                ft.Icon(ft.Icons.CHAT_BUBBLE_OUTLINE, color=ft.Colors.BLUE_500),
                ft.Text(
                    "💬 Asistente de Licitación (Local)",
                    size=18,
                    weight="bold",
                    expand=True,
                ),
                ft.IconButton(
                    icon=ft.Icons.CLOSE,
                    on_click=self._cerrar_dialogo,
                    tooltip="Cerrar",
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        )
        
        # Área de mensajes (historial del chat)
        self.lista_mensajes = ft.ListView(
            spacing=10,
            padding=10,
            auto_scroll=True,
            expand=True,
        )
        
        # Mensaje inicial
        mensaje_inicial = self._crear_mensaje_sistema(
            f"🔄 Analizando documentos de: {self.nombre_licitacion}\n\n" +
            f"📄 Documentos encontrados: {len(self.df_docs)}\n" +
            "Por favor espera mientras proceso la información...\n\n" +
            "⚙️ Usando modelos locales con Ollama"
        )
        self.lista_mensajes.controls.append(mensaje_inicial)
        
        # Campo de entrada de texto
        self.txt_pregunta = ft.TextField(
            hint_text="Escribe tu pregunta aquí...",
            multiline=True,
            min_lines=1,
            max_lines=3,
            expand=True,
            disabled=True,
            on_submit=self._enviar_pregunta,
        )
        
        # Botón de enviar
        self.btn_enviar = ft.IconButton(
            icon=ft.Icons.SEND,
            tooltip="Enviar pregunta",
            disabled=True,
            on_click=self._enviar_pregunta,
            style=ft.ButtonStyle(
                bgcolor=ft.Colors.BLUE_500,
                color=ft.Colors.WHITE,
            ),
        )
        
        # Indicador de escritura
        self.indicador_escritura = ft.Container(
            content=ft.Row(
                [
                    ft.ProgressRing(width=16, height=16, stroke_width=2),
                    ft.Text("Escribiendo...", size=12, italic=True),
                ],
                spacing=5,
            ),
            visible=False,
            padding=5,
        )
        
        # Contenedor de entrada
        contenedor_entrada = ft.Row(
            [
                self.txt_pregunta,
                self.btn_enviar,
            ],
            spacing=10,
        )
        
        # Estructura del contenido
        self.content = ft.Container(
            content=ft.Column(
                [
                    ft.Container(
                        content=self.lista_mensajes,
                        border=ft.border.all(1, ft.Colors.GREY_300),
                        border_radius=8,
                        padding=5,
                        expand=True,
                    ),
                    self.indicador_escritura,
                    contenedor_entrada,
                ],
                spacing=10,
            ),
            width=700,
            height=600,
        )
        
        # Botones de acción
        self.actions = [
            ft.TextButton(
                "Limpiar chat",
                icon=ft.Icons.DELETE_SWEEP,
                on_click=self._limpiar_chat,
            ),
            ft.TextButton(
                "Cerrar",
                on_click=self._cerrar_dialogo,
            ),
        ]
    
    def _iniciar_analisis(self):
        """Analiza los PDFs en un hilo separado"""
        threading.Thread(target=self._analizar_documentos, daemon=True).start()
    
    def _verificar_ollama(self):
        """Verifica que Ollama esté disponible"""
        try:
            response = requests.get("http://localhost:11434/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def _descargar_pdf_temp(self, pdf_url):
        """Descarga un PDF desde URL a un archivo temporal"""
        try:
            response = requests.get(pdf_url, timeout=30)
            if response.status_code == 200:
                temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
                temp_file.write(response.content)
                temp_file.close()
                return temp_file.name
            return None
        except Exception as e:
            print(f"Error descargando PDF: {e}")
            return None
    
    def _analizar_documentos(self):
        """Procesa todos los PDFs y crea el vector store"""
        try:
            # Verificar que Ollama esté corriendo
            if not self._verificar_ollama():
                self._agregar_mensaje_sistema(
                    "❌ Error: Ollama no está ejecutándose.\n\n" +
                    "Por favor, ejecuta 'ollama serve' en tu terminal.",
                    color=ft.Colors.RED_400
                )
                return
            
            todos_documentos = []
            archivos_temp = []
            
            for idx, doc in self.df_docs.iterrows():
                pdf_src = doc.get("URI") or doc.get("ubicacion")
                tipo_doc = doc.get("tipo", "Documento")
                
                try:
                    # Si es URL, descargar temporalmente
                    if pdf_src.startswith("http"):
                        pdf_path = self._descargar_pdf_temp(pdf_src)
                        if pdf_path:
                            archivos_temp.append(pdf_path)
                        else:
                            continue
                    else:
                        pdf_path = pdf_src
                    
                    # Cargar PDF
                    loader = PDFPlumberLoader(pdf_path)
                    documents = loader.load()
                    
                    # Agregar metadata
                    for document in documents:
                        document.metadata['tipo'] = tipo_doc
                        document.metadata['descripcion'] = doc.get('descripcion', '')
                    
                    todos_documentos.extend(documents)
                    
                except Exception as e:
                    print(f"Error procesando {tipo_doc}: {e}")
            
            if not todos_documentos:
                self._agregar_mensaje_sistema(
                    "❌ No se pudieron procesar los documentos PDF.",
                    color=ft.Colors.RED_400
                )
                return
            
            # Dividir documentos en chunks
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=200,
                add_start_index=True
            )
            chunked_documents = text_splitter.split_documents(todos_documentos)
            
            # Crear vector store
            self.vector_store = Chroma.from_documents(
                documents=chunked_documents,
                embedding=self.embeddings,
            )
            
            # Limpiar archivos temporales
            for temp_file in archivos_temp:
                try:
                    os.unlink(temp_file)
                except:
                    pass
            
            self.documentos_analizados = True
            self._finalizar_analisis()
            
        except Exception as e:
            print(f"Error en análisis: {e}")
            self._agregar_mensaje_sistema(
                f"❌ Error al analizar documentos: {str(e)}",
                color=ft.Colors.RED_400
            )
    
    def _finalizar_analisis(self):
        """Actualiza la UI cuando termina el análisis"""
        self._agregar_mensaje_sistema(
            "✅ Análisis completado!\n\n" +
            "Ahora puedes hacerme preguntas sobre:\n" +
            "• Requisitos y documentación necesaria\n" +
            "• Criterios de valoración\n" +
            "• Plazos y fechas importantes\n" +
            "• Presupuesto y condiciones económicas\n" +
            "• Cualquier otro aspecto de la licitación",
            color=ft.Colors.GREEN_600
        )
        
        # Habilitar la entrada
        self.txt_pregunta.disabled = False
        self.btn_enviar.disabled = False
        if self.txt_pregunta.page:
            self.txt_pregunta.focus()
            self.update()
    
    def _crear_mensaje_sistema(self, texto, color=ft.Colors.BLUE_700):
        """Crea un mensaje del sistema"""
        return ft.Container(
            content=ft.Row(
                [
                    ft.Icon(ft.Icons.INFO_OUTLINE, size=20, color=color),
                    ft.Text(
                        texto,
                        size=13,
                        color=color,
                        expand=True,
                    ),
                ],
                spacing=10,
            ),
            bgcolor=ft.Colors.BLUE_50,
            padding=10,
            border_radius=8,
        )
    
    def _agregar_mensaje_sistema(self, texto, color=ft.Colors.BLUE_700):
        """Agrega un mensaje del sistema al chat"""
        mensaje = self._crear_mensaje_sistema(texto, color)
        self.lista_mensajes.controls.append(mensaje)
        if self.lista_mensajes.page:
            self.lista_mensajes.update()
    
    def _agregar_mensaje_usuario(self, texto):
        """Agrega un mensaje del usuario al chat"""
        mensaje = ft.Container(
            content=ft.Column(
                [
                    ft.Text("Tú", size=12, weight="bold", color=ft.Colors.GREY_700),
                    ft.Text(texto, size=14),
                ],
                spacing=5,
            ),
            bgcolor=ft.Colors.BLUE_100,
            padding=10,
            border_radius=8,
            alignment=ft.alignment.center_right,
        )
        
        self.lista_mensajes.controls.append(mensaje)
        self.historial_mensajes.append({"role": "user", "content": texto})
        if self.lista_mensajes.page:
            self.lista_mensajes.update()
    
    def _agregar_mensaje_asistente(self, texto):
        """Agrega un mensaje del asistente al chat"""
        mensaje = ft.Container(
            content=ft.Column(
                [
                    ft.Row(
                        [
                            ft.Icon(ft.Icons.SMART_TOY, size=18, color=ft.Colors.BLUE_500),
                            ft.Text("Asistente Local", size=12, weight="bold", color=ft.Colors.BLUE_700),
                        ],
                        spacing=5,
                    ),
                    ft.Text(texto, size=14, selectable=True),
                ],
                spacing=5,
            ),
            bgcolor=ft.Colors.GREY_100,
            padding=10,
            border_radius=8,
        )
        
        self.lista_mensajes.controls.append(mensaje)
        self.historial_mensajes.append({"role": "assistant", "content": texto})
        if self.lista_mensajes.page:
            self.lista_mensajes.update()
    
    def _enviar_pregunta(self, e):
        """Envía la pregunta al modelo de IA"""
        pregunta = self.txt_pregunta.value.strip()
        
        if not pregunta:
            return
        
        if not self.documentos_analizados:
            self._agregar_mensaje_sistema(
                "⚠️ Por favor espera a que termine el análisis de documentos.",
                color=ft.Colors.ORANGE_600
            )
            return
        
        # Agregar mensaje del usuario
        self._agregar_mensaje_usuario(pregunta)
        
        # Limpiar campo de entrada
        self.txt_pregunta.value = ""
        self.txt_pregunta.update()
        
        # Mostrar indicador de escritura
        self.indicador_escritura.visible = True
        self.indicador_escritura.update()
        
        # Deshabilitar entrada mientras procesa
        self.txt_pregunta.disabled = True
        self.btn_enviar.disabled = True
        self.update()
        
        # Procesar pregunta en hilo separado
        threading.Thread(
            target=self._procesar_pregunta,
            args=(pregunta,),
            daemon=True
        ).start()
    
    def _procesar_pregunta(self, pregunta):
        """Procesa la pregunta usando Ollama con RAG"""
        try:
            # Recuperar documentos relevantes
            related_docs = self.vector_store.similarity_search(pregunta, k=3)
            
            # Construir contexto
            context = "\n\n".join([
                f"[{doc.metadata.get('tipo', 'Documento')}] {doc.page_content}"
                for doc in related_docs
            ])
            
            # Crear prompt
            prompt = ChatPromptTemplate.from_template(self.template)
            chain = prompt | self.llm
            
            # Generar respuesta
            respuesta = chain.invoke({
                "question": pregunta,
                "context": context
            })
            
            self._mostrar_respuesta(respuesta)
                
        except Exception as e:
            print("Error:", e)
            self._mostrar_error(str(e))
    
    def _mostrar_respuesta(self, respuesta):
        """Muestra la respuesta del asistente"""
        self.indicador_escritura.visible = False
        if self.indicador_escritura.page:
            self.indicador_escritura.update()
        
        self._agregar_mensaje_asistente(respuesta)
        
        # Rehabilitar entrada
        self.txt_pregunta.disabled = False
        self.btn_enviar.disabled = False
        if self.txt_pregunta.page:
            self.txt_pregunta.focus()
            self.update()
    
    def _mostrar_error(self, error):
        """Muestra un mensaje de error"""
        self.indicador_escritura.visible = False
        if self.indicador_escritura.page:
            self.indicador_escritura.update()
        
        self._agregar_mensaje_sistema(
            f"❌ Error al procesar la pregunta: {error}\n\n" +
            "Verifica que Ollama esté ejecutándose correctamente.",
            color=ft.Colors.RED_600
        )
        
        # Rehabilitar entrada
        self.txt_pregunta.disabled = False
        self.btn_enviar.disabled = False
        if self.page:
            self.update()
    
    def _limpiar_chat(self, e):
        """Limpia el historial del chat"""
        self.lista_mensajes.controls.clear()
        self.historial_mensajes.clear()
        
        self._agregar_mensaje_sistema(
            "🧹 Chat limpiado. Puedes seguir haciendo preguntas sobre la licitación."
        )
    
    def _cerrar_dialogo(self, e):
        """Cierra el diálogo"""
        self.open = False
        self.update()


# ===============================================================
# FUNCIÓN HELPER: Abrir ChatBot desde cualquier parte de la app
# ===============================================================
def abrir_chatbot_licitacion(page: ft.Page, df_docs: pd.DataFrame, nombre_licitacion: str):
    """Función auxiliar para abrir el chatbot desde cualquier componente"""
    chatbot = ChatBotLicitacion(
        page=page,
        df_docs=df_docs,
        nombre_licitacion=nombre_licitacion
    )
    
    page.overlay.append(chatbot)
    chatbot.open = True
    page.update()
# ===============================================================
# COMPONENTE: Botón flotante para abrir el chatbot
# ===============================================================
class BotonChatbotFlotante(ft.Container):
    """
    Botón flotante que se puede usar en cualquier página para acceder
    rápidamente al chatbot cuando hay una licitación seleccionada
    """
    def __init__(self, page: ft.Page):
        super().__init__()
        self.page = page
        self.docs_actuales = None
        self.nombre_licitacion = None
        self.visible = False
        
        self._build_ui()
    
    def _build_ui(self):
        self.btn_flotante = ft.FloatingActionButton(
            icon=ft.Icons.CHAT,
            bgcolor=ft.Colors.PURPLE_500,
            on_click=self._abrir_chat,
            tooltip="Consultar con IA sobre la licitación",
        )
        
        self.content = self.btn_flotante
        self.visible = False
        self.right = 20
        self.bottom = 20
    
    def activar(self, df_docs, nombre_licitacion):
        """
        Activa el botón con los documentos de una licitación específica
        
        Args:
            df_docs: DataFrame con los documentos
            nombre_licitacion: Nombre de la licitación
        """
        self.docs_actuales = df_docs
        self.nombre_licitacion = nombre_licitacion
        self.visible = True
        self.update()
    
    def desactivar(self):
        """Desactiva y oculta el botón"""
        self.visible = False
        self.docs_actuales = None
        self.nombre_licitacion = None
        self.update()
    
    def _abrir_chat(self, e):
        if self.docs_actuales is not None:
            abrir_chatbot_licitacion(
                page=self.page,
                df_docs=self.docs_actuales,
                nombre_licitacion=self.nombre_licitacion
            )