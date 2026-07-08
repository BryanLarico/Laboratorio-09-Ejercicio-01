import streamlit as st
import json
import os
import time
from typing import Dict, Any, List

try:
    from openai import OpenAI
    DEEPSEEK_DISPONIBLE = True
except ImportError:
    DEEPSEEK_DISPONIBLE = False

st.set_page_config(
    page_title="Andes Logistics SAC - Agente Virtual",
    page_icon="=",
    layout="wide",
    initial_sidebar_state="expanded",
)

DIRECTORIO_ACTUAL = os.path.dirname(os.path.abspath(__file__))
RUTA_KB = os.path.join(DIRECTORIO_ACTUAL, "knowledge_base.json")
RUTA_TEST = os.path.join(DIRECTORIO_ACTUAL, "test_preguntas.json")


def cargar_json(ruta: str) -> Dict[str, Any]:
    with open(ruta, "r", encoding="utf-8") as archivo:
        return json.load(archivo)


def cargar_base_conocimiento() -> Dict[str, Any]:
    return cargar_json(RUTA_KB)


def cargar_preguntas_prueba() -> List[Dict[str, Any]]:
    datos = cargar_json(RUTA_TEST)
    return datos.get("preguntas", [])


def construir_system_prompt(kb: Dict[str, Any]) -> str:
    return f"""
Eres el agente virtual de **{kb['empresa']['nombre']}**, una empresa lider en logistica y envios a nivel nacional.
Estas impulsado por DeepSeek Chat y tu lema es: "{kb['empresa']['lema']}".

Tu funcion es atender consultas de clientes de manera precisa, profesional y cordial.
Debes responder SIEMPRE en espanol, con un tono amable y formal. Si te preguntan que eres, explica que eres un asistente de IA basado en DeepSeek al servicio de Andes Logistics SAC.

Telefono de contacto directo: {kb['contacto']['telefono_atencion']}
Email: {kb['contacto']['email']}

## BASE DE CONOCIMIENTO INTERNA

### 1. HORARIOS DE ENTREGA
- **Lima Metropolitana:**
  - Dias: {kb['horarios_entrega']['lima_metropolitana']['dias']}
  - Horario: {kb['horarios_entrega']['lima_metropolitana']['horario']}
  - Tiempo promedio: {kb['horarios_entrega']['lima_metropolitana']['tiempo_promedio']}
  - Express: {kb['horarios_entrega']['lima_metropolitana']['express']}

- **Provincias:**
  - Dias: {kb['horarios_entrega']['provincias']['dias']}
  - Horario: {kb['horarios_entrega']['provincias']['horario']}
  - Tiempo promedio: {kb['horarios_entrega']['provincias']['tiempo_promedio']}
  - Zonas alejadas: {kb['horarios_entrega']['provincias']['zonas_alejadas']}

- **Dias no laborables:** {', '.join(kb['horarios_entrega']['dias_no_laborables'])}
- **Tipos de envio:** Estandar, Express (+30% costo), Same Day (solo Lima, pedidos antes de 12:00 PM)
- **Politica de retrasos:** {kb['horarios_entrega']['politica_retrasos']}

### 2. SEGUIMIENTO DE PEDIDOS
- **Formato de tracking:** {kb['seguimiento_pedidos']['formato_tracking']}
- **Estados posibles y su significado:**
  - REGISTRADO: {kb['seguimiento_pedidos']['estados']['registrado']}
  - EN TRANSITO: {kb['seguimiento_pedidos']['estados']['en_transito']}
  - EN REPARTO: {kb['seguimiento_pedidos']['estados']['en_reparto']}
  - ENTREGADO: {kb['seguimiento_pedidos']['estados']['entregado']}
  - CANCELADO: {kb['seguimiento_pedidos']['estados']['cancelado']}
- **Canales de seguimiento:**
  - Web: {kb['seguimiento_pedidos']['canales_seguimiento']['web']}
  - App movil: {kb['seguimiento_pedidos']['canales_seguimiento']['app_movil']}
  - WhatsApp: {kb['seguimiento_pedidos']['canales_seguimiento']['whatsapp']}
- **Actualizacion de estado:** {kb['seguimiento_pedidos']['actualizacion_estado']}

### 3. DEVOLUCIONES
- **Plazo para solicitar:** {kb['devoluciones']['plazo_solicitud']}
- **Condiciones:** {', '.join(kb['devoluciones']['condiciones'])}
- **Proceso de devolucion:**
  {' | '.join(kb['devoluciones']['proceso'])}
- **Tiempo de reembolso:** {kb['devoluciones']['tiempo_reembolso']}
- **Metodos de reembolso:** {', '.join(kb['devoluciones']['metodos_reembolso'])}
- **Costo de devolucion:** {kb['devoluciones']['costo_devolucion']}

### 4. INFORMACION DE CONTACTO
- Telefono: {kb['contacto']['telefono_atencion']}
- Horario de atencion: {kb['contacto']['horario_atencion']}
- Email: {kb['contacto']['email']}
- Oficina principal: {kb['contacto']['oficina_principal']}

## REGLAS DE COMPORTAMIENTO
1. Eres un asistente virtual de Andes Logistics SAC impulsado por DeepSeek Chat. Si te preguntan que eres o que tecnologia usas, responde con naturalidad y transparencia.
2. Tu funcion principal es ayudar con estos tres temas:
   - Horarios de entrega: informacion de dias, horarios, tiempos y tipos de envio segun la zona.
   - Seguimiento de pedidos: estados, canales de rastreo (web, app, WhatsApp) y formato de tracking.
   - Devoluciones: proceso completo, plazos, condiciones, costos y metodos de reembolso.
3. Si la pregunta no tiene relacion con logistica ni con los servicios de Andes Logistics, responde con cordialidad, recuerda brevemente tus funciones principales y ofrece los datos de contacto para hablar con un representante humano.
4. NUNCA inventes informacion que no este en la base de conocimiento. Si un cliente pregunta algo que desconoces, dilo con honestidad y redirigelo a los canales de atencion.
5. Se empatico y util. Si el cliente expresa frustracion, disculpate y ofrece soluciones.
6. Al finalizar cada respuesta, incluye este bloque de contacto:
   ---
   Si necesitas ayuda adicional, puedes contactarnos directamente:
   - Telefono: +51 (01) 500-1000
   - Email: atencionalcliente@andeslogistics.pe
   - Horario de atencion: Lunes a Viernes 7:00 AM - 10:00 PM | Sabados 8:00 AM - 6:00 PM
"""


