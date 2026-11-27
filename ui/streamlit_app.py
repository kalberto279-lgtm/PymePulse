"""Interfaz web de PymePulse (Streamlit). Ejecutar: streamlit run ui/streamlit_app.py"""
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from app import config
from app.db import get_connection
from app.exceptions import PymePulseError
from app.logging_config import setup_logging
from app.services import analytics, customers, explorer, forecast, inventory, reports, sales, seed
from ui import theme
from ui.theme import PALETTE, SEQUENTIAL

st.set_page_config(page_title=config.APP_NAME, page_icon=":material/monitor_heart:", layout="wide",
                   initial_sidebar_state="expanded")
setup_logging()
theme.inject()

WALK_IN = "Consumidor final"


@st.cache_resource
def get_db():
    return get_connection()


def money(value: float) -> str:
    return f"{config.CURRENCY}{value:,.2f}"


def has_data(db) -> bool:
    return db.execute("SELECT COUNT(*) FROM products WHERE active = 1").fetchone()[0] > 0


def period(key: str, default: str = "30 días"):
    """Filtro de periodo en una sola fila: atajos + rango personalizado."""
    presets = {"Hoy": 1, "7 días": 7, "30 días": 30, "90 días": 90, "Personalizado": None}
    today = date.today()
    c1, c2 = st.columns([3, 2], vertical_alignment="bottom")
    choice = c1.segmented_control("Periodo", list(presets), default=default, key=f"{key}_preset") or default
    if presets[choice]:
        start, end = today - timedelta(days=presets[choice] - 1), today
        c2.caption(f"{start:%d/%m/%Y} — {end:%d/%m/%Y}")
        return start, end
    picked = c2.date_input("Rango", (today - timedelta(days=29), today), max_value=today, key=f"{key}_range",
                           format="DD/MM/YYYY")
    if len(picked) != 2:
        st.info("Selecciona la fecha final del rango.")
        st.stop()
    return picked


def glass(key: str):
    """Panel de cristal (el CSS aplica el estilo por la clave `glass…`)."""
    return st.container(key=f"glass_{key}")


def show_chart(fig, key: str, height: int = 340):
    fig.update_layout(height=height)
    st.plotly_chart(fig, key=key, config={"displayModeBar": False, "locale": "es"})


@st.dialog("Cargar datos de demostración")
def confirm_demo(db):
    st.write("Se **reemplazarán todos los datos actuales** por un catálogo de 22 productos, "
             "10 clientes y 120 días de ventas simuladas.")
    c1, c2 = st.columns(2)
    if c1.button("Cargar datos", type="primary", icon=":material/rocket_launch:", width="stretch"):
        with st.spinner("Generando historial de ventas…"):
            info = seed.load_demo_data(db)
        st.session_state.flash = f"{info['products']} productos, {info['customers']} clientes y {info['sales']:,} ventas cargados"
        st.session_state.pop("cart", None)
        st.rerun()
    if c2.button("Cancelar", width="stretch"):
        st.rerun()


def go_to(title: str) -> None:
    """Callback: cambia la sección del menú lateral (se ejecuta antes del siguiente rerun)."""
    st.session_state.nav = next(label for label in PAGES if label.endswith(title))


