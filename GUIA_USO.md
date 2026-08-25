# 📘 Guía Práctica de Uso - JEFES

## 1️⃣ Instalación Inicial

### Requisitos Previos
- Python 3.8+
- Acceso a SQL Server (DATAWAREHOUSE) con Windows Auth
- Acceso a SharePoint (Grupo Uribé)
- Navegador para autenticación MSAL

### Pasos de Instalación

**Paso 1: Clonar o descargar el proyecto**
```bash
cd C:\Users\aprendizpeoplea2\Desktop\JEFES
```

**Paso 2: Crear entorno virtual (recomendado)**
```bash
python -m venv venv
venv\Scripts\activate
```

**Paso 3: Instalar dependencias**
```bash
pip install -r requirements.txt
```

**Verificar instalación:**
```bash
python -c "import pandas, pyodbc, msal, requests, rapidfuzz; print('✓ Todas las dependencias instaladas')"
```

---

## 2️⃣ Ejecución Básica

### Opción A: Ejecutar con defaults (RECOMENDADO)
```bash
python cruzar_jefes.py
```

**Qué sucede:**
1. Consulta SQL Server
2. Abre navegador para autenticación (confirma el código de dispositivo)
3. Descarga Excel de SharePoint
4. Procesa datos
5. Genera 3 archivos en `C:\Users\aprendizpeoplea2\Desktop\`

**Tiempo esperado:** 2-5 minutos

### Opción B: Ejecutar como módulo
```bash
python -m jefes.main
```

### Opción C: Ejecutar con parámetros personalizados
```bash
python -c "
from jefes.main import run
run(
    download_url='https://...otra-url.xlsx',
    salida_base=r'C:\mis_outputs'
)
"
```

---

## 3️⃣ Interpretar Resultados

### 📊 Archivo 1: Jefes_y_Colaboradores.xlsx (PRINCIPAL)

**Estructura:**
```
Columnas: JEFE_OFICIAL | CEDULATEXTO | NOMBRECOMPLETO | CARGO
Filas: 1000+ colaboradores
Orden: Alfabético por jefe, luego por nombre
```

**Ejemplo:**
```
JEFE_OFICIAL         CEDULATEXTO  NOMBRECOMPLETO    CARGO
CARLOS LOPEZ         123456789    ANA MARTINEZ      Desarrollador
CARLOS LOPEZ         234567890    DIEGO SANCHEZ     QA
JAIME HERNANDEZ      345678901    LAURA GOMEZ       Product Manager
JAIME HERNANDEZ      456789012    MARCOS RUIZ       Senior Dev
JUAN PEREZ           567890123    FERNANDA SILVA    UX Designer
```

**Qué validar:**
- ✓ Todos tienen JEFE_OFICIAL (no vacíos)
- ✓ Cédulas tienen formato normalizado (sin puntos)
- ✓ Nombres están completos
- ✓ Total de filas = colaboradores activos

---

### 📈 Archivo 2: Colaboradores_por_Jefe.xlsx (RESUMEN)

**Estructura:**
```
Columnas: JEFE_OFICIAL | TOTAL_COLABORADORES
Filas: ~150-200 jefes únicos
Orden: Mayor a menor cantidad
```

**Ejemplo:**
```
JEFE_OFICIAL         TOTAL_COLABORADORES
CARLOS LOPEZ         87
JAIME HERNANDEZ      76
JUAN PEREZ           65
MARIA GARCIA         54
...
```

**Usos:**
- 📊 Gráficos de distribución
- 📋 Balance de carga
- 👥 Análisis de equipos

---

### ⚠️ Archivo 3: Sin_Jefe.xlsx (VALIDACIÓN/CONTROL)

**Estructura:**
```
Columnas: NOMBRECOMPLETO | JEFECOLABORADOR
Filas: Colaboradores sin match
```

**Ejemplo:**
```
NOMBRECOMPLETO           JEFECOLABORADOR
PEDRO FERNANDEZ          JEFE_INEXISTENTE_XYZ
SOFIA MARTINEZ           [NULL/vacío]
ANDRES RAMIREZ           JEFE123
```

**Acciones necesarias:**
1. Revisar si JEFECOLABORADOR está mal escrito
2. Validar en hoja "Jefes_Aprobadores" del Excel
3. Actualizar SQL si el jefe no existe
4. Re-ejecutar proceso

---

## 4️⃣ Casos de Uso Comunes

### Caso 1: Ejecutar por primera vez
```bash
python cruzar_jefes.py
# → Genera archivos → Valida Sin_Jefe.xlsx → Listo
```

### Caso 2: Actualizar datos diariamente (vía Task Scheduler)
**Windows Task Scheduler:**
```
Trigger: Diariamente a las 8:00 AM
Action: C:\Python310\python.exe C:\JEFES\cruzar_jefes.py
Working dir: C:\JEFES
```

### Caso 3: Solo normalizar cédulas (ejemplo programático)
```python
from jefes.normalizacion import normalizar_identificacion, normalizar_lista

