**Informe de diseño — PymePulse**

**Curso:** Programación Computacional III · **Entrega 1 (Lab 1)** · Universidad Gerardo Barrios
**Equipo:** _(nombre del equipo)_ · **Coordinador:** _(nombre)_ · **Integrantes:** _(4–5 nombres)_

**1. Problema**

Los negocios locales (minisúper, pulperías, cafeterías) suelen llevar ventas e inventario en cuadernos o Excel. Esto causa **faltantes y sobrestock**, decisiones de compra por intuición y ninguna visibilidad de qué productos dejan más utilidad.

**Cumple las tres condiciones del lineamiento:**

- **Real:** es una necesidad cotidiana verificable con negocios del entorno (pueden entrevistar a un dueño y usar sus datos).
- **Delimitada:** inventario + ventas + pronóstico + reportes para **un** negocio de venta al detalle. Fuera de alcance: facturación electrónica, multi-sucursal, pagos en línea.
- **Verificable:** métricas objetivas (sección 4) y datos reproducibles.

**2. Objetivos**

**General:** desarrollar una aplicación en Python que centralice inventario y ventas de un negocio local y apoye sus decisiones con analítica y predicción.

**Específicos:** (1) registrar ventas con control atómico de stock; (2) mostrar indicadores en un panel interactivo; (3) pronosticar ingresos con ML y sugerir reabastecimiento; (4) generar reportes PDF automáticos; (5) garantizar calidad con validaciones, manejo de errores y pruebas.

**3. Requisitos**

| Funcionales | No funcionales |
|---|---|
| RF1 CRUD de productos y ajuste de stock | RNF1 Instalación con `requirements.txt` + README |
| RF2 Registro de ventas multi-producto | RNF2 Respuesta del panel < 2 s con 10 000 ventas |
| RF3 Panel de KPIs y gráficas | RNF3 Datos íntegros (transacciones, restricciones SQL) |
| RF4 Pronóstico y sugerencias de compra | RNF4 Mensajes de error claros, sin cierres inesperados |
| RF5 Reporte PDF por rango de fechas | RNF5 Código modular y probado |

**4. Criterios de verificación**

| Criterio | Meta | Cómo se mide |
|---|---|---|
| Integridad de ventas | 0 ventas parciales ante error | prueba de rollback |
| Calidad del pronóstico | MAPE < 25 % en hold-out de 14 días | `forecast_revenue` (con datos demo ≈ 20 %) |
| Validación | 100 % de entradas inválidas rechazadas | pruebas parametrizadas |
| Reproducibilidad | Instalación en < 5 min siguiendo el README | prueba cruzada entre integrantes |

**5. Arquitectura (resumen)**

Tres capas: **UI (Streamlit) → Servicios de negocio → Persistencia (SQLite)**. La UI no contiene lógica de negocio. Detalle y diagramas en [ARQUITECTURA.md](ARQUITECTURA.md).

**6. Justificación de librerías**

| Librería | Por qué se eligió | Qué aporta |
|---|---|---|
| **Streamlit** | UI web completa solo con Python; ideal para demo en vivo | Interfaz, formularios, navegación |
| **sqlite3** (estándar) | Cero configuración, archivo único, transacciones ACID | Persistencia relacional |
| **pandas** | Estándar para manipular series y tablas | Análisis y agregaciones |
| **Plotly** | Gráficas interactivas (zoom, tooltips) | Visualización |
| **scikit-learn** | Modelos probados y documentados | Regresión Ridge para pronóstico |
| **ReportLab** | Control total de PDFs profesionales | Reportes automáticos |
| **unittest** (estándar) | Sin dependencias extra; corre en CI | Pruebas automáticas |

**7. Plan de trabajo**

| Hito | Fecha | Entregable |
|---|---|---|
| Entrega 1 (Lab 1) | 15/11/26 | Este informe, repositorio y prototipo (BD + ventas + panel) |
| Entrega 2 (Lab 2) | 29/11/26 | Versión casi completa: pronóstico, reportes, errores y pruebas |
| Feria de software | 01/12/26 | Demostración con el equipo; auto y coevaluación |
| Presentación final | Semana de parciales | Demo en vivo, manual de usuario y documentación |

**8. Riesgos**

| Riesgo | Mitigación |
|---|---|
| Poco historial real para el modelo | Datos demo reproducibles + validación de mínimo de días |
| Conflictos de Git | Ramas por tarea y PR con revisión |
| Falla en la demo en vivo | Datos demo precargados y ensayo previo |