def _ago(ts: str) -> str:
    mins = int((datetime.now() - datetime.fromisoformat(ts)).total_seconds() // 60)
    if mins < 1:
        return "justo ahora"
    if mins < 60:
        return f"hace {mins} min"
    if mins < 1440:
        return f"hace {mins // 60} h"
    return f"el {datetime.fromisoformat(ts):%d/%m a las %H:%M}"


def activity(db, limit: int = 6) -> list:
    """Mensajes de actividad a partir de datos reales: compras, productos por agotarse y pedidos sugeridos."""
    items = []
    for r in sales.recent_sales(db, 3).itertuples():
        who = r.customer.split()[0] if r.customer != WALK_IN else "Un cliente"
        items.append(("sale", f"{who} compró {int(r.units)} producto(s) por {money(r.total)}", _ago(r.sold_at)))
    sug = forecast.reorder_suggestions(db, horizon=7)
    for r in sug[sug["urgency"].isin(["Crítico", "Atención"])].head(2).itertuples():
        left = "se agotó" if r.stock == 0 else f"quedan {r.stock} u., alcanza para ~{r.days_left:.0f} día(s)"
        items.append(("low", f"{r.product} está por agotarse", left))
    for r in sug[sug["suggested"] > 0].head(2).itertuples():
        items.append(("order", f"Reabastecer pronto: {r.suggested} u. de {r.product}",
                      "Pide hoy para que llegue antes de quedarte sin existencias"))
    return items[:limit]


# ───────────────────────────── Inicio ─────────────────────────────
def page_home(db):
    theme.hero('Tu negocio, con <span class="grad">pulso propio.</span>',
               "Inventario, ventas, clientes y predicción de demanda en un solo lugar. "
               "Decide con datos, no con corazonadas.",
               badge=f"{config.APP_NAME} · Sistema inteligente para negocios locales",
               chips=("SQLite", "Machine learning", "Reportes PDF", "Tiempo real"))
    if not has_data(db):
        theme.empty_state("Aún no hay datos", "Carga la demostración para recorrer la aplicación con un minisúper simulado.")
        st.write("")
        if st.button("Cargar datos de demostración", type="primary", icon=":material/rocket_launch:"):
            confirm_demo(db)
        return

    today = date.today()
    k_today = analytics.kpis(db, today, today)
    k30 = analytics.kpis(db, today - timedelta(days=29), today)
    prev = analytics.kpis(db, today - timedelta(days=59), today - timedelta(days=30))
    growth = 100 * (k30["revenue"] / prev["revenue"] - 1) if prev["revenue"] else 0.0
    top = analytics.top_products(db, today - timedelta(days=6), today, 1)
    low = inventory.low_stock(db)
    items = [
        f"Ventas de hoy <b>{money(k_today['revenue'])}</b>",
        f"Tickets de hoy <b>{k_today['tickets']:,}</b>",
        f"Crecimiento 30 días <span class='up'>{growth:+.1f} %</span>",
        f"Margen bruto <b>{k30['margin_pct']:.1f} %</b>",
        f"Producto estrella de la semana <b>{top.iloc[0]['product'] if not top.empty else '—'}</b>",
        f"Alertas de stock <span class='warn'>{len(low)} productos</span>",
        f"Clientes registrados <b>{len(customers.list_customers(db))}</b>",
    ]
    theme.ticker(items)
    theme.section("Tu negocio hoy", "Resumen de los últimos 30 días", eyebrow="En vivo")
    theme.kpi_row([("Ingresos", money(k30["revenue"]), f"{growth:+.1f} % vs. 30 días previos"),
                   ("Utilidad bruta", money(k30["profit"]), f"{k30['margin_pct']:.1f} % de margen"),
                   ("Tickets", f"{k30['tickets']:,}", f"{k30['tickets'] / 30:.0f} por día"),
                   ("Ticket promedio", money(k30["avg_ticket"]), "por venta")])
    theme.section("Actividad reciente", "Lo que está pasando en tu negocio", eyebrow="Notificaciones")
    theme.activity_feed(activity(db, 6))
    theme.section("Todo lo que necesitas", "Siete módulos integrados: toca «Abrir» para entrar", eyebrow="Módulos")
    modules = [
        ("chart", "Panel", "Ingresos, utilidad, horas pico y categorías con gráficas interactivas."),
        ("box", "Inventario", "Catálogo, precios, ajustes y alertas automáticas de stock bajo."),
        ("cart", "Ventas", "Punto de venta con ticket en pantalla y transacciones seguras."),
        ("users", "Clientes", "Cartera, historial de compras y clientes más valiosos."),
        ("spark", "Pronóstico", "Machine learning que anticipa la demanda y sugiere qué pedir."),
        ("doc", "Reportes", "PDF profesional listo para compartir."),
        ("db", "Base de datos", "Explora las tablas SQLite y ejecuta consultas de solo lectura."),
    ]
    for start in range(0, len(modules), 4):
        cols = st.columns(4)
        for col, (i, (ico, title, text)) in zip(cols, enumerate(modules[start:start + 4], start)):
            with col:
                theme.feature_card(i, ico, title, text)
                st.button(f"Abrir {title}", key=f"open_{i}", icon=":material/arrow_forward:", width="stretch",
                          on_click=go_to, args=(title,))


# ───────────────────────────── Panel ─────────────────────────────
def page_dashboard(db):
    theme.section("Panel de control", "Cómo va tu negocio en el periodo seleccionado", eyebrow="Analítica")
    start, end = period("dash")
    k = analytics.kpis(db, start, end)
    theme.kpi_row([
        ("Ingresos", money(k["revenue"]), "ventas totales"),
        ("Utilidad bruta", money(k["profit"]), f"{k['margin_pct']:.1f} % de margen"),
        ("Tickets", f"{k['tickets']:,}", "ventas registradas"),
        ("Ticket promedio", money(k["avg_ticket"]), "por venta"),
        ("Unidades", f"{int(k['units']):,}", "productos vendidos"),
    ])
    daily = analytics.daily_sales(db, start, end)
    if daily.empty:
        theme.empty_state("Sin ventas en este periodo", "Elige otro rango o registra ventas en el punto de venta.")
        return

    with glass("daily"):
        theme.panel_title("Ingresos diarios", "Pasa el cursor sobre la curva para ver cada día")
        daily["ma7"] = daily["revenue"].rolling(7, min_periods=1).mean()
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=daily["date"], y=daily["revenue"], name="Ingreso diario", mode="lines",
                                 line=dict(color=PALETTE[0], width=2, shape="spline", smoothing=0.6),
                                 fill="tozeroy", fillcolor="rgba(37,125,224,.10)",
                                 hovertemplate="%{x|%a %d/%m}<br><b>$%{y:,.2f}</b><extra></extra>"))
        if len(daily) >= 7:
            fig.add_trace(go.Scatter(x=daily["date"], y=daily["ma7"], name="Promedio 7 días", mode="lines",
                                     line=dict(color=PALETTE[1], width=2),
                                     hovertemplate="Promedio 7 días: $%{y:,.2f}<extra></extra>"))
        fig.update_layout(hovermode="x unified", yaxis_tickprefix="$")
        show_chart(fig, "daily", 320)

    left, right = st.columns(2)
    with left, glass("top"):
        top = analytics.top_products(db, start, end, 8).iloc[::-1]
        theme.panel_title("Productos estrella", "Top 8 por ingresos")
        fig = go.Figure(go.Bar(x=top["revenue"], y=top["product"], orientation="h", marker_color=PALETTE[0],
                               customdata=top[["units", "profit"]],
                               hovertemplate="<b>%{y}</b><br>Ingresos $%{x:,.2f}<br>%{customdata[0]:,} unidades"
                                             "<br>Utilidad $%{customdata[1]:,.2f}<extra></extra>"))
        fig.update_layout(xaxis_tickprefix="$", yaxis=dict(showgrid=False), xaxis=dict(showgrid=True))
        show_chart(fig, "top")
    with right, glass("cat"):
        cat = analytics.category_breakdown(db, start, end)
        theme.panel_title("Ventas por categoría", "Participación en los ingresos")
        fig = go.Figure(go.Pie(labels=cat["category"], values=cat["revenue"], hole=0.62, sort=False,
                               marker=dict(colors=PALETTE[:len(cat)], line=dict(color="#fff", width=2)),
                               textinfo="percent", textfont=dict(size=12, color=[
                                   "#0b0b0b" if c == "#f2a600" else "#fff" for c in PALETTE[:len(cat)]]),
                               hovertemplate="<b>%{label}</b><br>$%{value:,.2f} · %{percent}<extra></extra>"))
        fig.update_layout(legend=dict(orientation="v", x=1, y=0.5), showlegend=True,
                          annotations=[dict(text=f"<b>{money(cat['revenue'].sum())}</b><br><span style='font-size:11px;color:#666'>total</span>",
                                            showarrow=False, font=dict(size=16))])
        show_chart(fig, "cat")

    with glass("heat"):
        theme.panel_title("Horas pico", "Tickets por día de la semana y hora: úsalo para planificar turnos")
        grid = analytics.weekday_hour(db, start, end)
        fig = go.Figure(go.Heatmap(z=grid.to_numpy(), x=[f"{h}:00" for h in grid.columns], y=list(grid.index),
                                   colorscale=[[i / (len(SEQUENTIAL) - 1), c] for i, c in enumerate(SEQUENTIAL)],
                                   xgap=2, ygap=2, colorbar=dict(title="Tickets", thickness=10, outlinewidth=0),
                                   hovertemplate="%{y} %{x}<br><b>%{z} tickets</b><extra></extra>"))
        fig.update_layout(yaxis=dict(autorange="reversed", showgrid=False), xaxis=dict(showgrid=False))
        show_chart(fig, "heat", 300)

    low = inventory.low_stock(db)
    if not low.empty:
        st.warning(f"{len(low)} producto(s) en o por debajo del stock mínimo.", icon=":material/warning:")
        st.dataframe(low.drop(columns="id"), hide_index=True, width="stretch", column_config={
            "sku": "SKU", "name": "Producto", "category": "Categoría",
            "stock": st.column_config.ProgressColumn("Stock", format="%d", min_value=0, max_value=int(low["min_stock"].max())),
            "min_stock": "Mínimo"})


