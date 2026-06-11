# mock_data.py
# Datos simulados para el Agente de Retail Electrónico

CLIENTES = {
    "123456789": {
        "id": "123456789",
        "nombre_completo": "Carlos Andrés Pérez",
        "telefono": "3001234567",
        "correo": "carlos.perez@email.com",
        "tipo": "frecuente"
    }
}

CATALOGO = [
    {
        "id": "LAP-001",
        "nombre": "Laptop Creator Pro",
        "categoria": "portatil",
        "precio": 4800000,
        "especificaciones": "Procesador i7, 16GB RAM, GPU RTX 4050, Pantalla 100% sRGB",
        "uso_recomendado": "Diseño gráfico, edición de video, gaming"
    },
    {
        "id": "LAP-002",
        "nombre": "Laptop Office Basic",
        "categoria": "portatil",
        "precio": 2500000,
        "especificaciones": "Procesador i5, 8GB RAM, SSD 256GB",
        "uso_recomendado": "Ofimática, navegación web, estudiantes"
    },
    {
        "id": "TV-001",
        "nombre": "SmartVision 55 pulgadas 4K",
        "categoria": "televisor",
        "precio": 1800000,
        "especificaciones": "Resolución 4K UHD, HDR10, Smart TV Android",
        "uso_recomendado": "Cine en casa, streaming"
    },
    {
        "id": "TV-002",
        "nombre": "UltraView 65 pulgadas OLED",
        "categoria": "televisor",
        "precio": 5500000,
        "especificaciones": "Panel OLED, 120Hz, Dolby Vision, HDMI 2.1",
        "uso_recomendado": "Gaming de alta gama, cine premium"
    },
    {
        "id": "CEL-001",
        "nombre": "MobilePro X5",
        "categoria": "celular",
        "precio": 1800000,
        "especificaciones": "6.5 pulgadas, 128GB, 8GB RAM, Cámara 64MP",
        "uso_recomendado": "Uso diario, redes sociales, fotografía"
    },
    {
        "id": "CEL-002",
        "nombre": "MobilePro Z Lite",
        "categoria": "celular",
        "precio": 950000,
        "especificaciones": "6.1 pulgadas, 64GB, 4GB RAM, Cámara 48MP",
        "uso_recomendado": "Entrada, estudiantes, llamadas y mensajería"
    }
]

PEDIDOS = {
    "ORD-2024-001": {
        "numero_pedido": "ORD-2024-001",
        "cliente_id": "123456789",
        "producto": "SmartVision 55 pulgadas 4K",
        "estado": "En tránsito",
        "fecha_estimada_entrega": "25 de junio de 2026",
        "direccion_actual": "Calle 123 # 45-67, Bogotá"
    },
    "ORD-2025-001": {
        "numero_pedido": "ORD-2025-001",
        "cliente_id": "123456789",
        "producto": "Laptop Creator Pro",
        "estado": "Pendiente",
        "fecha_estimada_entrega": "30 de junio de 2026",
        "direccion_actual": "Calle 123 # 45-67, Bogotá"
    }
}

GARANTIAS = {
    "TV-001": {
        "producto_id": "TV-001",
        "producto_nombre": "SmartVision 55 pulgadas 4K",
        "fecha_compra": "2023-11-15",
        "meses_garantia": 12,
        "estado": "vigente",
        "condiciones": "Cubre fallas de fábrica en pantalla y placa principal. No cubre daños por líquidos o golpes."
    },
    "TV-002": {
        "producto_id": "TV-002",
        "producto_nombre": "UltraView 65 pulgadas OLED",
        "fecha_compra": "2022-01-10",
        "meses_garantia": 12,
        "estado": "vencida",
        "condiciones": "La garantía ha expirado. Se ofrece servicio técnico con costo."
    }
}

def actualizar_direccion(numero_pedido: str, nueva_direccion: str) -> dict:
    if numero_pedido not in PEDIDOS:
        return {"success": False, "mensaje": f"El pedido {numero_pedido} no existe."}
    PEDIDOS[numero_pedido]["direccion_actual"] = nueva_direccion
    return {"success": True, "mensaje": f"Dirección actualizada para {numero_pedido}."}