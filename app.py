import streamlit as st
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime
from fpdf import FPDF

# ---------------------------------------------------------
# CONFIGURACIÓN DE LA PÁGINA
# ---------------------------------------------------------
st.set_page_config(page_title="Ferretería App", page_icon="🛠️", layout="wide")

# ---------------------------------------------------------
# ESTILOS PERSONALIZADOS (TEMA FERRETERÍA MODERNO)
# ---------------------------------------------------------
st.markdown("""
<style>
    /* Fondo general limpio */
    .stApp {
        background-color: #F4F6F9;
    }

    /* Encabezado principal estilo banner */
    .banner-ferreteria {
        background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%);
        padding: 1.5rem 2rem;
        border-radius: 14px;
        border-left: 8px solid #F59E0B;
        color: white;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }
    .banner-ferreteria h1 {
        color: #FFFFFF !important;
        margin: 0;
        font-size: 2rem;
        font-weight: 800;
    }
    .banner-ferreteria p {
        color: #CBD5E1;
        margin: 0.3rem 0 0 0;
        font-size: 0.95rem;
    }

    /* Estilo de las tarjetas de producto */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFFFF;
        border-radius: 12px !important;
        border: 1px solid #E2E8F0 !important;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.06);
        padding: 0.8rem;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    [data-testid="stVerticalBlockBorderWrapper"]:hover {
        box-shadow: 0 6px 16px rgba(15, 23, 42, 0.12);
    }

    /* Pestañas (Tabs) con color naranja ferretería */
    button[data-baseweb="tab"] {
        font-weight: 600 !important;
        color: #475569 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #D97706 !important;
        border-bottom-color: #F59E0B !important;
    }

    /* Botones principales */
    .stButton > button[kind="primary"] {
        background-color: #F59E0B !important;
        color: #0F172A !important;
        border: none !important;
        font-weight: 700 !important;
        border-radius: 8px !important;
    }
    .stButton > button[kind="primary"]:hover {
        background-color: #D97706 !important;
        color: #FFFFFF !important;
    }

    /* Buscador más llamativo */
    input[type="text"] {
        border-radius: 10px !important;
        border: 2px solid #CBD5E1 !important;
        padding: 0.6rem !important;
    }
    input[type="text"]:focus {
        border-color: #F59E0B !important;
        box-shadow: 0 0 0 2px rgba(245, 158, 11, 0.2) !important;
    }
</style>
""", unsafe_allow_html=True)

# Conexión a Google Sheets usando los secretos de Streamlit Cloud
@st.cache_resource
def conectar_sheets():
    scope = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]
    creds_dict = dict(st.secrets["gcp_service_account"])
    creds = Credentials.from_service_account_info(creds_dict, scopes=scope)
    cliente = gspread.authorize(creds)
    # IMPORTANTE: Asegúrate de que este nombre coincida con el de tu Google Sheet
    hoja = cliente.open("DB_Ferretería")
    return hoja

try:
    hoja = conectar_sheets()
    ws_productos = hoja.worksheet("Productos")
    ws_ventas = hoja.worksheet("Ventas")
except Exception as e:
    st.error(f"Error al conectar con Google Sheets: {e}")
    st.stop()

# Cargar productos
def cargar_productos():
    datos = ws_productos.get_all_records()
    if not datos:
        return pd.DataFrame(columns=[
            "codigo", "nombre", "categoria", "tamano", "unidad",
            "ubicacion", "foto_url", "stock_actual", "stock_minimo",
            "costo", "margen", "precio_venta"
        ])
    return pd.DataFrame(datos)

# Generar Boleta / Nota de Venta en PDF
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

    # Encabezados de tabla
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
# INTERFAZ PRINCIPAL
# ---------------------------------------------------------
st.markdown("""
<div class="banner-ferreteria">
    <h1>🛠️ Sistema de Ferretería</h1>
    <p>Control de inventario, búsqueda rápida y punto de venta</p>
</div>
""", unsafe_allow_html=True)

df = cargar_productos()

# Alerta de Stock Bajo
if not df.empty:
    df["stock_actual"] = pd.to_numeric(df["stock_actual"], errors="coerce").fillna(0)
    df["stock_minimo"] = pd.to_numeric(df["stock_minimo"], errors="coerce").fillna(0)
    bajo_stock = df[df["stock_actual"] <= df["stock_minimo"]]
    if not bajo_stock.empty:
        with st.expander(f"⚠️ ALERTA: {len(bajo_stock)} producto(s) con poco stock", expanded=False):
            st.dataframe(bajo_stock[["codigo", "nombre", "stock_actual", "stock_minimo", "ubicacion"]], use_container_width=True)

# Pestañas de la App
tab1, tab2, tab3 = st.tabs(["🔍 Buscar Producto", "🧾 Punto de Venta / Boleta", "📦 Gestionar Inventario (CRUD)"])