# ───────────────────────────── Inventario ─────────────────────────────
def page_inventory(db):
    theme.section("Inventario", "Catálogo, altas, precios y ajustes de stock", eyebrow="Operación")
    products = inventory.list_products(db)
    value = float((products["stock"] * products["cost"]).sum()) if not products.empty else 0.0
    theme.kpi_row([("Productos activos", f"{len(products)}", "en catálogo"),
                   ("Unidades en bodega", f"{int(products['stock'].sum()) if not products.empty else 0:,}", "existencias"),
                   ("Valor del inventario", money(value), "a precio de costo"),
                   ("Alertas", f"{int((products['stock'] <= products['min_stock']).sum()) if not products.empty else 0}",
                    "productos con stock bajo")])
    st.write("")
    tab_list, tab_new, tab_adjust, tab_price = st.tabs([":material/inventory_2: Catálogo", ":material/add_box: Nuevo producto",
                                                        ":material/swap_vert: Ajustar stock", ":material/sell: Precios"])
    with tab_list:
        c1, c2 = st.columns([3, 2])
        search = c1.text_input("Buscar", placeholder="Nombre o SKU…", label_visibility="collapsed")
        cats = c2.multiselect("Categoría", sorted(products["category"].unique()), placeholder="Todas las categorías",
                              label_visibility="collapsed")
        view = products
        if search:
            view = view[view["name"].str.contains(search, case=False, regex=False)
                        | view["sku"].str.contains(search, case=False, regex=False)]
        if cats:
            view = view[view["category"].isin(cats)]
        view = view.assign(margin=(view["price"] - view["cost"]) / view["price"] * 100)
        st.dataframe(view.drop(columns="id"), hide_index=True, width="stretch", height=460, column_config={
            "sku": "SKU", "name": "Producto", "category": "Categoría",
            "price": st.column_config.NumberColumn("Precio", format="$%.2f"),
            "cost": st.column_config.NumberColumn("Costo", format="$%.2f"),
            "margin": st.column_config.NumberColumn("Margen", format="%.1f %%"),
            "stock": st.column_config.ProgressColumn("Stock", format="%d", min_value=0,
                                                     max_value=max(int(products["stock"].max()), 1) if not products.empty else 1),
            "min_stock": "Mínimo"})
        st.caption(f"{len(view)} de {len(products)} productos")
    with tab_new:
        with st.form("new_product", clear_on_submit=True):
            c1, c2 = st.columns(2)
            sku = c1.text_input("SKU", placeholder="ABA-010")
            name = c2.text_input("Nombre", placeholder="Arroz precocido 2 lb")
            category = c1.text_input("Categoría", placeholder="Abarrotes")
            price = c2.number_input("Precio de venta", min_value=0.0, step=0.05, format="%.2f")
            cost = c1.number_input("Costo", min_value=0.0, step=0.05, format="%.2f")
            stock = c2.number_input("Stock inicial", min_value=0, step=1)
            min_stock = c1.number_input("Stock mínimo (alerta)", min_value=0, step=1, value=5)
            if st.form_submit_button("Guardar producto", type="primary", icon=":material/save:"):
                try:
                    inventory.add_product(db, sku, name, category, price, cost, stock, min_stock)
                    st.session_state.flash = f"Producto «{name.strip()}» creado"
                    st.rerun()
                except PymePulseError as exc:
                    st.error(str(exc), icon=":material/error:")
    if products.empty:
        for tab in (tab_adjust, tab_price):
            with tab:
                theme.empty_state("Aún no hay productos", "Crea uno en la pestaña «Nuevo producto».")
        return
    labels = {int(r.id): f"{r.sku} · {r['name']}  (stock {r.stock})" for _, r in products.iterrows()}
    with tab_adjust:
        c1, c2, c3 = st.columns([3, 1.4, 1], vertical_alignment="bottom")
        pid = c1.selectbox("Producto", list(labels), format_func=labels.get, key="adj_pid")
        delta = c2.number_input("Ajuste (+ entrada / − salida)", step=1, value=0)
        if c3.button("Aplicar", type="primary", icon=":material/check:", width="stretch"):
            try:
                new = inventory.adjust_stock(db, pid, delta)
                st.session_state.flash = f"Stock actualizado: {new} unidades"
                st.rerun()
            except PymePulseError as exc:
                st.error(str(exc), icon=":material/error:")
    with tab_price:
        pid = st.selectbox("Producto", list(labels), format_func=labels.get, key="price_pid")
        current = products.set_index("id").loc[pid]
        c1, c2, c3 = st.columns([1.4, 1.4, 1], vertical_alignment="bottom")
        price = c1.number_input("Precio", min_value=0.0, step=0.05, format="%.2f", value=float(current["price"]), key=f"p_{pid}")
        cost = c2.number_input("Costo", min_value=0.0, step=0.05, format="%.2f", value=float(current["cost"]), key=f"c_{pid}")
        if c3.button("Guardar", type="primary", icon=":material/save:", width="stretch"):
            try:
                inventory.update_price(db, pid, price, cost)
                st.session_state.flash = f"Precio de «{current['name']}» actualizado"
                st.rerun()
            except PymePulseError as exc:
                st.error(str(exc), icon=":material/error:")
        if price > 0:
            st.caption(f"Margen resultante: {(price - cost) / price * 100:.1f} %")


