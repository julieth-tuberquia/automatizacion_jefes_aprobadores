# 🏗️ Arquitectura del Proyecto - JEFES

## Diagrama de Flujo - Arquitectura General

```
┌─────────────────────────────────────────────────────────────────────┐
│                     INICIO: cruzar_jefes.py                         │
│                    (Punto de entrada principal)                     │
└─────────────────────────────┬───────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      jefes/main.py (run)                            │
│                    Orquesta todo el proceso                         │
└─────────────────────────────┬───────────────────────────────────────┘
                              │
                    ┌─────────┼──────────┬──────────┐
                    │         │          │          │
                    ▼         ▼          ▼          ▼
         ┌──────────────────┐ ┌──────────────────┐  ┌──────────────────┐
         │conexion_sql.py   │ │autenticacion_    │  │lectura_excel.py  │
         │                  │ │sharepoint.py     │  │                  │
         │obtener_          │ │autenticar_ms()   │  │leer_planta_      │
         │colaboradores()   │ │descargar_excel_  │  │activa()          │
         │                  │ │desde_sharepoint()│  │leer_jefes_       │
         └────────┬─────────┘ └────────┬─────────┘  │aprobadores()     │
                  │                    │            └────────┬─────────┘
                  │        ┌───────────┘                     │
                  │        │             ┌───────────────────┘
                  ▼        ▼             ▼
         ┌──────────────────────────────────────────┐
         │    normalizacion.py                      │
         │  Normalizar identificaciones (cédulas)   │
         │                                          │
         │  - Elimina puntos, espacios, guiones     │
         │  - Convierte decimales a enteros         │
         └──────────────────┬───────────────────────┘
                            │
                            ▼
         ┌──────────────────────────────────────────┐
         │       Validación de Intersección         │
         │  ✓ SQL cédulas ∩ Cédulas Activas        │
         │  ✗ Si intersección = 0 → ERROR           │
         └──────────────────┬───────────────────────┘
                            │
                            ▼
         ┌──────────────────────────────────────────┐
         │       fuzzy_busqueda.py                  │
         │  1. Construir lista combinada de jefes   │
         │  2. Realizar fuzzy matching              │
         │     (RapidFuzz token_sort_ratio)         │
         └──────────────────┬───────────────────────┘
                            │
                            ▼
         ┌──────────────────────────────────────────┐
         │   Generar Salidas (3 archivos Excel)     │
         │                                          │
         │  1. Jefes_y_Colaboradores.xlsx           │
         │  2. Colaboradores_por_Jefe.xlsx          │
         │  3. Sin_Jefe.xlsx (validación)           │
         └──────────────────────────────────────────┘
```

---

## Arquitectura de Módulos

```
jefes/ (Paquete Python)
│
├── __init__.py
│   └─ Exporta todos los módulos
│
├── conexion_sql.py
│   ├─ obtener_colaboradores()
│   └─ Responsabilidad: Conexión SQL Server + consultas
│
├── autenticacion_sharepoint.py
│   ├─ autenticar_ms(tenant, client_id)
│   ├─ descargar_excel_desde_sharepoint(url, token)
│   └─ Responsabilidad: Autenticación MSAL + descargas HTTP
│
├── lectura_excel.py
│   ├─ leer_planta_activa(archivo_bytes)
│   ├─ leer_jefes_aprobadores(archivo_bytes)
│   └─ Responsabilidad: Lectura y filtrado de hojas Excel
│
├── normalizacion.py
│   ├─ normalizar_identificacion(valor)
│   ├─ normalizar_lista(lista)
│   └─ Responsabilidad: Normalización de datos (cédulas)
│
├── fuzzy_busqueda.py
│   ├─ construir_lista_jefes(jefes_df, colaboradores_df)
│   ├─ crear_buscar_jefe(lista_jefes, umbral)
│   └─ Responsabilidad: Búsqueda inteligente con fuzzy matching
│
└── main.py
    ├─ run(download_url, salida_base)
    └─ Responsabilidad: Orquestación de todo el proceso
```

---

## Flujo de Datos - Detailed

### 1️⃣ Entrada: SQL Server
```
SQL Server (DATAWAREHOUSE.DW_GH_STAGE)
         │
         └─→ ListaActualizacionDatos (últimas 24h)
             │
             ├─ CEDULATEXTO (identificación)
             ├─ NOMBRECOMPLETO
             ├─ CARGO
             ├─ JEFECOLABORADOR
             └─ Modificado (timestamp)
```