# ---------------------------------------------------------
# PESTAÑA 1: BUSCADOR RÁPIDO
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

        for _, row in filtro.iterrows():
            with st.container(border=True):
                c1, c2 = st.columns([2, 1])
                with c1:
                    st.subheader(f"{row['nombre']} ({row['codigo']})")
                    st.write(f"**Categoría:** {row['categoria']} | **Tamaño:** {row['tamano']} | **Unidad:** {row['unidad']}")
                    st.write(f"**Ubicación:** 📍 {row['ubicacion']}")
                    st.markdown(f"### Precio: **S/ {float(row['precio_venta']):.2f}**")
                    if row["stock_actual"] <= row["stock_minimo"]:
                        st.error(f"Stock actual: {row['stock_actual']} (Stock bajo)")
                    else:
                        st.success(f"Stock disponible: {row['stock_actual']}")
                with c2:
                    if str(row["foto_url"]).startswith("http"):
                        st.image(row["foto_url"], caption="Ubicación", use_container_width=True)
                    else:
                        st.info("Sin foto de ubicación")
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
            if st.button("➕ Agregar"):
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
        st.markdown(f"### Total: **S/ {total_venta:.2f}**")

        c_cli, c_dni, c_pago = st.columns(3)
        with c_cli:
            cliente_nombre = st.text_input("Nombre del Cliente:", value="Público General")
        with c_dni:
            cliente_dni = st.text_input("DNI / RUC:", value="-")
        with c_pago:
            metodo_pago = st.selectbox("Método de pago:", ["Efectivo", "Yape / Plin", "Tarjeta", "Transferencia"])

        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("✅ Confirmar Venta y Descontar Stock", type="primary"):
                # 1. Descontar stock en Google Sheets
                todos_codigos = ws_productos.col_values(1)
                for item in st.session_state.carrito:
                    if item["codigo"] in todos_codigos:
                        idx_fila = todos_codigos.index(item["codigo"]) + 1
                        stock_actual_hoja = float(ws_productos.cell(idx_fila, 8).value or 0)
                        nuevo_stock = max(0, stock_actual_hoja - item["cantidad"])
                        ws_productos.update_cell(idx_fila, 8, nuevo_stock)

                # 2. Guardar en historial de Ventas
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

                # 3. Generar PDF
                pdf_bytes = generar_boleta_pdf(cliente_nombre, cliente_dni, st.session_state.carrito, total_venta, metodo_pago)
                st.session_state.ultima_boleta = pdf_bytes
                st.session_state.carrito = []
                st.success("¡Venta registrada y stock actualizado!")
                st.rerun()
        with col_btn2:
            if st.button("🗑️ Vaciar Carrito"):
                st.session_state.carrito = []
                st.rerun()

    if "ultima_boleta" in st.session_state:
        st.download_button(
            label="📄 Descargar Boleta en PDF",
            data=st.session_state.ultima_boleta,
            file_name=f"boleta_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
            mime="application/pdf"
        )

# ---------------------------------------------------------
# PESTAÑA 3: CRUD (CREAR, ACTUALIZAR COSTOS/PRECIOS, ELIMINAR)
# ---------------------------------------------------------
with tab3:
    accion = st.radio("¿Qué deseas hacer?", ["➕ Nuevo Producto", "✏️ Editar / Actualizar Costo", "🗑️ Eliminar Producto"], horizontal=True)

    if accion == "➕ Nuevo Producto":
        with st.form("form_nuevo"):
            c1, c2 = st.columns(2)
            with c1:
                n_cod = st.text_input("Código (ej. FER002)")
                n_nom = st.text_input("Nombre")
                n_cat = st.text_input("Categoría (ej. Pinturas, Tornillería)")
                n_tam = st.text_input("Tamaño / Medida")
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

            if st.form_submit_button("Guardar Producto"):
                ws_productos.append_row([n_cod, n_nom, n_cat, n_tam, n_uni, n_ubi, n_foto, n_stock, n_min, n_costo, n_margen, precio_calc])
                st.success("Producto guardado con éxito.")
                st.rerun()

    elif accion == "✏️ Editar / Actualizar Costo" and not df.empty:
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

            if st.form_submit_button("Actualizar Producto"):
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

    elif accion == "🗑️ Eliminar Producto" and not df.empty:
        cod_del = st.selectbox("Selecciona el código a eliminar:", df["codigo"].astype(str).tolist())
        confirmar = st.checkbox("Confirmo que deseo eliminar este producto permanentemente")
        if st.button("Eliminar", disabled=not confirmar):
            todos_cod = ws_productos.col_values(1)
            if cod_del in todos_cod:
                ws_productos.delete_rows(todos_cod.index(cod_del) + 1)
                st.success("Producto eliminado.")
                st.rerun()
