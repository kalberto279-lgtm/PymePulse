**Arquitectura y decisiones de diseño**

```mermaid
flowchart LR
    U[Usuario] --> UI[ui/streamlit_app.py]
    UI --> S1[inventory] & S2[sales] & S6[customers] & S3[analytics] & S4[forecast] & S5[reports] & S7[explorer]
    S1 & S2 & S6 & S3 & S4 & S5 & S7 --> V[validators / exceptions]
    S1 & S2 & S6 & S3 & S4 & S5 & S7 --> DB[(SQLite)]
    S4 --> ML[scikit-learn]
    S5 --> PDF[ReportLab]
```

**Modelo de datos**

`products (id, sku*, name, category, price, cost, stock, min_stock, active)` · `customers (id, name, phone, email*, created_at, active)` · `sales (id, sold_at, total, customer_id→customers?)` · `sale_items (sale_id→sales, product_id→products, quantity, unit_price, unit_cost)`

`customer_id` es opcional: una venta sin cliente es «consumidor final». Las bases creadas con versiones anteriores se migran solas al abrirse (`db._migrate` agrega la columna sin borrar datos).
`sale_items` guarda **precio y costo al momento de la venta**, así los reportes históricos no cambian si luego se edita el producto.

**Decisiones (ADR resumidas)**
1. **Capas separadas.** `app/` no importa Streamlit: la lógica se prueba sin UI y la UI podría cambiarse (p. ej. a FastAPI) sin tocar el negocio.
2. **SQLite en lugar de ORM.** Menos dependencias y SQL explícito; `CHECK` y `FOREIGN KEY` garantizan integridad aun si falla la validación.
3. **Ventas atómicas.** `register_sale` usa una transacción: o se guarda todo (venta, líneas, stock) o nada.
4. **Validación centralizada** en `validators.py`; errores de dominio tipados que la UI traduce a mensajes amigables.
5. **Pronóstico simple y explicable.** Ridge sobre tendencia + día de la semana: rápido, estable con poco historial y fácil de defender. Se valida con hold-out de 14 días y se publica el error (MAE/MAPE) junto a la predicción, con banda de confianza de ~90 %.
6. **Reabastecimiento por rotación.** `pedido = ceil(venta_diaria × horizonte) + mínimo − stock`, con urgencia según días de cobertura.
7. **Datos demo deterministas** (semilla fija) para demos y pruebas repetibles.
8. **Explorador SQL de solo lectura** con doble barrera: solo acepta una sentencia `SELECT`/`WITH` y además activa `PRAGMA query_only` mientras se ejecuta, para que SQLite rechace cualquier escritura.
9. **Interfaz con identidad propia.** El CSS vive en `ui/theme.py` (fondo animado, tarjetas de cristal, navegación tipo píldora) y respeta `prefers-reduced-motion`. Las gráficas usan una paleta categórica de orden fijo validada para daltonismo, y los estados (Crítico/Atención/OK) siempre llevan texto, no solo color.

**Mejoras futuras**
Pronóstico por producto, usuarios y roles, programa de puntos para clientes, exportación a Excel, lectura de códigos de barras, despliegue en la nube.