### 2️⃣ Entrada: SharePoint Excel
```
SharePoint: Planta_Activa_Analitico.xlsx
         │
         ├─→ Hoja: "Planta_Activa"
         │   ├─ Cedula/Cédula/DOCUMENTO
         │   ├─ Pais
         │   └─ [Otros campos]
         │
         └─→ Hoja: "Jefes_Aprobadores"
             └─ NOMBRE (jefes autorizados)
```

### 3️⃣ Procesamiento
```
┌─ SQL Colaboradores ─────────────────┐
│                                     │
│  CEDULATEXTO │ JEFE JEFE           │
│  "123.456"   │ "JUAN PEREZ"        │
└─ Normalizar → "123456" ────────────┘
                         │
                         ├─→ Fuzzy Match vs Lista Jefes
                         │   ├─ "JUAN PEREZ" vs "JUAN PÉREZ" → ✓ 95%
                         │   ├─ "JUAN" vs "JUAN PEREZ" → ✓ 80%
                         │   └─ "XYZ" → ✗ 40% (no coincide)
                         │
                         └─→ Asignar JEFE_OFICIAL
```

### 4️⃣ Salida: Excel
```
Jefes_y_Colaboradores.xlsx
┌──────────┬──────────────┬────────────────┬──────────┐
│ JEFE OFF │ CEDULATEXTO  │ NOMBRECOMPLETO │ CARGO    │
├──────────┼──────────────┼────────────────┼──────────┤
│ JUAN PEREZ│ 123456789    │ MARIA GARCIA   │ DEV      │
│ JUAN PEREZ│ 987654321    │ CARLOS LOPEZ   │ QA       │
│ MARIA GRC │ 555666777    │ PEDRO MARTINEZ │ SR DEV   │
└──────────┴──────────────┴────────────────┴──────────┘

Colaboradores_por_Jefe.xlsx
┌──────────────┬──────────────────┐
│ JEFE_OFICIAL │ TOTAL_COLABORAD. │
├──────────────┼──────────────────┤
│ JUAN PEREZ   │ 45               │
│ MARIA GRC    │ 32               │
│ CARLOS LOPEZ │ 28               │
└──────────────┴──────────────────┘

Sin_Jefe.xlsx (Control)
┌────────────────┬─────────────────┐
│ NOMBRECOMPLETO │ JEFECOLABORADOR │
├────────────────┼─────────────────┤
│ ANA RODRIGUEZ  │ "INEXISTENTE XYZ"│
│ LUIS GOMEZ     │ NULL             │
└────────────────┴─────────────────┘
```

---

## Dependencias Entre Módulos

```
┌─────────────────────────────────────┐
│      main.py (orquestador)          │
│                                     │
│  ├─ Importa conexion_sql            │
│  ├─ Importa autenticacion_sharepoint │
│  ├─ Importa lectura_excel           │
│  ├─ Importa normalizacion           │
│  └─ Importa fuzzy_busqueda          │
│                                     │
└─────────────────────────────────────┘
              │
    ┌─────────┼─────────┬──────────┬─────────┐
    │         │         │          │         │
    ▼         ▼         ▼          ▼         ▼
┌───────┐ ┌──────────┐ ┌────────┐ ┌──────┐ ┌──────────┐
│ SQL   │ │SharePt   │ │ Excel  │ │ Norm │ │  Fuzzy   │
│       │ │ MSAL     │ │ Reader │ │      │ │ Matching │
└───────┘ └──────────┘ └────────┘ └──────┘ └──────────┘
    │         │            │           │          │
    └─────────┴────────────┴───────────┴──────────┘
              └─→ Todas convergen en main.py
```

---

## Ciclo de Vida - Ejecución Paso a Paso