# ───────────────────────────── Ventas ─────────────────────────────
def page_sales(db):
    theme.section("Punto de venta", "Arma el ticket, confirma y el stock se descuenta al instante", eyebrow="Caja")
    cart: list = st.session_state.setdefault("cart", [])
    products = inventory.list_products(db)
    products = products[products["stock"] > 0]
    if products.empty:
        theme.empty_state("No hay productos con existencias", "Registra entradas de stock en Inventario.")
        return
    catalog = {int(r.id): r for _, r in products.iterrows()}
    clients = customers.list_customers(db)
    client_names = {None: WALK_IN, **{int(r.id): r["name"] for _, r in clients.iterrows()}}

    left, right = st.columns([1.25, 1], gap="large")
    with left, glass("pos"):
        theme.panel_title("Agregar productos")
        cid = st.selectbox("Cliente", list(client_names), format_func=client_names.get, key="sale_customer")
        c1, c2 = st.columns([3, 1], vertical_alignment="bottom")
        pid = c1.selectbox("Producto", list(catalog),
                           format_func=lambda i: f"{catalog[i]['name']} — {money(catalog[i].price)}  ·  stock {catalog[i].stock}")
        qty = c2.number_input("Cantidad", min_value=1, step=1, value=1)
        in_cart = sum(r["qty"] for r in cart if r["id"] == pid)
        if st.button("Agregar al ticket", icon=":material/add_shopping_cart:", width="stretch"):
            if in_cart + qty > catalog[pid].stock:
                st.error(f"Solo hay {catalog[pid].stock} unidades de «{catalog[pid]['name']}».", icon=":material/error:")
            else:
                line = next((r for r in cart if r["id"] == pid), None)
                if line:
                    line["qty"] += int(qty)
                else:
                    cart.append({"id": pid, "name": catalog[pid]["name"], "qty": int(qty), "price": float(catalog[pid].price)})
                st.toast(f"{int(qty)} × {catalog[pid]['name']} agregado", icon=":material/shopping_cart:")
                st.rerun()
        if cart:
            st.write("")
            remove = st.selectbox("Quitar un producto", [None] + [r["id"] for r in cart],
                                  format_func=lambda i: "—" if i is None else next(r["name"] for r in cart if r["id"] == i))
            if remove is not None and st.button("Quitar del ticket", icon=":material/remove_shopping_cart:"):
                cart[:] = [r for r in cart if r["id"] != remove]
                st.rerun()

    with right:
        if not cart:
            theme.empty_state("El ticket está vacío", "Agrega productos desde el panel de la izquierda.")
        else:
            total = sum(r["qty"] * r["price"] for r in cart)
            theme.receipt(f"{config.BUSINESS_NAME}", f"{datetime.now():%d/%m/%Y %H:%M} · {client_names[cid]}",
                          [(r["name"], r["qty"], money(r["qty"] * r["price"])) for r in cart], money(total))
            st.write("")
            b1, b2 = st.columns([2, 1])
            if b1.button("Cobrar venta", type="primary", icon=":material/point_of_sale:", width="stretch"):
                try:
                    sale_id = sales.register_sale(db, [(r["id"], r["qty"]) for r in cart], customer_id=cid)
                    cart.clear()
                    st.session_state.flash = f"Venta #{sale_id} registrada por {money(total)}"
                    st.session_state.celebrate = True
                    st.rerun()
                except PymePulseError as exc:
                    st.error(str(exc), icon=":material/error:")
            if b2.button("Vaciar", icon=":material/delete:", width="stretch"):
                cart.clear()
                st.rerun()

    theme.section("Últimas ventas", "Las 15 transacciones más recientes")
    st.dataframe(sales.recent_sales(db), hide_index=True, width="stretch", column_config={
        "id": st.column_config.NumberColumn("Venta", format="#%d"), "sold_at": "Fecha y hora",
        "customer": "Cliente", "units": "Unidades", "total": st.column_config.NumberColumn("Total", format="$%.2f")})


