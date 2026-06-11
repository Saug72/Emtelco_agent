# ⚡ Agente de Retail Electrónico — Asistente Virtual Inteligente

Agente conversacional impulsado por **LangChain + LLM local (Ollama) o cloud (Groq)** que funciona como asistente virtual para una tienda de retail tecnológico. Atiende consultas de **ventas**, **pedidos**, **garantías** y **registro de clientes** con memoria de sesión y escalamiento a humano cuando el caso lo requiere.

---

## 🧠 Arquitectura

```
app.py (Streamlit UI) → agent.py (loop del agente) → tools.py (6 herramientas)
                                                          ↓
                                                   mock_data.py (datos en memoria)
```

### Flujo de ejecución

1. El usuario envía un mensaje desde la UI de Streamlit
2. `app.py` lo pasa a `agent.py:ejecutar_agente()` junto con el historial
3. El LLM recibe el `SystemMessage` + historial + mensaje actual
4. Si el LLM decide llamar una herramienta, se ejecuta y el resultado se retroalimenta como `ToolMessage`
5. El ciclo se repite hasta que el LLM responde sin tool calls (máx. 5 iteraciones)
6. La respuesta se muestra en el chat y la memoria lateral se actualiza

---

## 🚀 Requisitos

- **Python 3.10+**
- **Ollama** (local) O una **cuenta en Groq** (cloud)

## 🔧 Instalación

```bash
# 1. Clonar el repositorio
git clone <repo-url>
cd agent

# 2. Crear y activar entorno virtual
python -m venv venv
source venv/bin/activate   # Linux/Mac
# venv\Scripts\activate    # Windows

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar variables de entorno
cp .env.example .env
# Editar .env según el proveedor que quieras usar
```

### Opción A: Ollama (local, recomendado para desarrollo)

```bash
# Instalar Ollama: https://ollama.ai
curl -fsSL https://ollama.com/install.sh | sh   # Linux/Mac
# Descargar el modelo
ollama pull qwen2.5:7b-instruct-q4_K_M
```

En `.env` asegúrate de tener:
```
LLM_PROVIDER=ollama
OLLAMA_MODEL=qwen2.5:7b-instruct-q4_K_M
OLLAMA_BASE_URL=http://localhost:11434
```

### Opción B: Groq (cloud, no necesita GPU)