```
1. Usuario ejecuta: python cruzar_jefes.py
   │
   └─→ cruzar_jefes.py (3 líneas)
       │ from jefes.main import run
       │ if __name__ == "__main__":
       │     run()
   
2. Se llama: jefes.main.run()
   │
   ├─→ Paso 1: obtener_colaboradores()
   │   ├─ Conecta SQL Server
   │   ├─ Ejecuta consulta (últimas 24h)
   │   └─ Retorna DataFrame (~1000 filas)
   │
   ├─→ Paso 2: autenticar_ms()
   │   ├─ Inicia flujo de dispositivo
   │   ├─ Usuario abre navegador y confirma
   │   └─ Retorna token JWT
   │
   ├─→ Paso 3: descargar_excel_desde_sharepoint()
   │   ├─ Descarga Excel por chunks
   │   ├─ Valida que sea Excel (no HTML)
   │   └─ Retorna BytesIO
   │
   ├─→ Paso 4: leer_planta_activa() + normalizacion
   │   ├─ Lee hoja "Planta_Activa"
   │   ├─ Filtra país = COLOMBIA
   │   ├─ Extrae cédulas
   │   └─ Normaliza: "123.456" → "123456"
   │
   ├─→ Paso 5: Validar intersección
   │   ├─ Compara SQL cédulas vs Activas
   │   ├─ Si intersección = 0 → ERROR CRÍTICO
   │   └─ Si OK → continúa
   │
   ├─→ Paso 6: Construir lista de jefes
   │   ├─ Lee "Jefes_Aprobadores" del Excel
   │   ├─ Lee jefes del SQL
   │   ├─ Combina y desduplicates
   │   └─ ~150-200 jefes únicos
   │
   ├─→ Paso 7: Fuzzy matching
   │   ├─ Para cada colaborador:
   │   │  ├─ Busca su JEFECOLABORADOR en lista
   │   │  ├─ Compara con fuzzy (token_sort_ratio)
   │   │  ├─ Si similitud >= 65% → asigna
   │   │  └─ Si no → JEFE_OFICIAL = NULL
   │   │
   │   └─ Resultado: ~950-1000 con jefe, ~50-100 sin jefe
   │
   ├─→ Paso 8: Generar salidas
   │   ├─ Jefes_y_Colaboradores.xlsx (principal)
   │   ├─ Colaboradores_por_Jefe.xlsx (resumen)
   │   └─ Sin_Jefe.xlsx (validación)
   │
   └─→ FIN: ✔ PROCESO TERMINADO CORRECTAMENTE

3. Archivos generados en: C:\Users\aprendizpeoplea2\Desktop\
```

---

## Responsabilidades Claras - Separación de Intereses

| Módulo | Responsabilidad | Input | Output |
|---|---|---|---|
| **conexion_sql** | Conectar a BD | None | DataFrame |
| **autenticacion_sharepoint** | Autenticación + Descarga | URL, tenant | BytesIO |
| **lectura_excel** | Leer y filtrar hojas | BytesIO | DataFrames + listas |
| **normalizacion** | Normalizar datos | valor/lista | string normalizado |
| **fuzzy_busqueda** | Búsqueda inteligente | nombre, lista | match score |
| **main** | Orquestar todo | config | Archivos Excel |

---

## Ventajas de la Arquitectura Modular

✅ **Reutilizable:** Cada módulo puede importarse independientemente  
✅ **Mantenible:** Cambios en SQL no afectan autenticación  
✅ **Testeable:** Cada módulo tiene responsabilidad única  
✅ **Escalable:** Fácil agregar nuevas fuentes (otro SQL, API, etc.)  
✅ **Documentado:** Cada módulo tiene docstrings claros  
✅ **En Español:** Nombres descriptivos en idioma local  

---

## Ejemplo de Reutilización Modular

```python
# Caso 1: Solo normalizar cédulas
from jefes.normalizacion import normalizar_identificacion
cedula = normalizar_identificacion("123.456.789-0")
# → "123456789"

# Caso 2: Solo buscar jefes
from jefes.fuzzy_busqueda import crear_buscar_jefe
buscar = crear_buscar_jefe(lista_jefes, umbral=70)
jefe = buscar("juan perez")
# → "JUAN PEREZ" (o similar)

# Caso 3: Todo el proceso
from jefes.main import run
run()
# → Genera 3 Excel
```

---

## Consideraciones Técnicas

### Performance
- **Fuzzy Matching:** O(n*m) donde n=colaboradores, m=jefes (típicamente <5s)
- **Excel:** Descarga streaming para manejar archivos >100MB
- **SQL:** Query optimizada con DATE filter

### Seguridad
- Windows Auth en SQL (sin credenciales hardcodeadas)
- Token MSAL con ciclo de vida (~1 hora)
- URLs no almacenadas en código (parámetro)

### Robustez
- Validación de intersección SQL↔Excel
- Manejo de valores NULL/NaN
- Detección de archivos no-Excel
- Logs detallados (prints) para troubleshooting

---

## Próximos Pasos (Mejoras Futuras)

💡 **Logging:** Reemplazar print() con logging.Logger  
💡 **Tests:** Agregar test unitarios para cada módulo  
💡 **Config:** Archivo .env para parámetros (URLs, servidores)  
💡 **CLI:** Argumentos de línea de comandos  
💡 **BD Local:** SQLite para caching de resultados  
💡 **API:** Exponer como API FastAPI  

---

**Documento de Arquitectura — Versión 1.0 | Julio 2026**