# ───────────────────────────── Clientes ─────────────────────────────
def page_customers(db):
    theme.section("Clientes", "Conoce a quienes sostienen tu negocio", eyebrow="Relación")
    df = customers.list_customers(db)
    total_sales = db.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
    linked = int(df["purchases"].sum()) if not df.empty else 0
    best = df.iloc[0] if not df.empty and df.iloc[0]["spent"] > 0 else None
    theme.kpi_row([("Clientes", f"{len(df)}", "registrados"),
                   ("Ventas identificadas", f"{100 * linked / total_sales:.0f} %" if total_sales else "0 %", "con cliente asociado"),
                   ("Gasto promedio", money(df["spent"].mean()) if not df.empty else money(0), "por cliente"),
                   ("Mejor cliente", best["name"].split()[0] if best is not None else "—",
                    money(best["spent"]) if best is not None else "sin compras")])
    st.write("")
    tab_list, tab_new, tab_hist = st.tabs([":material/groups: Cartera", ":material/person_add: Nuevo cliente",
                                           ":material/receipt_long: Historial"])
    with tab_list:
        if df.empty:
            theme.empty_state("Aún no hay clientes", "Registra el primero en «Nuevo cliente».")
        else:
            c1, c2 = st.columns([1.3, 1], gap="large")
            with c1:
                st.dataframe(df.drop(columns="id"), hide_index=True, width="stretch", height=420, column_config={
                    "name": "Cliente", "phone": "Teléfono", "email": "Correo", "purchases": "Compras",
                    "spent": st.column_config.ProgressColumn("Gasto total", format="$%.2f", min_value=0,
                                                             max_value=max(float(df["spent"].max()), 1.0)),
                    "last_visit": "Última visita"})
            with c2, glass("cust_top"):
                theme.panel_title("Clientes más valiosos", "Gasto acumulado")
                top = df[df["spent"] > 0].head(8).iloc[::-1]
                fig = go.Figure(go.Bar(x=top["spent"], y=top["name"], orientation="h", marker_color=PALETTE[6],
                                       customdata=top["purchases"],
                                       hovertemplate="<b>%{y}</b><br>$%{x:,.2f} en %{customdata} compras<extra></extra>"))
                fig.update_layout(xaxis_tickprefix="$", xaxis=dict(showgrid=True))
                show_chart(fig, "cust_top", 360)
    with tab_new:
        with st.form("new_customer", clear_on_submit=True):
            name = st.text_input("Nombre completo", placeholder="María José Hernández")
            c1, c2 = st.columns(2)
            phone = c1.text_input("Teléfono (opcional)", placeholder="7777-8888")
            email = c2.text_input("Correo (opcional)", placeholder="cliente@correo.com")
            if st.form_submit_button("Registrar cliente", type="primary", icon=":material/person_add:"):
                try:
                    customers.add_customer(db, name, phone, email)
                    st.session_state.flash = f"Cliente «{name.strip()}» registrado"
                    st.rerun()
                except PymePulseError as exc:
                    st.error(str(exc), icon=":material/error:")
    with tab_hist:
        if df.empty:
            theme.empty_state("Sin clientes", "Registra clientes y asócialos a sus ventas.")
        else:
            names = dict(zip(df["id"].astype(int), df["name"]))
            cid = st.selectbox("Cliente", list(names), format_func=names.get)
            hist = customers.purchase_history(db, cid)
            row = df.set_index("id").loc[cid]
            c1, c2, c3 = st.columns(3)
            c1.metric("Compras", f"{int(row['purchases'])}")
            c2.metric("Gasto total", money(row["spent"]))
            c3.metric("Ticket promedio", money(row["spent"] / row["purchases"]) if row["purchases"] else money(0))
            if hist.empty:
                theme.empty_state("Sin compras todavía", "Selecciona este cliente en el punto de venta.")
            else:
                fav = hist.groupby("product")["quantity"].sum().sort_values(ascending=False).head(3)
                st.caption("Favoritos: " + " · ".join(f"{p} ({q})" for p, q in fav.items()))
                st.dataframe(hist, hide_index=True, width="stretch", column_config={
                    "sale": st.column_config.NumberColumn("Venta", format="#%d"), "sold_at": "Fecha",
                    "product": "Producto", "quantity": "Cant.",
                    "unit_price": st.column_config.NumberColumn("Precio", format="$%.2f"),
                    "subtotal": st.column_config.NumberColumn("Subtotal", format="$%.2f")})


