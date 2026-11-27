**Manual de usuario — PymePulse**

**Iniciar:** active el entorno virtual y ejecute `streamlit run ui/streamlit_app.py`. Se abre en el navegador. Use el menú lateral para cambiar de sección.

**Primer uso:** en la barra lateral pulse *Cargar datos de demostración* y confirme en la ventana emergente. Esto reemplaza los datos actuales por 22 productos, 10 clientes y 120 días de ventas.

| Sección | Cómo usarla |
|---|---|
| **Inicio** | Resumen del negocio. La cinta superior muestra ventas del día, crecimiento y alertas (pase el cursor para pausarla). |
| **Panel** | Elija el periodo (Hoy, 7, 30, 90 días o Personalizado). Verá indicadores, ingresos diarios, productos estrella, categorías, horas pico y alertas de stock. |
| **Inventario** | *Catálogo*: busque por nombre/SKU y filtre por categoría. *Nuevo producto*: complete el formulario. *Ajustar stock*: + para entradas, − para salidas. *Precios*: cambie precio y costo; se muestra el margen resultante. |
| **Ventas** | Elija el cliente (o *Consumidor final*), producto y cantidad → *Agregar al ticket*. Revise el ticket a la derecha y pulse *Cobrar venta*; el stock se descuenta solo. |
| **Clientes** | *Cartera*: lista y gráfica de los clientes que más compran. *Nuevo cliente*: nombre obligatorio; teléfono y correo opcionales. *Historial*: compras, gasto y productos favoritos de un cliente. |
| **Pronóstico** | Mueva el control de días. Verá ingresos previstos, la precisión del modelo y qué productos conviene pedir; descargue la lista de pedido en CSV. Requiere al menos 28 días de historial. |
| **Reportes** | Elija el periodo → *Generar reporte PDF* → *Descargar*. |
| **Base de datos** | *Tablas*: estructura y registros de cada tabla, con exportación CSV. *Consulta SQL*: elija un ejemplo o escriba un `SELECT` y pulse *Ejecutar*. *Diagrama*: modelo entidad-relación. |

**Mensajes frecuentes**

- *«Stock insuficiente…»* / *«Solo hay N unidades…»*: la cantidad supera las existencias; reduzca la cantidad o registre una entrada.
- *«Ya existe un producto con el SKU…»*: cada producto necesita un SKU único.
- *«Ya existe un cliente con el correo…»*: el correo de cada cliente debe ser único.
- *«El teléfono debe tener entre 8 y 15 dígitos»* / *«… no es un correo válido»*: revise el formato (ej. 7777-8888, nombre@correo.com).
- *«Solo se permite una consulta SELECT»*: el explorador es de solo lectura; los cambios se hacen desde Inventario, Ventas o Clientes.
- *«Se necesitan al menos 28 días de historial»*: registre más ventas o cargue los datos demo.
