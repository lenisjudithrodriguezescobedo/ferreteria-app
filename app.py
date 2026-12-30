import streamlit as st
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime
from fpdf import FPDF

# ---------------------------------------------------------
# CONFIGURACIÓN DE LA PÁGINA
# ---------------------------------------------------------
st.set_page_config(page_title="Sistema de Ferretería", page_icon="🛠️", layout="wide")

# ---------------------------------------------------------
# ESTILOS UI/UX INDUSTRIAL AZUL ACERO (MODO CLARO FORZADO)
# ---------------------------------------------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    :root {
        color-scheme: light;
    }

    html, body, .stApp {
        background-color: #E2E8F0 !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
        color: #1E293B !important;
    }

    /* Asegurar legibilidad general en PC y celulares con modo oscuro */
    .stApp p, .stApp label, .stApp span, .stApp div, .stApp h2, .stApp h3 {
        color: #1E293B;
    }

    /* Banner superior en azul acero profundo */
    .banner-ferreteria {
        background: linear-gradient(135deg, #1E3A5F 0%, #0F233C 100%);
        padding: 1.2rem 1.5rem;
        border-radius: 14px;
        border-bottom: 4px solid #3B82F6;
        margin-bottom: 1.25rem;
        box-shadow: 0 6px 16px rgba(15, 35, 60, 0.2);
        display: flex;
        align-items: center;
        gap: 14px;
    }
    .banner-icon {
        width: 46px;
        height: 46px;
        background: rgba(59, 130, 246, 0.18);
        border: 1px solid rgba(59, 130, 246, 0.45);
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }
    .banner-ferreteria h1,
    .stApp .banner-ferreteria h1 {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        margin: 0 !important;
        padding: 0 !important;
        font-size: 1.75rem !important;
        font-weight: 700 !important;
        letter-spacing: -0.02em;
        line-height: 1.15 !important;
    }

    /* Pestañas (Tabs) en azul acero vibrante */
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        border-bottom: 2px solid #CBD5E1;
        background-color: transparent;
    }
    button[data-baseweb="tab"] {
        font-weight: 600 !important;
        font-size: 0.94rem !important;
        color: #475569 !important;
        background-color: transparent !important;
        padding: 0.65rem 1rem !important;
        border-radius: 8px 8px 0 0 !important;
        transition: all 0.2s ease;
    }
    button[data-baseweb="tab"]:hover {
        color: #1E3A5F !important;
        background-color: rgba(255, 255, 255, 0.6) !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #1D4ED8 !important;
        border-bottom: 3px solid #1D4ED8 !important;
        background-color: rgba(255, 255, 255, 0.5) !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] p {
        color: #1D4ED8 !important;
        font-weight: 700 !important;
    }
    button[data-baseweb="tab"][aria-selected="false"] p {
        color: #475569 !important;
    }

    /* Buscador cómodo y rápido */
    div[data-baseweb="input"] {
        background-color: #FFFFFF !important;
        border: 1.5px solid #94A3B8 !important;
        border-radius: 10px !important;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.06) !important;
        min-height: 48px !important;
        transition: all 0.2s ease;
    }
    div[data-baseweb="input"]:focus-within {
        border-color: #1D4ED8 !important;
        box-shadow: 0 0 0 3px rgba(29, 78, 216, 0.18) !important;
    }
    input[type="text"], input[type="number"] {
        background-color: #FFFFFF !important;
        color: #1E293B !important;
        font-size: 1rem !important;
        font-weight: 500 !important;
        -webkit-text-fill-color: #1E293B !important;
    }
    input::placeholder {
        color: #64748B !important;
        -webkit-text-fill-color: #64748B !important;
    }

    /* Tarjeta de producto con borde superior azul acero */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFFFF !important;
        border-radius: 14px !important;
        border: 1px solid #CBD5E1 !important;
        border-top: 3px solid #1E3A5F !important;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.08) !important;
        padding: 1.1rem 1.2rem !important;
        margin-bottom: 1rem !important;
    }

    /* Encabezado interno de la tarjeta */
    .prod-header {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 10px;
        margin-bottom: 0.7rem;
    }
    .prod-title {
        font-size: 1.28rem;
        font-weight: 800;
        color: #0F172A !important;
        margin: 0;
        line-height: 1.2;
    }
    .prod-badge-code {
        background-color: #1E3A5F !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        font-size: 0.78rem;
        font-weight: 700;
        padding: 4px 10px;
        border-radius: 6px;
        letter-spacing: 0.04em;
    }

    /* Etiquetas (Pills) en azul suave */
    .pills-row {
        display: flex;
        flex-wrap: wrap;
        gap: 6px;
        margin-bottom: 0.8rem;
    }
    .info-pill {
        background-color: #EFF6FF !important;
        border: 1px solid #BFDBFE !important;
        color: #1E40AF !important;
        font-size: 0.8rem;
        font-weight: 500;
        padding: 4px 10px;
        border-radius: 999px;
    }
    .info-pill strong {
        color: #1E40AF !important;
        font-weight: 700;
    }

    /* Caja de ubicación destacada */
    .ubicacion-box {
        background-color: #F0F9FF !important;
        border: 1px solid #BAE6FD !important;
        border-left: 4px solid #0284C7 !important;
        border-radius: 8px;
        padding: 0.55rem 0.85rem;
        margin-bottom: 0.9rem;
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 0.9rem;
        color: #0C4A6E !important;
    }
    .ubicacion-box strong {
        color: #0369A1 !important;
    }

    /* Franja inferior de Precio y Stock */
    .precio-stock-row {
        background-color: #F8FAFC;
        border-top: 1px solid #E2E8F0;
        border-radius: 0 0 10px 10px;
        padding: 0.7rem 0.9rem;
        margin-top: 0.4rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 12px;
    }
    .precio-valor {
        font-size: 1.65rem;
        font-weight: 800;
        color: #0F233C !important;
        letter-spacing: -0.02em;
    }
    .stock-badge {
        font-size: 0.84rem;
        font-weight: 700;
        padding: 5px 12px;
        border-radius: 8px;
        display: inline-flex;
        align-items: center;
        gap: 5px;
    }
    .stock-ok {
        background-color: #DCFCE7;
        color: #166534 !important;
        border: 1px solid #BBF7D0;
    }
    .stock-low {
        background-color: #FEF3C7;
        color: #92400E !important;
        border: 1px solid #FDE68A;
    }
    .stock-out {
        background-color: #FEE2E2;
        color: #991B1B !important;
        border: 1px solid #FECACA;
    }

    /* Placeholder elegante cuando no hay foto */
    .no-photo-box {
        background-color: #F8FAFC;
        border: 2px dashed #CBD5E1;
        border-radius: 12px;
        padding: 1.4rem 0.8rem;
        text-align: center;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        gap: 6px;
        height: 100%;
        min-height: 145px;
    }
    .no-photo-box span {
        color: #64748B !important;
        font-size: 0.82rem;
        font-weight: 500;
    }

    /* Botones principales y secundarios */
    .stButton > button[kind="primary"] {
        background-color: #1E3A5F !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        padding: 0.55rem 1.2rem !important;
        box-shadow: 0 2px 6px rgba(30, 58, 95, 0.25) !important;
    }
    .stButton > button[kind="primary"] p {
        color: #FFFFFF !important;
    }
    .stButton > button[kind="primary"]:hover {
        background-color: #1D4ED8 !important;
    }
    .stButton > button[kind="secondary"] {
        background-color: #FFFFFF !important;
        color: #1E293B !important;
        border: 1px solid #94A3B8 !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
    }

    /* Ajustes para pantallas móviles */
    @media (max-width: 640px) {
        .block-container {
            padding-top: 1rem !important;
            padding-left: 0.8rem !important;
            padding-right: 0.8rem !important;
        }
        .banner-ferreteria {
            padding: 1rem 1.1rem;
        }
        .banner-ferreteria h1,
        .stApp .banner-ferreteria h1 {
            font-size: 1.45rem !important;
        }
        .prod-title {
            font-size: 1.15rem;
        }
        .precio-valor {
            font-size: 1.45rem;
        }
    }
    /* Ocultar menú de Streamlit, barra de GitHub (Fork) y pie de página */
    #MainMenu {visibility: hidden !important;}
    footer {visibility: hidden !important;}
    header[data-testid="stHeader"] {display: none !important;}
    .stDeployButton {display: none !important;}
    [data-testid="stToolbar"] {display: none !important;}
    [data-testid="stDecoration"] {display: none !important;}
    /* Ocultar insignia flotante inferior derecha (corona de Streamlit Cloud) */
    [class*="viewerBadge_container"] {display: none !important;}
    [class*="viewerBadge_link"] {display: none !important;}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# CONEXIÓN A GOOGLE SHEETS