# Una cédula
cedula = normalizar_identificacion("123.456.789-0")
print(cedula)  # → "123456789"

# Lista de cédulas
cedulas = ["123.456", "234.567-8", "3456789.0"]
normalizadas = normalizar_lista(cedulas)
print(normalizadas)  # → ["123456", "2345678", "3456789"]
```

### Caso 4: Buscar un jefe específico (fuzzy matching)
```python
from jefes.fuzzy_busqueda import crear_buscar_jefe

lista_jefes = ["JUAN PEREZ", "MARIA GARCIA", "CARLOS LOPEZ"]
buscar = crear_buscar_jefe(lista_jefes, umbral=60)

# Prueba diferentes variaciones
print(buscar("juan perez"))        # → JUAN PEREZ (100%)
print(buscar("JUAN P"))            # → JUAN PEREZ (~80%)
print(buscar("juan p"))            # → JUAN PEREZ (~80%)
print(buscar("xyz"))               # → None (no coincide)
```

### Caso 5: Integrar en tu propio script
```python
from jefes.conexion_sql import obtener_colaboradores
from jefes.normalizacion import normalizar_identificacion

# Traer colaboradores
df = obtener_colaboradores()
print(f"Total: {len(df)} colaboradores")

# Normalizar cédula
df['CEDULATEXTO_NORM'] = df['CEDULATEXTO'].apply(normalizar_identificacion)
print(df[['CEDULATEXTO', 'CEDULATEXTO_NORM']].head())
```

### Caso 6: Cambiar umbral de fuzzy matching
```python
from jefes.fuzzy_busqueda import crear_buscar_jefe

lista_jefes = ["JUAN PEREZ", "MARIA GARCIA"]

# Umbral bajo (más permisivo): aceptan coincidencias parciales
buscar_bajo = crear_buscar_jefe(lista_jefes, umbral=50)
print(buscar_bajo("john"))  # Podría coincidir

# Umbral alto (más estricto): solo coincidencias cercanas
buscar_alto = crear_buscar_jefe(lista_jefes, umbral=90)
print(buscar_alto("juan perez"))  # Solo coincidencias perfectas
```

---

## 5️⃣ Troubleshooting - Errores Comunes

### ❌ Error: "No se encontró la columna 'Pais'"
**Causa:** Estructura de Excel cambió  
**Solución:**
1. Abre el Excel manualmente
2. Verifica que la hoja se llama "Planta_Activa"
3. Busca la columna de país (puede ser "País", "PAIS", "Country")
4. Actualiza el código en `lectura_excel.py` si es necesario

### ❌ Error: "No hay coincidencias entre las cédulas"
**Causa:** Formato diferente entre SQL y Excel  
**Solución:**
```python
# Verificar formato en SQL
from jefes.conexion_sql import obtener_colaboradores
df = obtener_colaboradores()
print(df['CEDULATEXTO'].head(10))  # Ver ejemplo

