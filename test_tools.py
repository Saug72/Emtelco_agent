import mock_data
from tools import (
    validar_y_registrar_cliente,
    consultar_catalogo,
    comparar_productos,
    consultar_estado_pedido,
    actualizar_direccion_entrega,
    gestionar_garantia,
)


class TestValidarYRegistrarCliente:
    def test_registro_exitoso(self):
        resultado = validar_y_registrar_cliente.invoke({
            "identificacion": "9876543210",
            "nombre_completo": "María García",
            "telefono": "3009876543",
            "correo": "maria@test.com",
        })
        assert "éxito" in resultado.lower() or "registrado" in resultado.lower()
        assert "9876543210" in mock_data.CLIENTES

    def test_rechaza_id_corto(self):
        resultado = validar_y_registrar_cliente.invoke({
            "identificacion": "123",
            "nombre_completo": "Juan Pérez",
            "telefono": "3001234567",
            "correo": "juan@test.com",
        })
        assert "error" in resultado.lower()

    def test_rechaza_id_largo(self):
        resultado = validar_y_registrar_cliente.invoke({
            "identificacion": "123456789012",
            "nombre_completo": "Juan Pérez",
            "telefono": "3001234567",
            "correo": "juan@test.com",
        })
        assert "error" in resultado.lower()

    def test_rechaza_id_no_numerico(self):
        resultado = validar_y_registrar_cliente.invoke({
            "identificacion": "abc12345",
            "nombre_completo": "Juan Pérez",
            "telefono": "3001234567",
            "correo": "juan@test.com",
        })
        assert "error" in resultado.lower()

    def test_rechaza_nombre_con_numeros(self):
        resultado = validar_y_registrar_cliente.invoke({
            "identificacion": "5678",
            "nombre_completo": "Juan123",
            "telefono": "3001234567",
            "correo": "juan@test.com",
        })
        assert "error" in resultado.lower()

    def test_rechaza_nombre_vacio(self):
        resultado = validar_y_registrar_cliente.invoke({
            "identificacion": "5678",
            "nombre_completo": "",
            "telefono": "3001234567",
            "correo": "juan@test.com",
        })
        assert "error" in resultado.lower()

    def test_rechaza_telefono_inicia_con_5(self):
        resultado = validar_y_registrar_cliente.invoke({
            "identificacion": "1234",
            "nombre_completo": "Juan Pérez",
            "telefono": "5001234567",
            "correo": "juan@test.com",
        })
        assert "error" in resultado.lower()

    def test_rechaza_telefono_muy_corto(self):
        resultado = validar_y_registrar_cliente.invoke({
            "identificacion": "1234",
            "nombre_completo": "Juan Pérez",
            "telefono": "300123456",
            "correo": "juan@test.com",
        })
        assert "error" in resultado.lower()

    def test_rechaza_correo_sin_arroba(self):
        resultado = validar_y_registrar_cliente.invoke({
            "identificacion": "1234",
            "nombre_completo": "Juan Pérez",
            "telefono": "3001234567",
            "correo": "correo-invalido",
        })
        assert "error" in resultado.lower()

    def test_rechaza_registro_duplicado(self):
        validar_y_registrar_cliente.invoke({
            "identificacion": "9999",
            "nombre_completo": "Ana López",
            "telefono": "3111111111",
            "correo": "ana@test.com",
        })
        resultado = validar_y_registrar_cliente.invoke({
            "identificacion": "9999",
            "nombre_completo": "Ana López",
            "telefono": "3111111111",
            "correo": "ana@test.com",
        })
        assert "error" in resultado.lower()
        assert "ya existe" in resultado.lower() or "ya está" in resultado.lower()


