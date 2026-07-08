# Andes Logistics SAC -- Agente Virtual (Ejercicio 1 -- Lab 09)

**Curso:** Tecnologias de Informacion  
**Laboratorio:** 09  
**Ejercicio:** 01 -- Agente Conversacional con DeepSeek Chat  
**Caso:** Andes Logistics SAC  

---

## Descripcion

Agente conversacional que utiliza **DeepSeek Chat** como motor LLM real. La base de conocimiento de Andes Logistics SAC (`knowledge_base.json`) se inyecta completa como **system prompt** en cada consulta, garantizando que el modelo responda exclusivamente con informacion verificada de la empresa.

El negocio recibe mas de 500 consultas diarias sobre:

1. **Horarios de entrega** -- dias, horarios, tiempos y tipos de envio segun zona (Lima / Provincias)
2. **Seguimiento de pedidos** -- estados, canales de rastreo (web, app, WhatsApp) y formato de tracking
3. **Devoluciones** -- proceso completo, plazos, condiciones, costos y metodos de reembolso

Incluye un **modo de prueba automatizada** que ejecuta 15 preguntas predefinidas a traves de DeepSeek, mostrando entrada y respuesta generada para cada una.

---

## Estructura del Proyecto

```
Ejercicio01/
├── .streamlit/
│   └── config.toml         # Tema y toolbar minimal (sin boton Deploy)
├── app.py                  # Script principal (363 lineas)
├── knowledge_base.json     # Base de conocimiento de Andes Logistics SAC
├── test_preguntas.json     # 15 preguntas de prueba predefinidas
├── requirements.txt        # Dependencias (streamlit, openai)
└── README.md               # Este archivo
```

---

## Requisitos

| Requisito | Detalle |
|---|---|
| Python | 3.10 o superior |
| Dependencias | `streamlit`, `openai` (ver `requirements.txt`) |
| API Key | DeepSeek -- https://platform.deepseek.com/api_keys |

---

## Instalacion

```bash
# 1. Crear entorno virtual
python3 -m venv venv
source venv/bin/activate       # Linux / macOS / WSL
# venv\Scripts\activate        # Windows

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Ejecutar
streamlit run app.py
```

La aplicacion se abre en **http://localhost:8501**.

---

## Obtencion de la API Key de DeepSeek

DeepSeek ofrece creditos gratuitos al registrarse, suficientes para todas las pruebas del laboratorio sin costo.

1. Ir a https://platform.deepseek.com/api_keys
2. Crear cuenta (email o Google)
3. Clic en **"Create new API key"**
4. Copiar la key generada (formato `sk-...`)
5. Pegarla en el campo del panel lateral y hacer clic en **Conectar**

Si los creditos gratuitos se agotan, se pueden recargar desde la misma plataforma. Los precios son aproximadamente $0.14 por millon de tokens de entrada.

---

## Como Funciona

```
Usuario escribe consulta
        |
        v
knowledge_base.json  -->  System Prompt  -->  DeepSeek Chat API
        |                                            |
        |                              POST https://api.deepseek.com
        |                              { model: "deepseek-chat",
        |                                messages: [
        |                                  { role: "system", content: system_prompt },
        |                                  { role: "user",   content: consulta }
        |                                ]}
        |                                            |
        v                                            v
   Respuesta natural generada por el LLM <-----------
```

**System Prompt**: `construir_system_prompt(kb)` toma toda la informacion de `knowledge_base.json` y la formatea como instrucciones para el modelo. Incluye:

- Identidad del agente (nombre de la empresa, lema, tecnologia)
- Datos completos de horarios de entrega (Lima, Provincias, tipos de envio)
- Informacion de seguimiento (estados, canales, formato de tracking)
- Politica de devoluciones (proceso, plazos, costos, reembolsos)
- Datos de contacto (telefono, email, horario, oficina)
- Reglas de comportamiento (no inventar, ser empatico, incluir contacto al final)

El modelo **nunca** recibe informacion externa. Todas las respuestas se basan exclusivamente en la base de conocimiento.

---

## Guia de Uso

### Panel Lateral

```
Conexion DeepSeek
  API Key de DeepSeek  [________________]
  [        Conectar        ]

Apariencia
  Modo Oscuro  [toggle]

Prueba Automatizada
  [  Ejecutar Prueba Masiva  ]
  [      Limpiar Chat        ]

Contacto:
  Telefono: +51 (01) 500-1000
  Email: atencionalcliente@andeslogistics.pe
```

**Conexion DeepSeek:**
1. Pegar la API key en el campo de texto (tipo password, no se muestra en pantalla)
2. Clic en **Conectar**
3. Si la key es valida: mensaje verde "Conectado a DeepSeek Chat"
4. Si falla: mensaje rojo con el motivo del error