# ---------------------------------------------------------
@st.cache_resource
def conectar_sheets():
    scope = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]
    creds_dict = dict(st.secrets["gcp_service_account"])
    creds = Credentials.from_service_account_info(creds_dict, scopes=scope)
    cliente = gspread.authorize(creds)
    hoja = cliente.open("DB_Ferretería")
    return hoja

try:
    hoja = conectar_sheets()
    ws_productos = hoja.worksheet("Productos")
    ws_ventas = hoja.worksheet("Ventas")
except Exception as e:
    st.error(f"Error al conectar con Google Sheets: {e}")
    st.stop()

def cargar_productos():
    datos = ws_productos.get_all_records()
    if not datos:
        return pd.DataFrame(columns=[
            "codigo", "nombre", "categoria", "tamano", "unidad",
            "ubicacion", "foto_url", "stock_actual", "stock_minimo",
            "costo", "margen", "precio_venta"
        ])
    return pd.DataFrame(datos)

def generar_boleta_pdf(cliente, dni, carrito, total, metodo_pago):
    ahora = datetime.now()
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "NOTA DE VENTA - FERRETERIA", ln=True, align="C")

    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 8, f"Fecha: {ahora.strftime('%d/%m/%Y')}   Hora: {ahora.strftime('%H:%M:%S')}", ln=True)
    pdf.cell(0, 8, f"Cliente: {cliente}   DNI/RUC: {dni}", ln=True)
    pdf.cell(0, 8, f"Metodo de pago: {metodo_pago}", ln=True)
    pdf.ln(5)

    pdf.set_font("Arial", "B", 11)
    pdf.cell(80, 8, "Producto", border=1)
    pdf.cell(30, 8, "Cant.", border=1, align="C")
    pdf.cell(40, 8, "P. Unit (S/)", border=1, align="C")
    pdf.cell(40, 8, "Subtotal (S/)", border=1, align="C")
    pdf.ln()

    pdf.set_font("Arial", "", 10)
    for item in carrito:
        pdf.cell(80, 8, str(item["nombre"])[:35], border=1)
        pdf.cell(30, 8, str(item["cantidad"]), border=1, align="C")
        pdf.cell(40, 8, f"{item['precio']:.2f}", border=1, align="R")
        pdf.cell(40, 8, f"{item['subtotal']:.2f}", border=1, align="R")
        pdf.ln()

    pdf.set_font("Arial", "B", 12)
    pdf.cell(150, 10, "TOTAL A PAGAR:", border=1, align="R")
    pdf.cell(40, 10, f"S/ {total:.2f}", border=1, align="R")
    return bytes(pdf.output())

