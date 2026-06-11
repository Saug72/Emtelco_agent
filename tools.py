import random
import re
from typing import List, Optional
from langchain_core.tools import tool
import mock_data

# ==========================================
# 1. HERRAMIENTAS DE GESTIÓN DE CLIENTES
# ==========================================
@tool
def validar_y_registrar_cliente(
    identificacion: str, 
    nombre_completo: str, 
    telefono: str, 
    correo: str
) -> str:
    """
    Registra un cliente nuevo en el sistema. 
    DEBES validar que los datos cumplan las reglas antes de llamar a esta herramienta.
    Reglas:
    - identificacion: 4 a 11 dígitos numéricos.
    - nombre_completo: 1 a 100 caracteres, solo letras, espacios, tildes y ñ.
    - telefono: Exactamente 10 dígitos, debe iniciar con 3 o 6.
    - correo: Formato email válido (debe contener @).
    """
    # Validaciones estrictas según el PDF
    if not re.match(r"^\d{4,11}$", identificacion):
        return "Error: La identificación debe tener entre 4 y 11 dígitos numéricos."
    
    if not re.match(r"^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]{1,100}$", nombre_completo):
        return "Error: El nombre solo debe contener letras, espacios, tildes y ñ (1-100 caracteres)."
    
    if not re.match(r"^[36]\d{9}$", telefono):
        return "Error: El teléfono debe tener exactamente 10 dígitos y comenzar con 3 o 6."
    
    if "@" not in correo or len(correo) < 5:
        return "Error: El correo debe tener un formato válido (contener @)."

    # Verificar si ya existe
    if identificacion in mock_data.CLIENTES:
        return f"Error: El cliente con identificación {identificacion} ya está registrado."

    # Registrar
    mock_data.CLIENTES[identificacion] = {
        "id": identificacion,
        "nombre_completo": nombre_completo,
        "telefono": telefono,
        "correo": correo,
        "tipo": "nuevo"
    }
    return f"Éxito: Cliente '{nombre_completo}' registrado correctamente con ID {identificacion}."


# ==========================================
# 2. HERRAMIENTAS DE VENTAS
# ==========================================
@tool
def consultar_catalogo(
    categoria: Optional[str] = None, 
    presupuesto_max: Optional[float] = None,
    uso_recomendado: Optional[str] = None
) -> str:
    """
    Consulta el catálogo de productos. 
    Puedes filtrar por categoria (ej: 'portatil', 'televisor'), presupuesto_max (número) o uso_recomendado (ej: 'diseño gráfico').
    """
    resultados = mock_data.CATALOGO
    
    if categoria:
        resultados = [p for p in resultados if categoria.lower() in p["categoria"].lower()]
    
    if presupuesto_max:
        resultados = [p for p in resultados if p["precio"] <= presupuesto_max]
        
    if uso_recomendado:
        resultados = [p for p in resultados if uso_recomendado.lower() in p["uso_recomendado"].lower() or uso_recomendado.lower() in p["especificaciones"].lower()]

    if not resultados:
        return "No se encontraron productos que coincidan con los criterios."
    
    # Formatear respuesta para el LLM
    respuesta = "Productos encontrados:\n"
    for p in resultados:
        respuesta += f"- ID: {p['id']} | {p['nombre']} | Precio: ${p['precio']:,} | Uso: {p['uso_recomendado']}\n"
    return respuesta


@tool
def comparar_productos(lista_ids: List[str]) -> str:
    """
    Compara productos específicos por sus IDs. 
    Útil cuando el cliente duda entre 2 o más opciones.
    """
    productos = [p for p in mock_data.CATALOGO if p["id"] in lista_ids]
    if not productos:
        return "No se encontraron los productos con esos IDs."
    
    respuesta = "Comparativa de productos:\n"
    for p in productos:
        respuesta += f"\n[{p['id']}] {p['nombre']} (${p['precio']:,})\n"
        respuesta += f"  Especificaciones: {p['especificaciones']}\n"
        respuesta += f"  Uso recomendado: {p['uso_recomendado']}\n"
    return respuesta


