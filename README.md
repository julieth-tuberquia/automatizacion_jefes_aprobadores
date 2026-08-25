# Proyecto: Cruzar Jefes y Colaboradores

## 📋 Descripción General

Sistema modular en Python para procesar, validar y cruzar datos de colaboradores activos con sus respectivos jefes aprovadores. El proyecto integra datos de **SQL Server** y **SharePoint** (Excel) mediante autenticación Azure MSAL, realiza normalización de identificaciones y usa **fuzzy matching** para asociar colaboradores con jefes.

### Flujo Principal
1. Consulta colaboradores desde SQL Server
2. Autentica en SharePoint y descarga Excel con datos de activos y jefes
3. Normaliza identificaciones (cédulas)
4. Filtra colaboradores activos (Colombia)
5. Realiza matching inteligente (fuzzy) para asignar jefes
6. Genera 3 archivos Excel de salida

---

## 🗂️ Estructura del Proyecto

```
JEFES/
├── cruzar_jefes.py           # Lanzador principal (punto de entrada)
├── requirements.txt           # Dependencias Python
├── README.md                  # Este archivo
│
└── jefes/                     # Paquete modular (código en español)
    ├── __init__.py            # Exporta módulos
    ├── conexion_sql.py        # Módulo: conexión SQL Server
    ├── autenticacion_sharepoint.py  # Módulo: autenticación MSAL + descarga SharePoint
    ├── lectura_excel.py       # Módulo: lectura y filtrado de hojas Excel
    ├── normalizacion.py       # Módulo: normalización de identificaciones
    ├── fuzzy_busqueda.py      # Módulo: búsqueda inteligente de jefes
    └── main.py                # Módulo: orquesta el proceso completo
```

---

## 📦 Dependencias

```
pandas              # Procesamiento de datos
openpyxl            # Lectura/escritura de Excel
pyodbc              # Conexión a SQL Server
msal                # Autenticación Azure (flujo de dispositivo)
requests            # Descarga de archivos HTTP
rapidfuzz           # Fuzzy matching para búsqueda de jefes
```

### Instalación

```bash
pip install -r requirements.txt
```

---

## 🚀 Cómo Ejecutar

### Opción 1: Desde el lanzador principal
```bash
python cruzar_jefes.py
```

### Opción 2: Desde el módulo main directamente
```bash
python -m jefes.main
```

---

## 📚 Módulos y Funciones

### 1️⃣ **conexion_sql.py** — Conexión a SQL Server
**Función:** `obtener_colaboradores() → pd.DataFrame`
- Conecta a SQL Server con autenticación Windows
- Consulta datos de colaboradores del día más reciente
- Retorna DataFrame con todos los registros

**Parámetros de conexión:**
- Servidor: `DATAWAREHOUSE`
- BD: `DW_GH_STAGE`
- Tabla: `ListaActualizacionDatos`

---

### 2️⃣ **autenticacion_sharepoint.py** — Autenticación MSAL + Descarga
**Funciones:**
- `autenticar_ms(tenant, client_id) → dict` — Flujo de dispositivo MSAL, retorna token
- `descargar_excel_desde_sharepoint(url, token) → io.BytesIO` — Descarga archivo SharePoint en memoria

**Detalles:**
- Usa flujo de dispositivo (sin credenciales interactivas)
- Descarga por chunks para manejar archivos grandes
- Valida que el contenido sea Excel (no HTML)

---

### 3️⃣ **lectura_excel.py** — Lectura y Filtrado
**Funciones:**
- `leer_planta_activa(archivo_bytes) → (DataFrame, list)` — Lee hoja `Planta_Activa`, filtra Colombia, extrae cédulas activas
- `leer_jefes_aprobadores(archivo_bytes) → DataFrame` — Lee hoja `Jefes_Aprobadores`

**Lógica:**
- Detecta automáticamente columna de cédula (múltiples nombres posibles)
- Filtra país = "COLOMBIA"
- Normaliza cédulas

---

### 4️⃣ **normalizacion.py** — Normalización de Identificaciones
**Funciones:**
- `normalizar_identificacion(valor) → str` — Normaliza una cédula:
  - Elimina espacios, puntos, guiones
  - Convierte decimales a enteros
  - Retorna `None` si está vacía
- `normalizar_lista(lista) → list` — Normaliza una lista de cédulas

**Ejemplo:**
```python
normalizar_identificacion("123.456.789-0") → "123456789"
normalizar_identificacion("1234567890.0") → "1234567890"
```

---

### 5️⃣ **fuzzy_busqueda.py** — Búsqueda Inteligente
**Funciones:**
- `construir_lista_jefes(jefes_df, colaboradores_df) → list` — Combina jefes de Excel + jefes en SQL
- `crear_buscar_jefe(lista_jefes, umbral=65) → function` — Retorna función que busca jefes con fuzzy matching

