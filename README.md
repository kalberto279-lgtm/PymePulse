**PymePulse**

**Sistema inteligente de inventario, ventas y pronóstico de demanda para negocios locales.**

Proyecto final · Programación Computacional III · Universidad Gerardo Barrios.

PymePulse ayuda a un minisúper, pulpería o cafetería a dejar el cuaderno y el Excel: registra ventas, controla el inventario, muestra un panel de indicadores, **predice la demanda con machine learning**, sugiere cuánto reabastecer y genera reportes PDF automáticos.

**Funcionalidades**

| Módulo | Qué hace |
|---|---|
| **Inicio** | Cinta en vivo con ventas del día, crecimiento, producto estrella y alertas |
| **Panel** | Ingresos, utilidad, margen, ticket promedio, top productos, categorías y mapa de horas pico |
| **Inventario** | Catálogo con filtros, alta de productos, edición de precios, ajuste de stock y alertas |
| **Ventas** | Punto de venta con ticket en pantalla, cliente opcional; transacción atómica y control de existencias |
| **Clientes** | Cartera, registro con validación de correo/teléfono, historial y clientes más valiosos |
| **Pronóstico** | Predicción de ingresos con rango de confianza, sugerencias de reabastecimiento y pedido en CSV |
| **Reportes** | PDF profesional descargable con KPIs, ranking y alertas |
| **Base de datos** | Explorador SQLite: tablas, estructura, registros, consultas SELECT de solo lectura y diagrama E-R |

**Componentes técnicos (requisito: ≥ 2)**

Interfaz web (Streamlit) · Persistencia (SQLite) · Análisis y visualización (pandas + Plotly) · Machine learning (scikit-learn) · Automatización (reportes PDF)

**Instalación (Windows / macOS / Linux)**

```bash
git clone https://github.com/kalberto279-lgtm/PymePulse.git && cd PymePulse
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python scripts/seed_demo.py          # opcional: datos de demostración
streamlit run ui/streamlit_app.py
```
Se abre en `http://localhost:8501`. También puedes cargar los datos demo desde la barra lateral.

**Pruebas**

```bash
python -m unittest discover -s tests -v
```
26 pruebas cubren validaciones, atomicidad de ventas, clientes, bloqueo de escrituras en el explorador SQL, analítica, pronóstico y generación de PDF. GitHub Actions las ejecuta en cada push.

**Estructura**

```
app/            lógica de negocio (sin dependencia de la UI)
  services/     inventory · sales · customers · analytics · forecast · reports · explorer · seed
  db.py · validators.py · exceptions.py · config.py
ui/             interfaz Streamlit
tests/          pruebas automáticas
docs/           informe de diseño, arquitectura, manual de usuario
scripts/        utilidades de línea de comandos
```

**Documentación**

[Informe de diseño](docs/INFORME_DISENO.md) · [Arquitectura y decisiones](docs/ARQUITECTURA.md) · [Manual de usuario](docs/MANUAL_USUARIO.md) · [Guía de contribución](CONTRIBUTING.md)

**Equipo**

| Integrante | Rol | GitHub |
|---|---|---|
| Kevin Alberto Portillo Chávez | Coordinador y desarrollador único: arquitectura, base de datos, interfaz, machine learning, pruebas y documentación | [@kalberto279-lgtm](https://github.com/kalberto279-lgtm) |