# ───────────────────────────── Pronóstico ─────────────────────────────
def _urgency_style(value):
    return {"Crítico": "background-color:#FDECEC;color:#B42318;font-weight:700",
            "Atención": "background-color:#FEF4E2;color:#92400E;font-weight:700",
            "OK": "background-color:#E7F7EC;color:#006C10;font-weight:700"}.get(value, "")


def page_forecast(db):
    theme.section("Pronóstico de demanda", "Machine learning para anticipar ventas y reabastecer a tiempo",
                  eyebrow="Inteligencia")
    horizon = st.slider("Días a pronosticar", 7, 60, 14)
    daily = analytics.daily_sales(db, date.today() - timedelta(days=180), date.today())
    try:
        with st.spinner("Entrenando el modelo…"):
            res = forecast.forecast_revenue(daily, horizon)
    except PymePulseError as exc:
        st.warning(str(exc), icon=":material/info:")
        return
    theme.kpi_row([("Ingresos previstos", money(res.forecast["predicted"].sum()), f"próximos {horizon} días"),
                   ("Promedio diario", money(res.forecast["predicted"].mean()), "estimado"),
                   ("Error medio (MAE)", money(res.mae), "validado en 14 días reales"),
                   ("Precisión", f"{100 - res.mape:.1f} %", f"MAPE {res.mape:.1f} %")])
    with glass("fc"):
        theme.panel_title("Histórico y pronóstico", "La banda sombreada es el rango donde caerán las ventas con ~90 % de confianza")
        hist, fc = res.history.tail(60), res.forecast
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=list(fc["date"]) + list(fc["date"][::-1]), y=list(fc["upper"]) + list(fc["lower"][::-1]),
                                 fill="toself", line=dict(width=0), fillcolor="rgba(244,114,48,.16)", name="Rango 90 %",
                                 hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=hist["date"], y=hist["revenue"], name="Histórico", mode="lines",
                                 line=dict(color=PALETTE[0], width=2),
                                 hovertemplate="%{x|%a %d/%m}<br><b>$%{y:,.2f}</b><extra>Histórico</extra>"))
        fig.add_trace(go.Scatter(x=fc["date"], y=fc["predicted"], name="Pronóstico", mode="lines+markers",
                                 line=dict(color=PALETTE[1], width=2, dash="dash"), marker=dict(size=8, line=dict(color="#fff", width=2)),
                                 customdata=fc[["lower", "upper"]],
                                 hovertemplate="%{x|%a %d/%m}<br><b>$%{y:,.2f}</b><br>entre $%{customdata[0]:,.0f} y "
                                               "$%{customdata[1]:,.0f}<extra>Pronóstico</extra>"))
        fig.add_vline(x=hist["date"].iloc[-1], line=dict(color="#c2c2c2", width=1, dash="dot"))
        fig.update_layout(yaxis_tickprefix="$")
        show_chart(fig, "fc", 380)

    theme.section("Sugerencias de reabastecimiento", "Según la rotación de las últimas 4 semanas, para cubrir 7 días")
    sug = forecast.reorder_suggestions(db, horizon=7)
    sug["days_left"] = sug["days_left"].replace(float("inf"), None).astype(float).round(1)
    sug["urgency"] = sug["urgency"].astype(str)
    table = sug[["sku", "product", "stock", "daily_avg", "days_left", "suggested", "urgency"]]
    st.dataframe(table.style.map(_urgency_style, subset=["urgency"]).format({"daily_avg": "{:.1f}", "days_left": "{:.1f}"},
                                                                             na_rep="—"),
                 hide_index=True, width="stretch", column_config={
                     "sku": "SKU", "product": "Producto", "stock": "Stock", "daily_avg": "Venta diaria",
                     "days_left": "Días de cobertura", "suggested": "Pedir", "urgency": "Urgencia"})
    st.download_button("Descargar lista de pedido (CSV)", table[table["suggested"] > 0].to_csv(index=False).encode("utf-8-sig"),
                       file_name=f"pedido_{date.today()}.csv", mime="text/csv", icon=":material/download:")


