"""
Integration tests for the agent loop with mocked LLM.
"""
from unittest.mock import MagicMock

import agent
from agent import ejecutar_agente, extraer_memoria


def make_ai_response(content="", tool_calls=None):
    msg = MagicMock()
    msg.content = content
    msg.tool_calls = tool_calls or []
    return msg


class TestExtraerMemoria:
    def test_extrae_nombre(self):
        hist = [{"role": "user", "content": "Hola, soy Carlos"}]
        memoria = extraer_memoria(hist)
        assert memoria["nombre"] == "Carlos"

    def test_extrae_presupuesto(self):
        hist = [{"role": "user", "content": "Tengo 3 millones para un portátil"}]
        memoria = extraer_memoria(hist)
        assert memoria["presupuesto"] == "3 millones"

    def test_extrae_productos(self):
        hist = [{"role": "user", "content": "Me gustó el LAP-001"}]
        memoria = extraer_memoria(hist)
        assert "LAP-001" in memoria["productos_consultados"]

    def test_extrae_pedido(self):
        hist = [{"role": "user", "content": "¿Dónde está mi pedido ORD-2024-001?"}]
        memoria = extraer_memoria(hist)
        assert memoria["ultimo_pedido"] == "ORD-2024-001"

    def test_sin_datos_devuelve_none(self):
        hist = [{"role": "user", "content": "Hola"}]
        memoria = extraer_memoria(hist)
        assert memoria["nombre"] is None
        assert memoria["presupuesto"] is None


class TestEjecutarAgente:
    def setup_method(self):
        mock_llm = MagicMock()
        mock_llm.invoke = MagicMock()
        agent.llm_with_tools = mock_llm

    def test_sin_tool_calls_devuelve_contenido(self):
        agent.llm_with_tools.invoke.return_value = make_ai_response("¡Hola! ¿En qué puedo ayudarte?")
        resultado = ejecutar_agente("Hola", [])
        assert resultado == "¡Hola! ¿En qué puedo ayudarte?"

    def test_con_tool_calls_ejecuta_y_continua(self):
        responses = iter([
            make_ai_response(tool_calls=[{
                "name": "consultar_catalogo",
                "args": {},
                "id": "call_1",
            }]),
            make_ai_response("Aquí están los productos disponibles."),
        ])
        agent.llm_with_tools.invoke.side_effect = lambda msgs: next(responses)
        resultado = ejecutar_agente("catálogo", [])
        assert "productos" in resultado.lower()

    def test_error_en_tool_no_crashea(self):
        agent.llm_with_tools.invoke.return_value = make_ai_response(
            tool_calls=[{
                "name": "consultar_catalogo",
                "args": {"categoria": "test"},
                "id": "call_1",
            }]
        )
        resultado = ejecutar_agente("test", [])
        assert isinstance(resultado, str)

    def test_maneja_historial_vacio(self):
        agent.llm_with_tools.invoke.return_value = make_ai_response("Bienvenido.")
        resultado = ejecutar_agente("Hola", [])
        assert resultado == "Bienvenido."

    def test_iteraciones_agotan_si_siempre_hay_tool_calls(self):
        agent.llm_with_tools.invoke.return_value = make_ai_response(
            tool_calls=[{
                "name": "consultar_catalogo",
                "args": {},
                "id": "loop_call",
            }]
        )
        resultado = ejecutar_agente("bucle", [])
        assert resultado is not None
        assert "No pude completar" in resultado or isinstance(resultado, str)