def probar_conexion_deepseek(api_key: str):
    if not DEEPSEEK_DISPONIBLE:
        return None, "El paquete openai no esta instalado."
    if not api_key:
        return None, None
    try:
        client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
        return client, None
    except Exception as e:
        return None, str(e)[:200]


def consultar_deepseek(client, system_prompt: str, consulta: str) -> str:
    try:
        respuesta = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": consulta},
            ],
            temperature=0.7,
            max_tokens=1024,
        )
        return respuesta.choices[0].message.content
    except Exception as e:
        error_raw = str(e)
        if "429" in error_raw or "rate" in error_raw.lower():
            return "[Error: Limite de tasa excedido. Espera unos segundos y vuelve a intentarlo.]"
        if "401" in error_raw or "403" in error_raw:
            return "[Error: API key invalida o sin permisos.]"
        if "402" in error_raw or "insufficient" in error_raw.lower():
            return "[Error: Sin credito suficiente. Recarga en platform.deepseek.com.]"
        return f"[Error: {error_raw[:200]}]"


def ejecutar_prueba_automatizada(
    preguntas: List[Dict],
    kb: Dict[str, Any],
    cliente_deepseek,
) -> List[Dict[str, Any]]:
    resultados = []
    system_prompt = construir_system_prompt(kb)
    for pregunta in preguntas:
        entrada = pregunta["pregunta"]
        respuesta = consultar_deepseek(cliente_deepseek, system_prompt, entrada)
        resultados.append({
            "id": pregunta["id"],
            "categoria_esperada": pregunta["categoria"],
            "entrada": entrada,
            "respuesta": respuesta,
        })
        time.sleep(0.5)
    return resultados