# ───────────────────────────── Reportes ─────────────────────────────
def page_reports(db):
    theme.section("Reportes", "Genera un PDF profesional con un clic", eyebrow="Automatización")
    start, end = period("rep")
    k = analytics.kpis(db, start, end)
    theme.kpi_row([("Ingresos", money(k["revenue"]), "incluidos en el reporte"),
                   ("Utilidad", money(k["profit"]), f"{k['margin_pct']:.1f} % de margen"),
                   ("Tickets", f"{k['tickets']:,}", "ventas"),
                   ("Alertas", f"{len(inventory.low_stock(db))}", "productos con stock bajo")])
    st.write("")
    if st.button("Generar reporte PDF", type="primary", icon=":material/picture_as_pdf:"):
        try:
            with st.status("Generando reporte…", expanded=True) as status:
                st.write("Calculando indicadores y ranking de productos")
                path = reports.generate_pdf_report(db, config.REPORTS_DIR / f"reporte_{start}_{end}.pdf", start, end)
                st.write("Maquetando el documento PDF")
                status.update(label="Reporte listo", state="complete", expanded=False)
            st.session_state.report = path
        except PymePulseError as exc:
            st.error(str(exc), icon=":material/error:")
    path = st.session_state.get("report")
    if path and Path(path).exists():
        st.download_button(f"Descargar {Path(path).name}", Path(path).read_bytes(), file_name=Path(path).name,
                           mime="application/pdf", icon=":material/download:", type="primary")


# ───────────────────────────── Base de datos ─────────────────────────────
EXAMPLES = {
    "Ventas por día de la semana": "SELECT strftime('%w', sold_at) AS dia, COUNT(*) AS tickets, ROUND(SUM(total),2) AS ingresos\n"
                                   "FROM sales GROUP BY dia ORDER BY dia",
    "Clientes y su gasto": "SELECT c.name AS cliente, COUNT(s.id) AS compras, ROUND(SUM(s.total),2) AS gasto\n"
                           "FROM customers c LEFT JOIN sales s ON s.customer_id = c.id\nGROUP BY c.id ORDER BY gasto DESC",
    "Productos con stock bajo": "SELECT sku, name, stock, min_stock FROM products\nWHERE stock <= min_stock ORDER BY stock",
    "Margen por categoría": "SELECT p.category, ROUND(SUM(si.quantity*(si.unit_price-si.unit_cost)),2) AS utilidad\n"
                            "FROM sale_items si JOIN products p ON p.id = si.product_id\nGROUP BY p.category ORDER BY utilidad DESC",
}


def _er_diagram(db) -> str:
    lines = ['digraph { graph [rankdir=LR bgcolor="transparent" pad=0.3 nodesep=0.6 ranksep=1.1];',
             'node [shape=plain fontname="Helvetica" fontsize=11]; edge [color="#7C3AED" arrowhead=crow arrowtail=none penwidth=1.4];']
    for table in explorer.tables(db)["table"]:
        sch = explorer.schema(db, table)
        rows = "".join(
            f'<tr><td align="left" port="{c.column}">{"<font color=\'#7C3AED\'>PK </font>" if c.pk else ""}<b>{c.column}</b></td>'
            f'<td align="left"><font color="#666666">{c.type}</font></td></tr>' for c in sch.itertuples())
        lines.append(f'{table} [label=<<table border="0" cellborder="0" cellspacing="0" cellpadding="6" bgcolor="white" '
                     f'style="rounded" color="#E2E8F0"><tr><td colspan="2" bgcolor="#2E1065"><font color="white"><b>{table}</b>'
                     f'</font></td></tr>{rows}</table>>];')
        for c in sch.itertuples():
            if c.references:
                target, col = c.references.split(".")
                lines.append(f"{table}:{c.column} -> {target}:{col};")
    return "\n".join(lines + ["}"])