**Apariencia:**
- Toggle para alternar entre modo claro y oscuro
- El modo oscuro aplica CSS que cubre fondo, sidebar, chats, inputs, botones, metricas y tablas

**Prueba Automatizada:**
- Ejecuta las 15 preguntas predefinidas una por una
- Cada pregunta se envia a DeepSeek con el system prompt completo
- Resultados visibles en la pestana "Resultados de Prueba"
- Requiere conexion previa a DeepSeek

**Limpiar Chat:**
- Borra el historial de conversacion y los resultados de prueba

### Pestana Chat Interactivo

- Titulo: **Agente Virtual - Andes Logistics SAC [DeepSeek Chat]**
- Mensaje de bienvenida inicial con las 3 categorias disponibles
- Campo de entrada tipo chat para escribir consultas en lenguaje natural
- Si no hay conexion con DeepSeek, muestra un mensaje indicando que se conecte primero
- Historial de conversacion con burbujas de usuario y asistente

### Pestana Resultados de Prueba

- Metricas: Total de preguntas y cuantas se completaron sin error
- Tabla resumen con ID, categoria, entrada (truncada) y estado (OK/Error)
- Detalle expandible por pregunta:
  - Categoria esperada
  - Entrada completa
  - Respuesta generada por DeepSeek

---

## Preguntas de Prueba (15)

| # | Categoria | Pregunta |
|---|-----------|----------|
| 1 | Horarios de entrega | Cuales son los horarios de entrega en Lima Metropolitana? |
| 2 | Horarios de entrega | Hacen entregas los domingos y feriados? |
| 3 | Horarios de entrega | Cuanto demora un envio a provincia y que tipo de envio express tienen? |
| 4 | Horarios de entrega | En que zonas de Lima Metropolitana realizan entregas? |
| 5 | Horarios de entrega | Que politica tienen si mi envio se retrasa y tarda mas de lo estimado? |
| 6 | Seguimiento | Como puedo hacer el seguimiento de mi pedido con codigo AND-2026-123456? |
| 7 | Seguimiento | Mi pedido aparece como En transito desde hace dos dias. Que significa? |
| 8 | Seguimiento | Tienen aplicacion movil para hacer seguimiento de mis envios? |
| 9 | Devoluciones | Quiero devolver un producto que recibi hace 3 dias. Procedimiento? |
| 10 | Devoluciones | Cuanto tiempo demora el reembolso despues de una devolucion aprobada? |
| 11 | General | Cual es el numero de atencion al cliente y el horario para llamar? |
| 12 | Devoluciones | Hay algun costo por devolver y que metodos de reembolso ofrecen? |
| 13 | Devoluciones | El producto que recibi esta defectuoso y llego roto, que debo hacer? |
| 14 | Horarios de entrega | Hacen entregas los sabados en provincia o solo en Lima? |
| 15 | Seguimiento | Por cuales canales puedo rastrear mi pedido si perdi el numero de tracking? |

---

## Manejo de Errores

El codigo maneja los siguientes escenarios de error con la API de DeepSeek:

| Error | Mensaje al usuario |
|---|---|
| 429 / rate limit | "Limite de tasa excedido. Espera unos segundos y vuelve a intentarlo." |
| 401 / 403 | "API key invalida o sin permisos." |
| 402 / insufficient | "Sin credito suficiente. Recarga en platform.deepseek.com." |
| Paquete openai no instalado | "El paquete openai no esta instalado. Ejecuta: pip install openai" |
| Sin API key | "Conecta DeepSeek primero (ingresa tu API key y haz clic en Conectar)." |
| Otro error | Muestra el mensaje de error original (primeros 200 caracteres) |

---

## Configuracion de Streamlit

`.streamlit/config.toml`:

```toml
[client]
toolbarMode = "minimal"

[theme]
base = "light"
primaryColor = "#1a3a5c"
```

- `toolbarMode = "minimal"`: Oculta el boton Deploy y deja solo el menu de configuracion con selector de tema (System / Light / Dark)
- `base = "light"`: Tema inicial claro. El toggle "Modo Oscuro" en el sidebar aplica CSS oscuro adicional

---

## Contacto Andes Logistics SAC

- **Telefono:** +51 (01) 500-1000
- **Email:** atencionalcliente@andeslogistics.pe
- **Horario de atencion:** Lunes a Viernes 7:00 AM - 10:00 PM | Sabados 8:00 AM - 6:00 PM
- **Oficina principal:** Av. Javier Prado Este 4200, Surco, Lima, Peru
