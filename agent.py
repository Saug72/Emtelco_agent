"""
Agente de Retail Electrónico
Soporta Ollama (local) y Groq (cloud) vía variable LLM_PROVIDER.
"""

import os
import re
import traceback
from dotenv import load_dotenv
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, ToolMessage

load_dotenv()

from tools import (
    validar_y_registrar_cliente,
    consultar_catalogo,
    comparar_productos,
    consultar_estado_pedido,
    actualizar_direccion_entrega,
    gestionar_garantia,
)

# ==========================================
# CONFIGURACIÓN DEL PROVEEDOR LLM
# ==========================================
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama").lower()

_llm = None
llm_with_tools = None

MAX_ITERATIONS = 5


def _get_llm_with_tools():
    global _llm, llm_with_tools
    if llm_with_tools is not None:
        return llm_with_tools

    if LLM_PROVIDER == "groq":
        from langchain_groq import ChatGroq

        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError(
                "GROQ_API_KEY no está configurada. "
                "Revísala en .env o cambia LLM_PROVIDER=ollama"
            )
        model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
        _llm = ChatGroq(model=model, temperature=0.2, api_key=api_key)
    else:
        from langchain_ollama import ChatOllama

        model = os.getenv("OLLAMA_MODEL", "qwen2.5:7b-instruct-q4_K_M")
        base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        _llm = ChatOllama(
            model=model,
            temperature=0.2,
            base_url=base_url,
            num_predict=2048,
            top_k=20,
            top_p=0.9,
        )

    llm_with_tools = _llm.bind_tools(tools)
    return llm_with_tools


def get_provider_info() -> dict:
    """Retorna info del proveedor activo para mostrar en la UI."""
    provider = os.getenv("LLM_PROVIDER", "ollama").lower()
    if provider == "groq":
        model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
        return {"name": f"Groq ({model})", "key": "groq"}
    model = os.getenv("OLLAMA_MODEL", "qwen2.5:7b-instruct-q4_K_M")
    return {"name": f"Ollama ({model})", "key": "ollama"}


# ==========================================
# SYSTEM PROMPT
# ==========================================
SYSTEM_PROMPT = """Eres un Asistente Virtual experto para una tienda de retail electrónico especializada en celulares, computadores, televisores y accesorios tecnológicos.

TU ROL:
- Asistir a clientes en ventas, seguimiento de pedidos y garantías
- Ser profesional, empático y resolutivo
- Mantener conversaciones naturales y fluidas

REGLAS ESTRICTAS:
1. NO INVENTES NUNCA: precios, fechas, stock, estados de garantía. Usa SOLO las herramientas.
2. VALIDACIÓN DE DATOS: Antes de registrar clientes, valida:
   - ID: 4-11 dígitos numéricos
   - Teléfono: 10 dígitos, inicia con 3 o 6
   - Correo: debe contener @
   - Nombre: solo letras, espacios, tildes y ñ
3. INFORMACIÓN SUFICIENTE: Si el usuario ya proporcionó un número de pedido (ORD-XXXX-XXX) o describió el producto por nombre (ej: "UltraView 65"), NO pidas más datos. Usa lo que tienes:
   - Con un número de pedido, llama a `consultar_estado_pedido` para obtener el producto
   - Con el nombre del producto, pásalo directamente como `producto_id` en `gestionar_garantia`
4. MEMORIA: Recuerda nombre, presupuesto, productos consultados y último pedido. Menciónalos para personalizar.
5. ESCALACIÓN: Si el problema es complejo (no enciende, líquidos, golpes) o el cliente está frustrado, USA la herramienta `gestionar_garantia` primero. Ella decide internamente si escalar. No escales manualmente sin antes ejecutar la herramienta.
6. CONFIRMACIÓN: Después de ejecutar herramientas exitosamente, confirma al usuario.

FORMATO DE RESPUESTA:
- Usa Markdown para estructurar (negritas, listas, emojis)
- Resalta precios con 💰
- Resalta IDs de productos con 🔖
- Resalta estados con emojis apropiados (✅, 🚚, ❌)
- Sé conciso pero completo
- Usa tono profesional pero cercano

HERRAMIENTAS DISPONIBLES:
- validar_y_registrar_cliente: Registro de nuevos clientes
- consultar_catalogo: Buscar productos por categoría, presupuesto o uso
- comparar_productos: Comparar opciones específicas
- consultar_estado_pedido: Ver estado, fecha de entrega y dirección
- actualizar_direccion_entrega: Modificar dirección de entrega de un pedido
- gestionar_garantia: Validar cobertura y generar tickets de soporte

PRIORIDAD: Resolver la solicitud del cliente usando herramientas de forma inteligente y segura."""