# ---------------------------------------------------------
# ENCABEZADO MODERNO (SOLO TÍTULO + ÍCONO)
# ---------------------------------------------------------
st.markdown("""
<div class="banner-ferreteria">
    <div class="banner-icon">
        <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#60A5FA" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>
        </svg>
    </div>
    <h1>Sistema de Ferretería</h1>
</div>
""", unsafe_allow_html=True)

df = cargar_productos()

# Alerta de Stock Bajo
if not df.empty:
    df["stock_actual"] = pd.to_numeric(df["stock_actual"], errors="coerce").fillna(0)
    df["stock_minimo"] = pd.to_numeric(df["stock_minimo"], errors="coerce").fillna(0)
    bajo_stock = df[df["stock_actual"] <= df["stock_minimo"]]
    if not bajo_stock.empty:
        with st.expander(f"⚠️ ALERTA: {len(bajo_stock)} producto(s) con poco stock o agotados", expanded=False):
            st.dataframe(bajo_stock[["codigo", "nombre", "stock_actual", "stock_minimo", "ubicacion"]], use_container_width=True)

# Pestañas de la App
tab1, tab2, tab3 = st.tabs(["Buscar Producto", "Boleta", "Gestionar Inventario"])

# ---------------------------------------------------------
# PESTAÑA 1: BUSCADOR RÁPIDO CON TARJETAS MODERNAS
# ---------------------------------------------------------
with tab1:
    busqueda = st.text_input("Buscar por nombre o código:", placeholder="Ej: clavo, FER001...")
    if not df.empty:
        if busqueda:
            filtro = df[
                df["nombre"].astype(str).str.contains(busqueda, case=False, na=False) |
                df["codigo"].astype(str).str.contains(busqueda, case=False, na=False)
            ]
        else:
            filtro = df

        if filtro.empty:
            st.info("No se encontraron productos.")

        for _, row in filtro.iterrows():
            stock_val = float(row["stock_actual"])
            stock_min = float(row["stock_minimo"])
            stock_texto = int(stock_val) if stock_val.is_integer() else stock_val

            if stock_val <= 0:
                badge_clase = "stock-out"
                badge_txt = f"Agotado: {stock_texto}"
            elif stock_val <= stock_min:
                badge_clase = "stock-low"
                badge_txt = f"Stock bajo: {stock_texto}"
            else:
                badge_clase = "stock-ok"
                badge_txt = f"Stock disponible: {stock_texto}"

            with st.container(border=True):
                c1, c2 = st.columns([2.3, 1])
                with c1:
                    st.markdown(f"""
                    <div class="prod-header">
                        <span class="prod-title">{row['nombre']}</span>
                        <span class="prod-badge-code">{row['codigo']}</span>
                    </div>
                    <div class="pills-row">
                        <span class="info-pill">Categoría: <strong>{row['categoria']}</strong></span>
                        <span class="info-pill">Tamaño: <strong>{row['tamano']}</strong></span>
                        <span class="info-pill">Unidad: <strong>{row['unidad']}</strong></span>
                    </div>
                    <div class="ubicacion-box">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#0284C7" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="flex-shrink:0;">
                            <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/>
                            <circle cx="12" cy="10" r="3"/>
                        </svg>
                        <span><strong>Ubicación:</strong> {row['ubicacion']}</span>
                    </div>
                    <div class="precio-stock-row">
                        <span class="precio-valor">S/ {float(row['precio_venta']):.2f}</span>
                        <span class="stock-badge {badge_clase}">{badge_txt}</span>
                    </div>
                    """, unsafe_allow_html=True)

                with c2:
                    if str(row["foto_url"]).startswith("http"):
                        st.image(row["foto_url"], use_container_width=True)
                    else:
                        st.markdown("""
                        <div class="no-photo-box">
                            <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#94A3B8" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                                <path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/>
                                <circle cx="12" cy="13" r="4"/>
                            </svg>
                            <span>Sin foto de ubicación</span>
                        </div>
                        """, unsafe_allow_html=True)
    else:
        st.info("Aún no hay productos registrados.")