1. Crea una cuenta gratis en [console.groq.com](https://console.groq.com)
2. Genera una API Key
3. En `.env` configura:
```
LLM_PROVIDER=groq
GROQ_API_KEY=gsk_tu_api_key_aqui
GROQ_MODEL=llama-3.3-70b-versatile
```

## ▶️ Ejecución

```bash
streamlit run app.py
```

Abrir en el navegador: `http://localhost:8501`

---

## ⚙️ Variables de entorno

| Variable | Default | Descripción |
|---|---|---|
| `LLM_PROVIDER` | `ollama` | Proveedor: `ollama` o `groq` |
| `OLLAMA_MODEL` | `qwen2.5:7b-instruct-q4_K_M` | Modelo de Ollama |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | URL de la API de Ollama |
| `GROQ_API_KEY` | — | API Key de Groq (obligatorio si usas Groq) |
| `GROQ_MODEL` | `llama-3.3-70b-versatile` | Modelo de Groq |

---

## 🛠️ Herramientas del agente (6)

### 1. `validar_y_registrar_cliente`
| Campo | Regla |
|---|---|
| `identificacion` | 4-11 dígitos numéricos |
| `nombre_completo` | Solo letras, espacios, tildes y ñ (1-100 chars) |
| `telefono` | 10 dígitos, inicia con 3 o 6 |
| `correo` | Debe contener `@`, mínimo 5 caracteres |

### 2. `consultar_catalogo(categoria, presupuesto_max, uso_recomendado)`
Filtra el catálogo. Todos los parámetros son opcionales.

### 3. `comparar_productos(lista_ids)`
Muestra especificaciones completas de 2+ productos lado a lado.

### 4. `consultar_estado_pedido(identificador)`
Busca por número de pedido (`ORD-*`) o ID de cliente.

### 5. `actualizar_direccion_entrega(numero_pedido, nueva_direccion)`
Actualiza la dirección de entrega de un pedido existente.

### 6. `gestionar_garantia(producto_id, descripcion_falla)`
Consulta garantía por ID o nombre del producto. Genera ticket `TKT-{random}`. Escala a humano automáticamente si la falla contiene palabras clave como golpe, líquido, agua, caída, pantalla rota, no enciende (con normalización de acentos).

---

## 📦 Datos de prueba

### Catálogo (6 productos)
| ID | Producto | Categoría | Precio |
|---|---|---|---|
| `LAP-001` | Laptop Creator Pro | Portátil | $4.800.000 |
| `LAP-002` | Laptop Office Basic | Portátil | $2.500.000 |
| `TV-001` | SmartVision 55" 4K | Televisor | $1.800.000 |
| `TV-002` | UltraView 65" OLED | Televisor | $5.500.000 |
| `CEL-001` | MobilePro X5 | Celular | $1.800.000 |
| `CEL-002` | MobilePro Z Lite | Celular | $950.000 |

### Pedidos
| Pedido | Producto | Estado | Cliente |
|---|---|---|---|
| `ORD-2024-001` | SmartVision 55" 4K | 🚚 En tránsito | 123456789 |
| `ORD-2025-001` | Laptop Creator Pro | ⏳ Pendiente | 123456789 |

### Garantías
| Producto | Estado |
|---|---|
| TV-001 (SmartVision 55") | ✅ Vigente |
| TV-002 (UltraView 65" OLED) | ❌ Vencida |

### Cliente preexistente
- **ID:** 123456789 — **Nombre:** Carlos Andrés Pérez — **Tipo:** Frecuente

---

## 💬 Escenarios de prueba

| Escenario | Prompt | Resultado esperado |
|---|---|---|
| 🛍️ **Venta consultiva** | *"Necesito un portátil para diseño gráfico por menos de 5 millones"* | Filtra catálogo, recomienda Laptop Creator Pro ($4.8M) |
| 📦 **Seguimiento de pedido** | *"¿Dónde está mi pedido 123456789?"* | Muestra ORD-2024-001 "En tránsito" |
| 📍 **Actualizar dirección** | *"Cambia la dirección de ORD-2024-001 a Carrera 10 #20-30"* | Dirección actualizada y confirmada |
| 🔧 **Garantía vigente + escalar** | *"Mi SmartVision tiene un golpe en la pantalla"* | Garantía vigente, genera ticket, escala a humano |
| 🔧 **Garantía vencida** | *"Mi UltraView 65 no enciende"* | Garantía vencida, ofrece servicio técnico con costo |
| 📱 **Comparar celulares** | *"Compara el CEL-001 y el CEL-002"* | Especificaciones lado a lado |
| 👤 **Registro de cliente** | *"Regístrate a María ID 98765, tel 3001112233, correo maria@test.com"* | Cliente registrado exitosamente |

---

## 🧪 Testing

39 pruebas deterministas — no requieren API key ni Ollama.

```bash
python -m pytest -v
```

| Archivo | Tipo | Cantidad |
|---|---|---|
| `test_tools.py` | Tests unitarios de herramientas | 29 |
| `test_agent_integration.py` | Tests de integración con LLM mockeado | 10 |

Los tests usan `conftest.py` con un fixture `autouse` que resetea `mock_data` entre cada prueba.

---

## 📁 Estructura del proyecto

```
agent/
├── app.py                    # Streamlit UI (chat, sidebar, ejemplos)
├── agent.py                  # Loop del agente + extracción de memoria
├── tools.py                  # 6 herramientas LangChain @tool
├── mock_data.py              # Datos de prueba en memoria
├── conftest.py               # Fixture de reset para tests
├── test_tools.py             # Tests unitarios de herramientas (29)
├── test_agent_integration.py # Tests de integración (10)
├── requirements.txt          # Dependencias Python
├── pytest.ini                # Configuración de pytest
├── .env.example              # Plantilla de variables de entorno
├── .gitignore
└── README.md
```

---

## 🧠 Memoria de sesión

El agente mantiene memoria contextual durante la conversación mostrada en la barra lateral:

- **Cliente:** Nombre extraído de frases como *"Soy Juan"*, *"Me llamo Juan"*
- **Presupuesto:** Detectado cuando el usuario menciona *"X millones"*
- **Productos consultados:** IDs de productos mencionados
- **Último pedido:** Número de pedido (`ORD-*`) referenciado

---

## 🎨 Interfaz de usuario

- Tema oscuro con glassmorphism y gradientes
- Sidebar con tarjetas de memoria, indicador de estado, info del modelo activo
- Pantalla de bienvenida con feature cards y botones de ejemplo rápido
- Mensajes con resaltado de precios, IDs, pedidos y tickets
- Responsive adaptable a móvil y escritorio

---

## 📋 Requisitos cumplidos (prueba técnica)

| # | Requisito | Estado |
|---|---|---|
| 1 | Registro de clientes con validación | ✅ |
| 2 | Consulta de catálogo | ✅ |
| 3 | Comparación de productos | ✅ |
| 4 | Consulta de estado de pedido | ✅ |
| 5 | Actualización de dirección de entrega | ✅ |
| 6 | Gestión de garantías y generación de tickets | ✅ |
| 7 | Escalamiento a humano en casos complejos | ✅ |
| 8 | Memoria de sesión (nombre, presupuesto, productos, pedidos) | ✅ |
| 9 | Escenarios de demostración (5+ ejemplos) | ✅ |
| 10 | Tests automatizados (29 unitarios + 10 integración) | ✅ |