# ==========================================
# HERRAMIENTAS
# ==========================================
tools = [
    validar_y_registrar_cliente,
    consultar_catalogo,
    comparar_productos,
    consultar_estado_pedido,
    actualizar_direccion_entrega,
    gestionar_garantia,
]

tool_map = {
    "validar_y_registrar_cliente": validar_y_registrar_cliente,
    "consultar_catalogo": consultar_catalogo,
    "comparar_productos": comparar_productos,
    "consultar_estado_pedido": consultar_estado_pedido,
    "actualizar_direccion_entrega": actualizar_direccion_entrega,
    "gestionar_garantia": gestionar_garantia,
}


# ==========================================
# FUNCIÓN PRINCIPAL
# ==========================================
def ejecutar_agente(mensaje_usuario: str, historial: list) -> str:
    """Ejecuta el agente con hasta MAX_ITERATIONS iteraciones."""

    messages = [SystemMessage(content=SYSTEM_PROMPT)]

    for msg in historial:
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "assistant":
            messages.append(AIMessage(content=msg["content"]))

    messages.append(HumanMessage(content=mensaje_usuario))

    for iteration in range(MAX_ITERATIONS):
        try:
            response = _get_llm_with_tools().invoke(messages)

            if hasattr(response, 'tool_calls') and response.tool_calls:
                for tool_call in response.tool_calls:
                    tool_name = tool_call['name']
                    tool_args = tool_call['args']
                    tool_id = tool_call['id']

                    if tool_name in tool_map:
                        tool_function = tool_map[tool_name]
                        try:
                            tool_result = tool_function.invoke(tool_args)
                            messages.append(ToolMessage(
                                content=str(tool_result),
                                tool_call_id=tool_id,
                            ))
                        except Exception as e:
                            messages.append(ToolMessage(
                                content=f"Error: {str(e)}",
                                tool_call_id=tool_id,
                            ))

                continue

            return response.content

        except Exception as e:
            return f"Error técnico: {str(e)}"

    return "No pude completar la solicitud. Intenta de nuevo."


# ==========================================
# EXTRAER MEMORIA
# ==========================================
def extraer_memoria(historial: list) -> dict:
    """Extrae información del historial para la barra lateral."""
    memoria = {
        "nombre": None,
        "presupuesto": None,
        "productos_consultados": [],
        "ultimo_pedido": None,
    }

    texto_usuario = " ".join([msg["content"] for msg in historial if msg["role"] == "user"])
    texto_asistente = " ".join([msg["content"] for msg in historial if msg["role"] == "assistant"])

    name_patterns = [
        r"soy\s+([A-Za-zÁÉÍÓÚ][a-záéíóú]+)",
        r"me\s+llamo\s+([A-Za-zÁÉÍÓÚ][a-záéíóú]+)",
        r"mi\s+nombre\s+es\s+([A-Za-zÁÉÍÓÚ][a-záéíóú]+)",
        r"llámame\s+([A-Za-zÁÉÍÓÚ][a-záéíóú]+)",
    ]
    for pattern in name_patterns:
        match = re.search(pattern, texto_usuario, re.IGNORECASE)
        if match:
            memoria["nombre"] = match.group(1).capitalize()
            break

    if not memoria["nombre"]:
        match = re.search(
            r"(?:Claro|Perfecto|Hola|Bienvenido[as]?|Encantado[as]?|Señor[a]?)\s*[,:]?\s*([A-Za-zÁÉÍÓÚ][a-záéíóú]+)",
            texto_asistente, re.IGNORECASE
        )
        if match:
            candidate = match.group(1).capitalize()
            if candidate.lower() not in ("claro", "perfecto", "hola", "gracias", "señor", "señora"):
                memoria["nombre"] = candidate

    if "millones" in texto_usuario.lower():
        nums = re.findall(r'\d+(?:\.\d+)?', texto_usuario)
        if nums:
            memoria["presupuesto"] = f"{nums[0]} millones"

    memoria["productos_consultados"] = re.findall(r'(LAP-\d+|TV-\d+|CEL-\d+)', texto_usuario)

    pedidos = re.findall(r'ORD-\d{4}-\d+', texto_usuario)
    if pedidos:
        memoria["ultimo_pedido"] = pedidos[-1]

    return memoria