# ---------------------------------------------------------
# PESTAÑA 2: PUNTO DE VENTA Y BOLETA PDF
# ---------------------------------------------------------
with tab2:
    if "carrito" not in st.session_state:
        st.session_state.carrito = []

    if not df.empty:
        col_a, col_b, col_c = st.columns([3, 1, 1])
        opciones = df.apply(lambda r: f"{r['codigo']} - {r['nombre']} (S/ {float(r['precio_venta']):.2f})", axis=1).tolist()
        with col_a:
            prod_sel = st.selectbox("Selecciona un producto:", opciones)
        with col_b:
            cant = st.number_input("Cantidad:", min_value=0.1, value=1.0, step=0.5)
        with col_c:
            st.write("")
            st.write("")
            if st.button("➕ Agregar", use_container_width=True):
                codigo_sel = prod_sel.split(" - ")[0]
                fila = df[df["codigo"].astype(str) == codigo_sel].iloc[0]
                precio = float(fila["precio_venta"])
                st.session_state.carrito.append({
                    "codigo": codigo_sel,
                    "nombre": fila["nombre"],
                    "cantidad": cant,
                    "precio": precio,
                    "subtotal": round(cant * precio, 2)
                })
                st.success("Agregado al carrito")

    if st.session_state.carrito:
        st.subheader("Detalle de la Venta")
        df_carrito = pd.DataFrame(st.session_state.carrito)
        st.dataframe(df_carrito, use_container_width=True)
        total_venta = df_carrito["subtotal"].sum()
        st.markdown(f"<div class='precio-valor' style='margin:0.5rem 0;'>Total: S/ {total_venta:.2f}</div>", unsafe_allow_html=True)

        c_cli, c_dni, c_pago = st.columns(3)
        with c_cli:
            cliente_nombre = st.text_input("Nombre del Cliente:", value="Público General")
        with c_dni:
            cliente_dni = st.text_input("DNI / RUC:", value="-")
        with c_pago:
            metodo_pago = st.selectbox("Método de pago:", ["Efectivo", "Yape / Plin", "Tarjeta", "Transferencia"])

        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("Confirmar Venta y Descontar Stock", type="primary", use_container_width=True):
                todos_codigos = ws_productos.col_values(1)
                for item in st.session_state.carrito:
                    if item["codigo"] in todos_codigos:
                        idx_fila = todos_codigos.index(item["codigo"]) + 1
                        stock_actual_hoja = float(ws_productos.cell(idx_fila, 8).value or 0)
                        nuevo_stock = max(0, stock_actual_hoja - item["cantidad"])
                        ws_productos.update_cell(idx_fila, 8, nuevo_stock)

                ahora = datetime.now()
                resumen = ", ".join([f"{i['cantidad']}x {i['nombre']}" for i in st.session_state.carrito])
                ws_ventas.append_row([
                    ahora.strftime("%d/%m/%Y"),
                    ahora.strftime("%H:%M:%S"),
                    cliente_nombre,
                    cliente_dni,
                    resumen,
                    round(total_venta, 2),
                    metodo_pago
                ])

                pdf_bytes = generar_boleta_pdf(cliente_nombre, cliente_dni, st.session_state.carrito, total_venta, metodo_pago)
                st.session_state.ultima_boleta = pdf_bytes
                st.session_state.carrito = []
                st.success("¡Venta registrada y stock actualizado!")
                st.rerun()
        with col_btn2:
            if st.button("Vaciar Carrito", use_container_width=True):
                st.session_state.carrito = []
                st.rerun()

    if "ultima_boleta" in st.session_state:
        st.download_button(
            label="📄 Descargar Boleta en PDF",
            data=st.session_state.ultima_boleta,
            file_name=f"boleta_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
            mime="application/pdf",
            use_container_width=True
        )