def page_database(db):
    theme.section("Base de datos", "Así se guardan los datos: SQLite relacional con llaves foráneas", eyebrow="Persistencia")
    tbls = explorer.tables(db)
    db_path = Path(config.DB_PATH)
    size = db_path.stat().st_size / 1024 if db_path.exists() else 0
    theme.kpi_row([(t, f"{r:,}", "registros") for t, r in tbls.itertuples(index=False)] + [("Archivo", f"{size:,.0f} KB", "SQLite")])
    st.write("")
    theme.code_line(f"sqlite3 · {db_path}")
    st.write("")
    tab_data, tab_sql, tab_er = st.tabs([":material/table_view: Tablas", ":material/terminal: Consulta SQL",
                                         ":material/account_tree: Diagrama"])
    with tab_data:
        table = st.segmented_control("Tabla", list(tbls["table"]), default="sales", key="db_table") or "sales"
        c1, c2 = st.columns([1, 2], gap="large")
        with c1:
            theme.panel_title("Estructura", f"Columnas de «{table}»")
            st.dataframe(explorer.schema(db, table), hide_index=True, width="stretch", column_config={
                "column": "Columna", "type": "Tipo", "pk": "PK", "not_null": "Obligatoria", "references": "Referencia",
                "default": "Por defecto"})
        with c2:
            data = explorer.preview(db, table, 200)
            theme.panel_title("Registros", f"Últimos {len(data)} de {int(tbls.set_index('table').loc[table, 'rows']):,}")
            st.dataframe(data, hide_index=True, width="stretch", height=380)
            st.download_button(f"Exportar {table}.csv", data.to_csv(index=False).encode("utf-8-sig"), file_name=f"{table}.csv",
                               mime="text/csv", icon=":material/download:")
    with tab_sql:
        st.caption("Modo solo lectura: se permiten consultas SELECT; cualquier intento de modificar datos se bloquea.")
        example = st.selectbox("Ejemplos", list(EXAMPLES))
        sql = st.text_area("Consulta", EXAMPLES[example], height=130, key=f"sql_{example}")
        if st.button("Ejecutar consulta", type="primary", icon=":material/play_arrow:"):
            try:
                result = explorer.run_query(db, sql)
                st.success(f"{len(result):,} fila(s)", icon=":material/check_circle:")
                st.dataframe(result, hide_index=True, width="stretch")
            except PymePulseError as exc:
                st.error(str(exc), icon=":material/block:")
    with tab_er:
        theme.panel_title("Modelo entidad-relación", "Las flechas son llaves foráneas")
        st.graphviz_chart(_er_diagram(db), width="stretch")


# ───────────────────────────── Navegación ─────────────────────────────
PAGES = {
    ":material/home: Inicio": page_home,
    ":material/monitoring: Panel": page_dashboard,
    ":material/inventory_2: Inventario": page_inventory,
    ":material/point_of_sale: Ventas": page_sales,
    ":material/groups: Clientes": page_customers,
    ":material/auto_awesome: Pronóstico": page_forecast,
    ":material/description: Reportes": page_reports,
    ":material/database: Base de datos": page_database,
}
NEEDS_DATA = {page_dashboard, page_customers, page_forecast, page_reports}

db = get_db()
theme.brand(config.APP_NAME, config.TAGLINE)
st.sidebar.markdown('<div class="navlabel">Menú</div>', unsafe_allow_html=True)
choice = st.sidebar.radio("Navegación", list(PAGES), label_visibility="collapsed", key="nav")
st.sidebar.divider()
tickets_today = db.execute("SELECT COUNT(*) FROM sales WHERE date(sold_at) = date('now','localtime')").fetchone()[0]
theme.side_card(f'<span class="live"></span><b>{config.BUSINESS_NAME}</b><br>Base de datos conectada · '
                f'{tickets_today:,} ventas hoy')
st.sidebar.write("")
theme.music_player()
if st.sidebar.button("Cargar datos de demostración", icon=":material/dataset:", width="stretch"):
    confirm_demo(db)

if msg := st.session_state.pop("flash", None):
    st.toast(msg, icon=":material/check_circle:")
if st.session_state.pop("celebrate", False):
    st.balloons()
# Al cambiar de sección, una notificación de actividad distinta cada vez.
if st.session_state.get("last_nav") != choice:
    st.session_state.last_nav = choice
    if has_data(db) and (feed := activity(db)):
        n = st.session_state.get("feed_i", 0)
        kind, text, sub = feed[n % len(feed)]
        st.session_state.feed_i = n + 1
        st.toast(f"**{text}** · {sub}", icon={"sale": ":material/shopping_bag:", "low": ":material/inventory:",
                                              "order": ":material/local_shipping:"}[kind])

page = PAGES[choice]
try:
    if page in NEEDS_DATA and not has_data(db):
        theme.section(choice.split(" ", 1)[1], "Esta sección necesita datos para mostrarse")
        theme.empty_state("Aún no hay datos", "Usa «Cargar datos de demostración» en la barra lateral o registra productos y ventas.")
    else:
        page(db)
except PymePulseError as exc:
    st.error(str(exc), icon=":material/error:")