class TestConsultarCatalogo:
    def test_sin_filtros_devuelve_todo(self):
        resultado = consultar_catalogo.invoke({})
        assert "LAP-001" in resultado
        assert "TV-001" in resultado
        assert "CEL-001" in resultado

    def test_filtro_por_categoria(self):
        resultado = consultar_catalogo.invoke({"categoria": "celular"})
        assert "CEL-001" in resultado or "CEL-002" in resultado
        assert "LAP-" not in resultado

    def test_filtro_por_presupuesto(self):
        resultado = consultar_catalogo.invoke({"presupuesto_max": 2000000})
        assert "LAP-001" not in resultado
        assert "TV-001" in resultado

    def test_filtro_por_uso(self):
        resultado = consultar_catalogo.invoke({"uso_recomendado": "diseño gráfico"})
        assert "Creator Pro" in resultado

    def test_sin_resultados(self):
        resultado = consultar_catalogo.invoke({"categoria": "inexistente"})
        assert "No se encontraron" in resultado


class TestCompararProductos:
    def test_compara_productos_existentes(self):
        resultado = comparar_productos.invoke({"lista_ids": ["LAP-001", "TV-001"]})
        assert "LAP-001" in resultado
        assert "TV-001" in resultado

    def test_ids_inexistentes(self):
        resultado = comparar_productos.invoke({"lista_ids": ["INVALIDO"]})
        assert "No se encontraron" in resultado

    def test_lista_vacia(self):
        resultado = comparar_productos.invoke({"lista_ids": []})
        assert "No se encontraron" in resultado


class TestConsultarEstadoPedido:
    def test_por_numero_pedido(self):
        resultado = consultar_estado_pedido.invoke({"identificador": "ORD-2024-001"})
        assert "En tránsito" in resultado
        assert "SmartVision" in resultado

    def test_por_id_cliente(self):
        resultado = consultar_estado_pedido.invoke({"identificador": "123456789"})
        assert "En tránsito" in resultado or "Pendiente" in resultado

    def test_no_encontrado(self):
        resultado = consultar_estado_pedido.invoke({"identificador": "NO_EXISTE"})
        assert "No se encontraron" in resultado


class TestActualizarDireccionEntrega:
    def test_actualizacion_exitosa(self):
        resultado = actualizar_direccion_entrega.invoke({
            "numero_pedido": "ORD-2024-001",
            "nueva_direccion": "Carrera 10 # 20-30, Medellín",
        })
        assert "actualizada" in resultado.lower()
        assert mock_data.PEDIDOS["ORD-2024-001"]["direccion_actual"] == "Carrera 10 # 20-30, Medellín"

    def test_pedido_no_existe(self):
        resultado = actualizar_direccion_entrega.invoke({
            "numero_pedido": "NO_EXISTE",
            "nueva_direccion": "Calle 1 # 2-3",
        })
        assert "error" in resultado.lower()


class TestGestionarGarantia:
    def test_garantia_vigente(self):
        resultado = gestionar_garantia.invoke({
            "producto_id": "TV-001",
            "descripcion_falla": "La pantalla parpadea",
        })
        assert "vigente" in resultado.lower() or "TKT-" in resultado

    def test_garantia_vencida(self):
        resultado = gestionar_garantia.invoke({
            "producto_id": "TV-002",
            "descripcion_falla": "No enciende",
        })
        assert "vencida" in resultado.lower() or "venció" in resultado.lower()

    def test_escala_por_golpe(self):
        resultado = gestionar_garantia.invoke({
            "producto_id": "TV-001",
            "descripcion_falla": "Recibió un golpe y no enciende",
        })
        assert "humano" in resultado.lower() or "asesor" in resultado.lower()

    def test_escala_por_liquido(self):
        resultado = gestionar_garantia.invoke({
            "producto_id": "TV-001",
            "descripcion_falla": "Se le cayó liquido encima",
        })
        assert "asesor" in resultado.lower() or "humano" in resultado.lower()

    def test_fallback_nombre(self):
        resultado = gestionar_garantia.invoke({
            "producto_id": "SmartVision 55 pulgadas 4K",
            "descripcion_falla": "No funciona",
        })
        assert "vigente" in resultado.lower() or "TKT-" in resultado

    def test_producto_sin_garantia(self):
        resultado = gestionar_garantia.invoke({
            "producto_id": "NO_EXISTE",
            "descripcion_falla": "Falla",
        })
        assert "No se encontró" in resultado