# ==========================================
# 3. HERRAMIENTAS DE PEDIDOS
# ==========================================
@tool
def consultar_estado_pedido(identificador: str) -> str:
    """
    Consulta el estado de un pedido. 
    El identificador puede ser el 'numero_pedido' (ej: ORD-2024-001) o la 'identificacion' del cliente.
    """
    # Buscar por número de pedido directo
    if identificador in mock_data.PEDIDOS:
        pedido = mock_data.PEDIDOS[identificador]
    else:
        # Buscar por ID de cliente
        pedidos_cliente = [p for p in mock_data.PEDIDOS.values() if p["cliente_id"] == identificador]
        if not pedidos_cliente:
            return f"No se encontraron pedidos para el identificador: {identificador}."
        pedido = pedidos_cliente[0] # Tomamos el más reciente por simplicidad

    return (
        f"Pedido: {pedido['numero_pedido']}\n"
        f"Producto: {pedido['producto']}\n"
        f"Estado: {pedido['estado']}\n"
        f"Fecha estimada de entrega: {pedido['fecha_estimada_entrega']}\n"
        f"Dirección actual: {pedido['direccion_actual']}"
    )


@tool
def actualizar_direccion_entrega(numero_pedido: str, nueva_direccion: str) -> str:
    """
    Actualiza la dirección de entrega de un pedido existente.
    El numero_pedido debe ser un identificador válido (ej: ORD-2024-001).
    """
    resultado = mock_data.actualizar_direccion(numero_pedido, nueva_direccion)
    if resultado["success"]:
        pedido = mock_data.PEDIDOS[numero_pedido]
        return (
            f"✅ Dirección actualizada exitosamente.\n"
            f"📦 Pedido: {numero_pedido}\n"
            f"📍 Nueva dirección: {nueva_direccion}\n"
            f"📅 Fecha estimada: {pedido['fecha_estimada_entrega']}"
        )
    return f"Error: {resultado['mensaje']}"


# ==========================================
# 5. HERRAMIENTAS DE GARANTÍAS
# ==========================================
@tool
def gestionar_garantia(producto_id: str, descripcion_falla: str) -> str:
    """
    Consulta el estado de garantía de un producto y registra la falla.
    Si la garantía está vigente, genera un ticket. Si es compleja, sugiere escalar a humano.
    El parámetro producto_id acepta tanto IDs de producto (ej: TV-001) como nombres de producto (ej: UltraView 65, SmartVision 55).
    """
    garantia = mock_data.GARANTIAS.get(producto_id)
    
    if not garantia:
        # Fallback: buscar por nombre aproximado si el usuario no dio el ID
        for gid, gdata in mock_data.GARANTIAS.items():
            if producto_id.lower() in gdata["producto_nombre"].lower():
                garantia = gdata
                break
                
    if not garantia:
        return f"No se encontró registro de garantía para el producto: {producto_id}."

    if garantia["estado"] == "vencida":
        return (
            f"Lo siento, la garantía del {garantia['producto_nombre']} está vencida "
            f"(venció tras {garantia['meses_garantia']} meses). "
            f"Condiciones: {garantia['condiciones']}. Se ofrece servicio técnico con costo."
        )
    
    ticket_id = f"TKT-{random.randint(1000, 9999)}"
    
    falla_normalizada = (
        descripcion_falla.lower()
        .replace("í", "i").replace("ó", "o").replace("ú", "u")
        .replace("á", "a").replace("é", "e")
    )
    escalar_humano = ""
    if any(palabra in falla_normalizada for palabra in ["golpe", "liquido", "agua", "caida", "pantalla rota"]):
        escalar_humano = "⚠️ NOTA: Debido a la naturaleza de la falla, este caso será escalado a un asesor humano para validación."
    elif "complejo" in falla_normalizada or "no enciende" in falla_normalizada:
        escalar_humano = "⚠️ NOTA: Falla reportada como compleja. Se escalará a un técnico humano para diagnóstico profundo."

    return (
        f"✅ Garantía VIGENTE para: {garantia['producto_nombre']}\n"
        f"🎫 Ticket generado: {ticket_id}\n"
        f"📝 Falla registrada: {descripcion_falla}\n"
        f"📌 Condiciones: {garantia['condiciones']}\n"
        f"{escalar_humano}\n"
        "Un asesor se pondrá en contacto contigo en las próximas 24 horas."
    )