**Lógica:**
- Token-based fuzzy matching (RapidFuzz)
- Umbral de similitud: 65% (configurable)
- Maneja nombres con espacios y variaciones

---

### 6️⃣ **main.py** — Orquestador Principal
**Función:** `run(download_url, salida_base) → None`
- Ejecuta todo el flujo
- **Parámetros:**
  - `download_url`: URL del Excel en SharePoint (default: Planta_Activa_Analitico.xlsx)
  - `salida_base`: Carpeta de salida (default: `C:\Users\aprendizpeoplea2\Desktop`)

**Salidas:** 3 archivos Excel
1. `Jefes_y_Colaboradores.xlsx` — Principal (todas las columnas)
2. `Colaboradores_por_Jefe.xlsx` — Resumen: conteo por jefe
3. `Sin_Jefe.xlsx` — Colaboradores sin jefe asignado (validación)

---

## 🔧 Flujo Detallado de Ejecución

```
1. obtener_colaboradores() 
   ↓ [DataFrame SQL]
2. autenticar_ms() → descargar_excel_desde_sharepoint()
   ↓ [BytesIO con Excel]
3. leer_planta_activa() → [cedulas_activas]
4. leer_jefes_aprobadores() → [jefes DataFrame]
5. Normalizar cédulas SQL ↔ Cédulas activas
   ↓ [Validar intersección]
6. Construir lista combinada de jefes
7. Fuzzy matching: asignar jefe a cada colaborador
   ↓ [JEFE_OFICIAL]
8. Generar 3 Excel de salida
```

---

## 📊 Estructura de Datos - Excel de Salida Principal

**Jefes_y_Colaboradores.xlsx**
| JEFE_OFICIAL | CEDULATEXTO | NOMBRECOMPLETO | CARGO |
|---|---|---|---|
| JUAN PEREZ | 123456789 | MARIA GARCIA | Desarrollador |
| JUAN PEREZ | 987654321 | CARLOS LOPEZ | QA |
| MARIA GARCIA | 555666777 | PEDRO MARTINEZ | Senior Dev |

---

## ⚠️ Consideraciones y Validaciones

### Conexión SQL
- Requiere **Windows Authentication** en máquina corporativa
- Servidor: `DATAWAREHOUSE`
- Tabla debe tener columna `CEDULATEXTO`

### Autenticación SharePoint
- Flujo de dispositivo: requiere autenticación manual en navegador
- Token válido ~1 hora
- URL del Excel debe ser accesible con las credenciales

### Validaciones Críticas
- ✅ Intersección de cédulas SQL vs Activas (error si = 0)
- ✅ Columnas requeridas en SQL y Excel
- ✅ Archivo descargado es Excel (no HTML)
- ✅ Resultado final no vacío

---

## 🎯 Casos de Uso

### Caso 1: Validación de Datos
```python
from jefes.main import run
run()  # Ejecuta con defaults
```

### Caso 2: Cambiar URL o carpeta de salida
```python
from jefes.main import run
run(
    download_url="https://...otra_url.xlsx",
    salida_base=r"C:\outputs"
)
```

### Caso 3: Usar un módulo específico
```python
from jefes.normalizacion import normalizar_identificacion
cedula = normalizar_identificacion("123.456.789-0")
print(cedula)  # → "123456789"
```

---

## 🔍 Troubleshooting

| Error | Causa | Solución |
|---|---|---|
| `No se encontró columna 'Pais'` | Excel estructura diferente | Validar hoja Planta_Activa tiene columna "Pais" |
| `No hay coincidencias` (intersección=0) | Cédulas no coinciden | Revisar formato y normalización |
| `No se pudo cargar el archivo` | Error HTTP en SharePoint | Validar URL, token expirado, permisos |
| `No se encontró columna 'CEDULATEXTO'` | SQL estructura cambió | Validar nombre columna en tabla SQL |

---

## 📝 Notas Técnicas

- **Fuzzy Matching:** RapidFuzz con scorer `token_sort_ratio` para comparar nombres con variaciones
- **Normalización:** Maneja múltiples formatos de cédula (con puntos, guiones, decimales)
- **Descarga Streaming:** Descarga Excel por chunks para evitar problemas de memoria con archivos grandes
- **Imports Relativos:** El paquete usa imports relativos (`from .modulo import`); ejecutar siempre desde raíz o con `python -m`

---

## 👨‍💼 Contacto / Soporte

Para preguntas sobre la estructura modular o ajustes:
- Revisar docstrings de cada módulo
- Consultar ejemplos en `jefes/main.py`
- Validar logs de salida (print statements en cada paso)

---

## 📄 Licencia

Proyecto interno — Grupo Uribé

**Versión:** 1.0 (Modular)  
**Última actualización:** Julio 2026