# ---------------------------------------------------------
# PESTAÑA 3: CRUD (CREAR, ACTUALIZAR COSTOS/PRECIOS, ELIMINAR)
# ---------------------------------------------------------
with tab3:
    accion = st.radio("¿Qué deseas hacer?", ["Nuevo Producto", "Editar Costo", "Eliminar Producto"], horizontal=True)

    if accion == "Nuevo Producto":
        with st.form("form_nuevo"):
            c1, c2 = st.columns(2)
            with c1:
                n_cod = st.text_input("Código (ej. FER002)")
                n_nom = st.text_input("Nombre")
                n_cat = st.text_input("Categoría (ej. Pinturas, Tornillería)")
                n_tam = st.text_input("Medida")
                n_uni = st.selectbox("Unidad", ["Unidad", "Kilo", "Metro", "Litro", "Caja", "Paquete"])
            with c2:
                n_ubi = st.text_input("Ubicación (ej. Pasillo A - Estante 2)")
                n_foto = st.text_input("URL de la foto (opcional)")
                n_stock = st.number_input("Stock inicial", min_value=0.0, step=1.0)
                n_min = st.number_input("Stock mínimo (alerta)", min_value=0.0, step=1.0)
                n_costo = st.number_input("Costo de compra (S/)", min_value=0.0, step=0.5)
                n_margen = st.number_input("Margen de ganancia (ej. 0.30 para 30%)", min_value=0.0, max_value=5.0, value=0.30, step=0.05)

            precio_calc = round(n_costo * (1 + n_margen), 2)
            st.info(f"Precio de venta calculado: **S/ {precio_calc:.2f}**")

            if st.form_submit_button("Guardar Producto", type="primary"):
                ws_productos.append_row([n_cod, n_nom, n_cat, n_tam, n_uni, n_ubi, n_foto, n_stock, n_min, n_costo, n_margen, precio_calc])
                st.success("Producto guardado con éxito.")
                st.rerun()

    elif accion == "Editar / Actualizar Costo" and not df.empty:
        cod_edit = st.selectbox("Selecciona el producto a editar:", df["codigo"].astype(str).tolist())
        fila_e = df[df["codigo"].astype(str) == cod_edit].iloc[0]
        with st.form("form_edit"):
            e_nom = st.text_input("Nombre", value=str(fila_e["nombre"]))
            e_ubi = st.text_input("Ubicación", value=str(fila_e["ubicacion"]))
            e_stock = st.number_input("Stock actual", value=float(fila_e["stock_actual"]))
            e_costo = st.number_input("Nuevo costo (S/)", value=float(fila_e["costo"]))
            e_margen = st.number_input("Margen (ej. 0.30 = 30%)", value=float(fila_e["margen"]))
            e_precio = round(e_costo * (1 + e_margen), 2)
            st.info(f"Nuevo precio de venta automático: **S/ {e_precio:.2f}**")

            if st.form_submit_button("Actualizar Producto", type="primary"):
                todos_cod = ws_productos.col_values(1)
                idx = todos_cod.index(cod_edit) + 1
                ws_productos.update_cell(idx, 2, e_nom)
                ws_productos.update_cell(idx, 6, e_ubi)
                ws_productos.update_cell(idx, 8, e_stock)
                ws_productos.update_cell(idx, 10, e_costo)
                ws_productos.update_cell(idx, 11, e_margen)
                ws_productos.update_cell(idx, 12, e_precio)
                st.success("Producto actualizado.")
                st.rerun()

    elif accion == "Eliminar Producto" and not df.empty:
        cod_del = st.selectbox("Selecciona el código a eliminar:", df["codigo"].astype(str).tolist())
        confirmar = st.checkbox("Confirmo que deseo eliminar este producto permanentemente")
        if st.button("Eliminar", disabled=not confirmar, type="primary"):
            todos_cod = ws_productos.col_values(1)
            if cod_del in todos_cod:
                ws_productos.delete_rows(todos_cod.index(cod_del) + 1)
                st.success("Producto eliminado.")
                st.rerun()