# Verificar formato en Excel
import pandas as pd
excel = pd.read_excel('Planta_Activa_Analitico.xlsx', sheet_name='Planta_Activa')
print(excel['Cedula'].head(10))  # Ver columna de cédula
```

### ❌ Error: "No se pudo cargar el archivo"
**Causa:** Problema con URL o autenticación  
**Solución:**
1. Valida que la URL sea correcta
2. Verifica que el archivo exista en SharePoint
3. Abre el navegador y accede manualmente
4. Revisa que el token MSAL sea válido (re-autentica)

### ❌ Error: "No se encontró la columna 'CEDULATEXTO' en SQL"
**Causa:** Nombre de columna diferente en la tabla  
**Solución:**
1. Conecta a SQL Server con Management Studio
2. Query: `SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME = 'ListaActualizacionDatos'`
3. Busca el nombre exacto de la columna de cédula
4. Actualiza `conexion_sql.py` o `lectura_excel.py`

### ❌ Error: "RuntimeError: El resultado final quedó vacío"
**Causa:** Todos los colaboradores fueron filtrados  
**Solución:**
1. Revisa el archivo "Sin_Jefe.xlsx"
2. Valida que hay datos en ambas fuentes
3. Revisa logs (print statements)
4. Baja el umbral de fuzzy matching (en `fuzzy_busqueda.py`)

---

## 6️⃣ Verificación Post-Ejecución

### Checklist
- [ ] Se generaron 3 archivos Excel
- [ ] `Jefes_y_Colaboradores.xlsx` tiene datos
- [ ] Todas las columnas están presentes
- [ ] No hay filas completamente vacías
- [ ] `Sin_Jefe.xlsx` tiene pocos registros (validación)
- [ ] Nombres y cédulas son legibles

### Validación Rápida en Excel
```excel
// En Jefes_y_Colaboradores.xlsx

// Contar registros con jefe
=COUNTIF(A:A, "<>")

// Encontrar vacíos
=COUNTIF(A:A, "")

// Verificar cédulas sin puntos
=SUMPRODUCT((LEN(C:C)-LEN(SUBSTITUTE(C:C,".","")))>0)
```

---

## 7️⃣ Optimizaciones y Rendimiento

### Para Archivos Grandes (>10,000 colaboradores)
```python
# En jefes/main.py, aumentar timeout y ajustar chunks
from jefes.autenticacion_sharepoint import descargar_excel_desde_sharepoint

# Descargar con timeout mayor
archivo_bytes = descargar_excel_desde_sharepoint(
    download_url, 
    token, 
    timeout=300  # 5 minutos
)
```

### Para Fuzzy Matching Lento
```python
# Reducir lista de jefes si es muy grande
from jefes.fuzzy_busqueda import crear_buscar_jefe

# Inicialmente: ~200 jefes
# Si es lento, filtrar solo jefes activos:
lista_jefes_filtrada = [j for j in lista_jefes if j != "DESCONOCIDO"]
buscar = crear_buscar_jefe(lista_jefes_filtrada, umbral=65)
```

### Para Excel de Salida Rápido
```python
# Usar openpyxl con parámetros de rendimiento
import openpyxl
wb = openpyxl.load_workbook('Jefes_y_Colaboradores.xlsx')
# Ya optimizado en el código actual
```

---

## 8️⃣ Ejemplos de Análisis Post-Proceso

### Análisis 1: Distribución por Jefe
```python
import pandas as pd

df = pd.read_excel('Colaboradores_por_Jefe.xlsx')
print(df.describe())
# Max colaboradores por jefe
print(df['TOTAL_COLABORADORES'].max())
# Promedio
print(df['TOTAL_COLABORADORES'].mean())
```

### Análisis 2: Encontrar cargos sin jefe
```python
import pandas as pd

df = pd.read_excel('Jefes_y_Colaboradores.xlsx')
sin_jefe = df[df['JEFE_OFICIAL'].isna()]
print(f"Cargos sin jefe: {sin_jefe['CARGO'].unique()}")
```

### Análisis 3: Cambios desde última ejecución
```python
import pandas as pd
from datetime import datetime

# Comparar con ejecución anterior
df_actual = pd.read_excel('Jefes_y_Colaboradores.xlsx')
df_anterior = pd.read_excel('backup/Jefes_y_Colaboradores_backup.xlsx')

# Nuevos colaboradores
nuevos = df_actual[~df_actual['CEDULATEXTO'].isin(df_anterior['CEDULATEXTO'])]
print(f"Nuevos: {len(nuevos)}")

# Cambios de jefe
cambios = pd.merge(
    df_actual, df_anterior, 
    on='CEDULATEXTO', 
    suffixes=('_actual', '_anterior')
)
cambios = cambios[cambios['JEFE_OFICIAL_actual'] != cambios['JEFE_OFICIAL_anterior']]
print(f"Cambios de jefe: {len(cambios)}")
```

---

## 9️⃣ Contacto y Soporte

**Preguntas técnicas:** Consultar docstrings en cada módulo  
**Errores:** Verificar logs (print statements) en terminal  
**Cambios de estructura:** Revisar [ARQUITECTURA.md](ARQUITECTURA.md)  
**Uso avanzado:** Ver ejemplos en [README.md](README.md)

---

**Guía de Uso — Versión 1.0 | Julio 2026**