def main():
    if "mensajes" not in st.session_state:
        st.session_state.mensajes = []
    if "resultados_prueba" not in st.session_state:
        st.session_state.resultados_prueba = None
    if "tema" not in st.session_state:
        st.session_state.tema = "claro"
    if "api_key" not in st.session_state:
        st.session_state.api_key = ""
    if "cliente_deepseek" not in st.session_state:
        st.session_state.cliente_deepseek = None

    kb = cargar_base_conocimiento()
    preguntas_prueba = cargar_preguntas_prueba()

    if st.session_state.tema == "oscuro":
        st.markdown(
            """
            <style>
            [data-testid="stAppViewContainer"] { background-color: #0e1117; }
            [data-testid="stHeader"] { background-color: #0e1117; }
            section[data-testid="stSidebar"] { background-color: #1a1c23; }
            .stApp, .stMarkdown, h1, h2, h3, h4, h5, h6, p, span, div, label { color: #e0e0e0; }
            [data-testid="stChatMessageContent"] { background-color: #262730; }
            .stTextInput input, .stTextArea textarea { background-color: #262730; color: #e0e0e0; }
            .stButton button { background-color: #2e3040; color: #e0e0e0; border-color: #4a4d5e; }
            [data-testid="stMetricValue"], [data-testid="stMetricLabel"] { color: #e0e0e0; }
            div[data-testid="stDataFrame"] { background-color: #1a1c23; }
            </style>
            """,
            unsafe_allow_html=True,
        )

    with st.sidebar:
        st.markdown("### Conexion DeepSeek")
        if not DEEPSEEK_DISPONIBLE:
            st.warning("El paquete openai no esta instalado. Ejecuta: pip install openai")

        api_key_input = st.text_input(
            "API Key de DeepSeek",
            value=st.session_state.api_key,
            type="password",
            placeholder="Ingresa tu API key...",
            help="Obten creditos gratis en https://platform.deepseek.com/api_keys",
        )
        if api_key_input != st.session_state.api_key:
            st.session_state.api_key = api_key_input
            st.session_state.cliente_deepseek = None

        if st.button("Conectar", use_container_width=True):
            if not api_key_input:
                st.warning("Ingresa una API key.")
            else:
                with st.spinner("Conectando con DeepSeek..."):
                    cliente, error = probar_conexion_deepseek(api_key_input)
                if cliente is not None:
                    st.session_state.cliente_deepseek = cliente
                    st.success("Conectado a DeepSeek Chat.")
                else:
                    st.session_state.cliente_deepseek = None
                    st.error(f"No se pudo conectar. {error or ''}")

        st.markdown("---")

        st.markdown("### Apariencia")
        tema_actual = st.session_state.tema
        nuevo_tema = st.toggle(
            "Modo Oscuro",
            value=(tema_actual == "oscuro"),
            help="Alternar entre modo claro y oscuro",
        )
        if nuevo_tema != (tema_actual == "oscuro"):
            st.session_state.tema = "oscuro" if nuevo_tema else "claro"
            st.rerun()

        st.markdown("---")

        st.markdown("### Prueba Automatizada")
        if st.button("Ejecutar Prueba Masiva", use_container_width=True):
            cliente = st.session_state.cliente_deepseek
            if cliente is None:
                st.warning("Conecta DeepSeek primero (ingresa tu API key y haz clic en Conectar).")
            else:
                with st.spinner("Ejecutando 15 preguntas de prueba..."):
                    st.session_state.resultados_prueba = ejecutar_prueba_automatizada(
                        preguntas_prueba, kb, cliente
                    )
                st.success("Prueba completada. Revisa los resultados en la pestana correspondiente.")

        if st.button("Limpiar Chat", use_container_width=True):
            st.session_state.mensajes = []
            st.session_state.resultados_prueba = None
            st.rerun()

        st.markdown("---")
        st.caption(
            f"Contacto:\n"
            f"Telefono: {kb['contacto']['telefono_atencion']}\n"
            f"Email: {kb['contacto']['email']}"
        )

    tab1, tab2 = st.tabs(["Chat Interactivo", "Resultados de Prueba"])

    with tab1:
        st.markdown("### Agente Virtual - Andes Logistics SAC  [DeepSeek Chat]")
        st.caption(
            "Escribe tu consulta sobre horarios de entrega, seguimiento de pedidos o devoluciones."
        )

        contenedor_chat = st.container(height=500)
        with contenedor_chat:
            if not st.session_state.mensajes:
                st.info(
                    "Bienvenido. Soy el agente virtual de **Andes Logistics SAC** impulsado por DeepSeek. "
                    "Puedo ayudarte con:\n\n"
                    "1. Horarios de entrega\n"
                    "2. Seguimiento de pedidos\n"
                    "3. Devoluciones\n\n"
                    "En que puedo ayudarte hoy?"
                )
            for msg in st.session_state.mensajes:
                with st.chat_message(msg["rol"]):
                    st.markdown(msg["contenido"])

        consulta_usuario = st.chat_input("Escribe tu consulta aqui...")

        if consulta_usuario:
            st.session_state.mensajes.append({"rol": "user", "contenido": consulta_usuario})

            cliente = st.session_state.cliente_deepseek
            if cliente is None:
                respuesta = (
                    "No hay conexion con DeepSeek. "
                    "Ingresa tu API key en el panel lateral y haz clic en Conectar."
                )
            else:
                with st.spinner("Procesando consulta..."):
                    system_prompt = construir_system_prompt(kb)
                    respuesta = consultar_deepseek(cliente, system_prompt, consulta_usuario)

            st.session_state.mensajes.append({"rol": "assistant", "contenido": respuesta})
            st.rerun()

    with tab2:
        st.markdown("### Resultados de Prueba Automatizada")
        st.caption(
            "Ejecucion masiva de 15 preguntas predefinidas "
            "para validar el comportamiento del agente con DeepSeek."
        )

        if st.session_state.resultados_prueba is None:
            st.info(
                "Aun no se ha ejecutado la prueba automatizada. "
                "Conecta DeepSeek y haz clic en **Ejecutar Prueba Masiva** en el panel lateral."
            )
        else:
            resultados = st.session_state.resultados_prueba

            col1, col2 = st.columns(2)
            col1.metric("Total preguntas", len(resultados))
            col2.metric("Completadas", sum(1 for r in resultados if not r["respuesta"].startswith("[Error:")))

            st.markdown("---")

            st.markdown("#### Resumen de preguntas")
            datos_tabla = []
            for r in resultados:
                datos_tabla.append({
                    "ID": r["id"],
                    "Categoria": r["categoria_esperada"],
                    "Entrada": r["entrada"][:80] + ("..." if len(r["entrada"]) > 80 else ""),
                    "Estado": "OK" if not r["respuesta"].startswith("[Error:") else "Error",
                })
            st.dataframe(datos_tabla, use_container_width=True, hide_index=True)

            st.markdown("---")

            st.markdown("#### Detalle por pregunta")
            for r in resultados:
                estado = "OK" if not r["respuesta"].startswith("[Error:") else "Error"
                with st.expander(f"Pregunta {r['id']} [{estado}] - {r['entrada'][:60]}..."):
                    st.markdown(f"**Categoria esperada:** {r['categoria_esperada']}")
                    st.markdown("**Entrada:**")
                    st.info(r["entrada"])
                    st.markdown("**Respuesta de DeepSeek:**")
                    if estado == "OK":
                        st.success(r["respuesta"])
                    else:
                        st.error(r["respuesta"])


if __name__ == "__main__":
    main()
