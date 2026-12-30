import base64
from datetime import datetime
from io import BytesIO
import gspread
import pandas as pd
from PIL import Image, ImageOps
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
import streamlit as st

# ==========================================
# 1. CONFIGURACIÓN DE PÁGINA Y ESTILOS CSS
# ==========================================
st.set_page_config(
    page_title="FerroVilla",
    page_icon="🔧",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
    :root {
        color-scheme: light !important;
    }
    .stApp {
        background-color: #eef2f6 !important;
        color: #0f172a !important;
    }
    header[data-testid="stHeader"],
    [data-testid="stToolbar"],
    [data-testid="stDecoration"],
    #MainMenu,
    footer {
        display: none !important;
        visibility: hidden !important;
    }
    .block-container {
        padding-top: 1.5rem !important;
        padding-bottom: 2rem !important;
    }
    .banner {
        background-color: #0f294a;
        color: #ffffff;
        padding: 18px 22px;
        border-radius: 16px;
        margin-bottom: 20px;
        border-bottom: 5px solid #3b82f6;
        box-shadow: 0 4px 10px rgba(15, 41, 74, 0.15);
        display: flex;
        align-items: center;
        gap: 18px;
    }
    .banner-icon {
        background-color: #1e4273;
        border: 1px solid rgba(96, 165, 250, 0.35);
        width: 48px;
        height: 48px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }
    .banner-title {
        font-size: 24px;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.3px;
        color: #ffffff !important;
    }
    .prod-card {
        background: #ffffff;
        border: 1px solid #cbd5e1;
        border-radius: 14px;
        padding: 16px;
        margin-bottom: 10px;
        box-shadow: 0 4px 10px rgba(15, 23, 42, 0.08);
    }
    .prod-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
        margin-bottom: 10px;
        flex-wrap: wrap;
    }
    .prod-title {
        font-size: 18px;
        font-weight: 700;
        color: #0f172a;
        margin: 0;
    }
    .prod-code {
        background: #0f294a;
        color: #60a5fa;
        padding: 3px 10px;
        border-radius: 6px;
        font-size: 12px;
        font-weight: 600;
    }
    .chips-row {
        display: flex;
        flex-wrap: wrap;
        gap: 6px;
        margin-bottom: 12px;
    }
    .chip {
        background: #e2e8f0;
        color: #334155;
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 500;
    }
    .chip-prov {
        background: #dbeafe;
        color: #1d4ed8;
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
    }
    .ubi-box {
        background: #f8fafc;
        border: 1px solid #cbd5e1;
        border-left: 4px solid #3b82f6;
        border-radius: 8px;
        padding: 8px 12px;
        font-size: 13px;
        color: #1e293b;
        margin-bottom: 12px;
    }
    .prod-img-wrap {
        width: 100%;
        text-align: center;
        margin-bottom: 12px;
        background: #f8fafc;
        border-radius: 10px;
        border: 1px solid #e2e8f0;
        overflow: hidden;
    }
    .prod-img {
        width: 100%;
        max-height: 260px;
        object-fit: contain;
        display: block;
        margin: 0 auto;
    }
    .price-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding-top: 10px;
        border-top: 1px solid #f1f5f9;
    }
    .price-val {
        font-size: 20px;
        font-weight: 800;
        color: #0f172a;
    }
    .stock-badge {
        font-size: 13px;
        font-weight: 600;
        color: #166534;
        background: #dcfce7;
        padding: 4px 10px;
        border-radius: 8px;
    }
    .stock-low {
        color: #991b1b;
        background: #fee2e2;
    }
    .no-photo {
        background: #f1f5f9;
        color: #64748b;
        text-align: center;
        padding: 18px;
        border-radius: 10px;
        font-size: 13px;
        border: 1px dashed #cbd5e1;
        margin-bottom: 12px;
    }
    .boleta-box {
        background: #ffffff;
        border: 2px solid #0f294a;
        border-radius: 12px;
        padding: 20px;
        margin: 14px 0;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.1);
        color: #0f172a;
    }
    .boleta-header {
        text-align: center;
        border-bottom: 2px dashed #cbd5e1;
        padding-bottom: 10px;
        margin-bottom: 12px;
    }
    .boleta-brand {
        font-size: 22px;
        font-weight: 900;
        color: #0f294a;
        margin: 0;
        letter-spacing: 0.5px;
    }
    .boleta-sub {
        font-size: 12px;
        color: #475569;
        margin: 2px 0 0 0;
    }
    .boleta-meta {
        font-size: 13px;
        line-height: 1.6;
        margin-bottom: 12px;
    }
    .boleta-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 13px;
        margin-bottom: 12px;
    }
    .boleta-table th {
        background: #0f294a;
        color: #ffffff;
        padding: 6px 8px;
        text-align: left;
    }
    .boleta-table td {
        border-bottom: 1px solid #e2e8f0;
        padding: 6px 8px;
        color: #0f172a;
    }
    .boleta-total {
        text-align: right;
        font-size: 18px;
        font-weight: 800;
        color: #0f294a;
        border-top: 2px dashed #cbd5e1;
        padding-top: 10px;
    }
    div.stButton > button,
    div.stDownloadButton > button {
        border-radius: 10px;
        font-weight: 600;
    }
</style>
""",
    unsafe_allow_html=True,
)


# ==========================================
# 2. CONSTANTES, CONEXIÓN Y UTILIDADES
# ==========================================
PROVEEDORES = ["Ardiles Import", "Via Solutec"]
NOMBRE_FERRETERIA = "FerroVilla"


@st.cache_resource
def conectar_sheets():
  credenciales = dict(st.secrets["gcp_service_account"])
  gc = gspread.service_account_from_dict(credenciales)
  return gc.open("DB_Ferretería")


def parse_num(valor):
  try:
    txt = str(valor).replace("S/", "").replace(",", ".").strip()
    return round(float(txt), 2)
  except (ValueError, TypeError):
    return 0.0


def es_unidad_decimal(unidad_txt):
  u = str(unidad_txt).strip().lower()
  palabras_decimal = ["kilo", "kg", "metro", "mt", "litro", "lt", "gramo", "gr"]
  return any(p in u for p in palabras_decimal)


def limpiar_stock(valor, unidad_txt):
  num = parse_num(valor)
  if es_unidad_decimal(unidad_txt):
    return round(num, 2)
  return int(round(num))


def fmt_stock(valor, unidad_txt):
  val = limpiar_stock(valor, unidad_txt)
  if es_unidad_decimal(unidad_txt):
    return f"{val:g}"
  return f"{int(val)}"


def generar_pdf_boleta(boleta_data):
  """Genera un archivo PDF profesional en memoria para la boleta de venta."""
  buffer = BytesIO()
  doc = SimpleDocTemplate(
      buffer,
      pagesize=letter,
      rightMargin=40,
      leftMargin=40,
      topMargin=40,
      bottomMargin=40,
  )
  styles = getSampleStyleSheet()
  style_title = ParagraphStyle(
      "BoletaTitle",
      parent=styles["Heading1"],
      fontSize=20,
      textColor=colors.HexColor("#0f294a"),
      alignment=1,
      spaceAfter=4,
  )
  style_sub = ParagraphStyle(
      "BoletaSub",
      parent=styles["Normal"],
      fontSize=11,
      textColor=colors.HexColor("#475569"),
      alignment=1,
      spaceAfter=14,
  )
  style_normal = ParagraphStyle(
      "BoletaNormal",
      parent=styles["Normal"],
      fontSize=10,
      textColor=colors.HexColor("#0f172a"),
      leading=15,
  )
  style_total = ParagraphStyle(
      "BoletaTotal",
      parent=styles["Heading2"],
      fontSize=14,
      textColor=colors.HexColor("#0f294a"),
      alignment=2,
      spaceBefore=12,
  )

  elementos = []
  elementos.append(
      Paragraph(f"FERRETERÍA {NOMBRE_FERRETERIA.upper()}", style_title)
  )
  elementos.append(
      Paragraph(f"BOLETA DE VENTA N° {boleta_data['nro_boleta']}", style_sub)
  )

  elementos.append(
      Paragraph(
          f"<b>Fecha:</b> {boleta_data['fecha']}<br/>"
          f"<b>Cliente:</b> {boleta_data['cliente_nombre']}<br/>"
          f"<b>DNI:</b> {boleta_data['cliente_dni']}",
          style_normal,
      )
  )
  elementos.append(Spacer(1, 0.25 * inch))

  filas_tabla = [["Cant.", "Producto", "P. Unit.", "Subtotal"]]
  for it in boleta_data["items"]:
    u_it = it.get("unidad", "Unidad")
    filas_tabla.append([
        fmt_stock(it["cantidad"], u_it),
        str(it["nombre"]),
        f"S/ {it['precio_unit']:.2f}",
        f"S/ {it['subtotal']:.2f}",
    ])

  tabla = Table(
      filas_tabla,
      colWidths=[0.8 * inch, 3.8 * inch, 1.1 * inch, 1.1 * inch],
  )
  tabla.setStyle(
      TableStyle([
          ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f294a")),
          ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
          ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
          ("FONTSIZE", (0, 0), (-1, 0), 10),
          ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
          ("TOPPADDING", (0, 0), (-1, 0), 8),
          ("ALIGN", (0, 0), (0, -1), "CENTER"),
          ("ALIGN", (2, 0), (-1, -1), "RIGHT"),
          ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
          ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
          ("FONTSIZE", (0, 1), (-1, -1), 10),
          ("TOPPADDING", (0, 1), (-1, -1), 6),
          ("BOTTOMPADDING", (0, 1), (-1, -1), 6),
      ])
  )
  elementos.append(tabla)
  elementos.append(
      Paragraph(f"TOTAL: S/ {boleta_data['total']:.2f}", style_total)
  )
  elementos.append(Spacer(1, 0.35 * inch))
  elementos.append(
      Paragraph(
          "¡Gracias por su compra en Ferretería FerroVilla!", style_sub
      )
  )

  doc.build(elementos)
  buffer.seek(0)
  return buffer.getvalue()


def imagen_a_texto_sheets(archivo_imagen):
  try:
    archivo_imagen.seek(0)
    img = Image.open(archivo_imagen)
    img = ImageOps.exif_transpose(img)
    img = img.convert("RGB")
    img.thumbnail((320, 320))

    for calidad in [65, 50, 35, 25]:
      buffer = BytesIO()
      img.save(buffer, format="JPEG", quality=calidad, optimize=True)
      b64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
      data_url = f"data:image/jpeg;base64,{b64}"
      if len(data_url) < 48000:
        return data_url

    img.thumbnail((220, 220))
    buffer = BytesIO()
    img.save(buffer, format="JPEG", quality=30, optimize=True)
    b64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
    return f"data:image/jpeg;base64,{b64}"
  except Exception as e:
    st.error(f"Error al procesar la imagen: {e}")
    return ""


def mostrar_imagen(foto_val, width=None):
  foto_str = str(foto_val).strip()
  if foto_str.startswith("data:image") or foto_str.startswith("http"):
    if width:
      st.image(foto_str, width=width)
    else:
      st.image(foto_str, use_container_width=True)
    return True
  return False


def cargar_productos(ws):
  datos = ws.get_all_records()
  columnas = [
      "codigo",
      "nombre",
      "categoria",
      "tamano",
      "unidad",
      "ubicacion",
      "foto_url",
      "stock_actual",
      "stock_minimo",
      "costo",
      "margen",
      "precio_venta",
      "proveedor",
  ]
  if not datos:
    return pd.DataFrame(columns=columnas)
  df_tmp = pd.DataFrame(datos)
  if "proveedor" not in df_tmp.columns:
    df_tmp["proveedor"] = "Sin asignar"
  return df_tmp


def selector_foto(prefijo):
  metodo = st.radio(
      "Foto del producto (opcional):",
      [
          "Sin cambios / Sin foto",
          "Tomar foto (Cámara)",
          "Subir de galería",
          "Pegar enlace web",
      ],
      horizontal=True,
      key=f"met_foto_{prefijo}",
  )
  archivo = None
  enlace_manual = ""

  if metodo == "Tomar foto (Cámara)":
    archivo = st.camera_input("Toma la foto aquí", key=f"cam_{prefijo}")
  elif metodo == "Subir de galería":
    archivo = st.file_uploader(
        "Elige una foto de tu galería",
        type=["jpg", "jpeg", "png", "webp"],
        key=f"file_{prefijo}",
    )
  elif metodo == "Pegar enlace web":
    enlace_manual = st.text_input(
        "Pega la URL de la imagen (https://...)",
        key=f"url_{prefijo}",
    ).strip()

  if archivo is not None:
    st.image(
        archivo, width=180, caption="Vista previa lista para guardar en Sheets"
    )
  elif enlace_manual.startswith("http"):
    st.image(enlace_manual, width=180, caption="Vista previa del enlace")

  return archivo, enlace_manual


try:
  sh = conectar_sheets()
  ws_productos = sh.worksheet("Productos")
  try:
    ws_ventas = sh.worksheet("Ventas")
  except gspread.WorksheetNotFound:
    ws_ventas = None
  df = cargar_productos(ws_productos)
except Exception as e:
  st.error(f"Error de conexión con Google Sheets: {e}")
  st.stop()


# ==========================================
# 3. BANNER SUPERIOR Y ESTADOS
# ==========================================
st.markdown(
    f"""
<div class="banner">
    <div class="banner-icon">
        <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#60a5fa" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>
        </svg>
    </div>
    <p class="banner-title">Ferretería {NOMBRE_FERRETERIA}</p>
</div>
""",
    unsafe_allow_html=True,
)

if "boleta" not in st.session_state:
  st.session_state.boleta = []
if "ultima_boleta" not in st.session_state:
  st.session_state.ultima_boleta = None


# ==========================================
# 4. PESTAÑAS PRINCIPALES
# ==========================================
tab1, tab2, tab3, tab4 = st.tabs(
    ["🔍 Buscar", "📋 Pedidos", "🧾 Boleta", "✏️ Inventario"]
)


# ---------- PESTAÑA 1: BUSCAR PRODUCTO ----------
with tab1:
  col_b1, col_b2 = st.columns([2, 1.2])
  with col_b1:
    busqueda = st.text_input(
        "Buscar por nombre o código:",
        placeholder="Ej: foco, clavo, FER001...",
        label_visibility="collapsed",
    )
  with col_b2:
    prov_filtro = st.selectbox(
        "Proveedor:",
        ["Todos"] + PROVEEDORES,
        label_visibility="collapsed",
    )

  if not df.empty:
    df_filtrado = df.copy()
    if busqueda.strip():
      b = busqueda.strip().lower()
      df_filtrado = df_filtrado[
          df_filtrado["nombre"].astype(str).str.lower().str.contains(b, na=False)
          | df_filtrado["codigo"]
          .astype(str)
          .str.lower()
          .str.contains(b, na=False)
      ]
    if prov_filtro != "Todos":
      df_filtrado = df_filtrado[
          df_filtrado["proveedor"].astype(str).str.strip().str.lower()
          == prov_filtro.lower()
      ]

    if df_filtrado.empty:
      st.info("No se encontraron productos con esa búsqueda.")
    else:
      for _, row in df_filtrado.iterrows():
        codigo = str(row.get("codigo", ""))
        nombre = str(row.get("nombre", ""))
        categoria = str(row.get("categoria", "-"))
        tamano = str(row.get("tamano", "-"))
        unidad = str(row.get("unidad", "Unidad"))
        ubicacion = str(row.get("ubicacion", "-"))
        proveedor = (
            str(row.get("proveedor", "Sin asignar")).strip() or "Sin asignar"
        )
        foto_url = str(row.get("foto_url", "")).strip()
        permite_dec = es_unidad_decimal(unidad)
        stock_actual = limpiar_stock(row.get("stock_actual", 0), unidad)
        stock_min = limpiar_stock(row.get("stock_minimo", 0), unidad)
        precio_venta = parse_num(row.get("precio_venta", 0))

        stock_clase = (
            "stock-badge stock-low"
            if stock_actual <= stock_min
            else "stock-badge"
        )
        alerta_txt = " (¡Pedir!)" if stock_actual <= stock_min else ""

        if foto_url.startswith("data:image") or foto_url.startswith("http"):
          bloque_foto = (
              f'<div class="prod-img-wrap">'
              f'<img src="{foto_url}" class="prod-img" alt="{nombre}">'
              f"</div>"
          )
        else:
          bloque_foto = '<div class="no-photo">Sin foto de ubicación</div>'

        st.markdown(
            f"""
            <div class="prod-card">
                <div class="prod-header">
                    <p class="prod-title">{nombre}</p>
                    <span class="prod-code">{codigo}</span>
                </div>
                <div class="chips-row">
                    <span class="chip">Categoría: {categoria}</span>
                    <span class="chip">Tamaño: {tamano}</span>
                    <span class="chip">Unidad: {unidad}</span>
                    <span class="chip-prov">🚚 {proveedor}</span>
                </div>
                <div class="ubi-box">
                    📍 <strong>Ubicación:</strong> {ubicacion}
                </div>
                {bloque_foto}
                <div class="price-row">
                    <span class="price-val">S/ {precio_venta:.2f}</span>
                    <span class="{stock_clase}">Stock: {fmt_stock(stock_actual, unidad)} {unidad}{alerta_txt}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        col_c, col_b = st.columns([1, 2])
        with col_c:
          if permite_dec:
            cant = st.number_input(
                "Cant.",
                min_value=0.5,
                value=1.0,
                step=0.5,
                key=f"cant_{codigo}",
                label_visibility="collapsed",
            )
          else:
            cant = st.number_input(
                "Cant.",
                min_value=1,
                value=1,
                step=1,
                format="%d",
                key=f"cant_{codigo}",
                label_visibility="collapsed",
            )
        with col_b:
          if st.button(
              "➕ Agregar a boleta",
              key=f"add_{codigo}",
              use_container_width=True,
          ):
            cant_limpia = round(float(cant), 2) if permite_dec else int(cant)
            st.session_state.ultima_boleta = None
            st.session_state.boleta.append({
                "codigo": codigo,
                "nombre": nombre,
                "unidad": unidad,
                "cantidad": cant_limpia,
                "precio_unit": precio_venta,
                "subtotal": round(cant_limpia * precio_venta, 2),
            })
            st.toast(f"Agregado: {cant_limpia} × {nombre}")
  else:
    st.info("No hay productos registrados todavía.")


# ---------- PESTAÑA 2: PEDIDOS AUTOMÁTICOS POR STOCK BAJO ----------
with tab2:
  st.subheader("Lista automática de stock bajo")
  st.caption(
      "Se añaden automáticamente todos los productos cuyo stock actual es igual"
      " o menor al stock mínimo configurado."
  )

  if not df.empty:
    df_ped = df.copy()
    df_ped["_stk"] = df_ped.apply(
        lambda r: limpiar_stock(r.get("stock_actual", 0), r.get("unidad", "")),
        axis=1,
    )
    df_ped["_min"] = df_ped.apply(
        lambda r: limpiar_stock(r.get("stock_minimo", 0), r.get("unidad", "")),
        axis=1,
    )
    df_ped["_prov"] = (
        df_ped["proveedor"]
        .astype(str)
        .str.strip()
        .replace({"": "Sin asignar", "nan": "Sin asignar"})
    )

    bajos = df_ped[df_ped["_stk"] <= df_ped["_min"]]

    if bajos.empty:
      st.success("Todo tu inventario está por encima del stock mínimo.")
    else:
      orden_provs = PROVEEDORES + [
          p for p in sorted(bajos["_prov"].unique()) if p not in PROVEEDORES
      ]
      for prov in orden_provs:
        items_prov = bajos[bajos["_prov"] == prov]
        if items_prov.empty:
          continue

        with st.expander(
            f"🚚 {prov} ({len(items_prov)} productos)", expanded=True
        ):
          texto_wa = f"Pedido para *{prov}* ({NOMBRE_FERRETERIA}):\n"
          for _, r in items_prov.iterrows():
            nom = str(r.get("nombre", ""))
            cod = str(r.get("codigo", ""))
            uni = str(r.get("unidad", ""))
            stk_txt = fmt_stock(r["_stk"], uni)
            min_txt = fmt_stock(r["_min"], uni)
            st.write(
                f"• **{nom}** (`{cod}`) — Quedan: **{stk_txt} {uni}** (Mín:"
                f" {min_txt})"
            )
            texto_wa += f"- {nom} ({cod}) | Quedan: {stk_txt} {uni}\n"

          st.code(texto_wa, language="text")
  else:
    st.info("No hay productos registrados todavía.")


# ---------- PESTAÑA 3: BOLETA Y DATOS DEL CLIENTE ----------
with tab3:
  st.subheader("Boleta de Venta")

  if st.session_state.ultima_boleta is not None and not st.session_state.boleta:
    b = st.session_state.ultima_boleta
    filas_html = ""
    for it in b["items"]:
      u_it = it.get("unidad", "Unidad")
      filas_html += (
          f"<tr>"
          f"<td>{fmt_stock(it['cantidad'], u_it)}</td>"
          f"<td>{it['nombre']}</td>"
          f"<td>S/ {it['precio_unit']:.2f}</td>"
          f"<td><b>S/ {it['subtotal']:.2f}</b></td>"
          f"</tr>"
      )

    st.success("¡Venta registrada y boleta generada con éxito!")
    st.markdown(
        f"""
        <div class="boleta-box">
            <div class="boleta-header">
                <p class="boleta-brand">FERRETERÍA {NOMBRE_FERRETERIA.upper()}</p>
                <p class="boleta-sub">BOLETA DE VENTA N° {b['nro_boleta']}</p>
            </div>
            <div class="boleta-meta">
                <strong>Fecha:</strong> {b['fecha']}<br>
                <strong>Cliente:</strong> {b['cliente_nombre']}<br>
                <strong>DNI:</strong> {b['cliente_dni']}
            </div>
            <table class="boleta-table">
                <thead>
                    <tr>
                        <th>Cant.</th>
                        <th>Producto</th>
                        <th>P. Unit.</th>
                        <th>Subtotal</th>
                    </tr>
                </thead>
                <tbody>
                    {filas_html}
                </tbody>
            </table>
            <div class="boleta-total">
                TOTAL: S/ {b['total']:.2f}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    pdf_bytes = generar_pdf_boleta(b)
    st.download_button(
        label="📄 Descargar Boleta en PDF",
        data=pdf_bytes,
        file_name=f"Boleta_FerroVilla_{b['nro_boleta']}.pdf",
        mime="application/pdf",
        type="primary",
        use_container_width=True,
    )

    texto_boleta = (
        f"*FERRETERÍA {NOMBRE_FERRETERIA.upper()}*\n"
        f"Boleta N° {b['nro_boleta']}\n"
        f"Fecha: {b['fecha']}\n"
        f"Cliente: {b['cliente_nombre']}\n"
        f"DNI: {b['cliente_dni']}\n"
        f"--------------------------\n"
    )
    for it in b["items"]:
      u_it = it.get("unidad", "Unidad")
      texto_boleta += (
          f"{fmt_stock(it['cantidad'], u_it)} x {it['nombre']} "
          f"(S/ {it['precio_unit']:.2f}) = S/ {it['subtotal']:.2f}\n"
      )
    texto_boleta += f"--------------------------\n*TOTAL: S/ {b['total']:.2f}*"

    st.caption("También puedes copiar este texto para WhatsApp:")
    st.code(texto_boleta, language="text")

    if st.button("🆕 Nueva venta", use_container_width=True):
      st.session_state.ultima_boleta = None
      st.rerun()

  elif not st.session_state.boleta:
    st.info("La boleta está vacía. Agrega productos desde **Buscar**.")

  else:
    total = 0.0
    for i, item in enumerate(st.session_state.boleta):
      col1, col2, col3 = st.columns([3, 1.5, 0.8])
      uni_item = item.get("unidad", "Unidad")
      with col1:
        st.write(f"**{item['nombre']}** ({item['codigo']})")
        st.caption(
            f"{fmt_stock(item['cantidad'], uni_item)} × S/"
            f" {item['precio_unit']:.2f}"
        )
      with col2:
        st.write(f"**S/ {item['subtotal']:.2f}**")
      with col3:
        if st.button("🗑️", key=f"del_bol_{i}"):
          st.session_state.boleta.pop(i)
          st.rerun()
      total += item["subtotal"]

    st.divider()
    st.markdown(f"### Total a pagar: **S/ {total:.2f}**")

    st.markdown("#### Datos del Cliente")
    col_cli1, col_cli2 = st.columns([2, 1.2])
    with col_cli1:
      cliente_nombre = st.text_input(
          "Nombre del cliente:", placeholder="Ej: Juan Pérez", key="cli_nom"
      ).strip()
    with col_cli2:
      cliente_dni = st.text_input(
          "DNI del cliente:",
          placeholder="Ej: 12345678",
          max_chars=8,
          key="cli_dni",
      ).strip()

    col_v1, col_v2 = st.columns(2)
    with col_v1:
      if st.button("Limpiar boleta", use_container_width=True):
        st.session_state.boleta = []
        st.rerun()
    with col_v2:
      if st.button(
          "Confirmar venta y generar boleta",
          type="primary",
          use_container_width=True,
      ):
        if not cliente_nombre or not cliente_dni:
          st.warning("Por favor, ingresa el nombre y el DNI del cliente.")
        else:
          try:
            todos_cod = ws_productos.col_values(1)
            ahora = datetime.now()
            fecha_str = ahora.strftime("%Y-%m-%d %H:%M:%S")
            nro_boleta = ahora.strftime("%Y%m%d-%H%M%S")
            items_vendidos = list(st.session_state.boleta)

            for item in items_vendidos:
              uni_item = item.get("unidad", "Unidad")
              if item["codigo"] in todos_cod:
                idx = todos_cod.index(item["codigo"]) + 1
                stock_act = limpiar_stock(
                    ws_productos.cell(idx, 8).value, uni_item
                )
                nuevo_stock = max(0, stock_act - item["cantidad"])
                nuevo_stock_limpio = limpiar_stock(nuevo_stock, uni_item)
                ws_productos.update_cell(idx, 8, nuevo_stock_limpio)
              if ws_ventas is not None:
                ws_ventas.append_row(
                    [
                        fecha_str,
                        item["codigo"],
                        item["nombre"],
                        limpiar_stock(item["cantidad"], uni_item),
                        f"{item['precio_unit']:.2f}",
                        f"{item['subtotal']:.2f}",
                        cliente_nombre,
                        cliente_dni,
                    ],
                    value_input_option="RAW",
                )

            st.session_state.ultima_boleta = {
                "nro_boleta": nro_boleta,
                "fecha": ahora.strftime("%d/%m/%Y %H:%M"),
                "cliente_nombre": cliente_nombre,
                "cliente_dni": cliente_dni,
                "items": items_vendidos,
                "total": round(total, 2),
            }
            st.session_state.boleta = []
            st.rerun()
          except Exception as e:
            st.error(f"Error al registrar la venta: {e}")


# ---------- PESTAÑA 4: GESTIONAR INVENTARIO (CRUD) ----------
with tab4:
  accion = st.radio(
      "¿Qué deseas hacer?",
      ["Nuevo Producto", "Editar Producto", "Eliminar Producto"],
      horizontal=True,
  )

  # --- 1. NUEVO PRODUCTO ---
  if accion == "Nuevo Producto":
    n_cod = st.text_input("Código (ej. FER002)", key="n_cod").strip().upper()
    n_nom = st.text_input("Nombre del producto", key="n_nom").strip()
    n_cat = st.text_input("Categoría (ej. Tornillería)", key="n_cat").strip()
    n_tam = st.text_input("Tamaño (ej. 2 pulgadas)", key="n_tam").strip()
    n_uni = st.text_input(
        "Unidad (ej. Unidad, Caja, Kilo, Metro)", value="Unidad", key="n_uni"
    ).strip()
    n_ubi = st.text_input(
        "Ubicación (ej. Pasillo A - Estante 2 - Caja 5)", key="n_ubi"
    ).strip()
    n_prov = st.selectbox("Proveedor:", PROVEEDORES, key="n_prov")

    n_archivo, n_url_manual = selector_foto("nuevo")
    n_es_dec = es_unidad_decimal(n_uni)

    col_s1, col_s2 = st.columns(2)
    with col_s1:
      if n_es_dec:
        n_stock = st.number_input(
            "Stock inicial", min_value=0.0, value=0.0, step=0.5, key="n_stk_d"
        )
      else:
        n_stock = st.number_input(
            "Stock inicial",
            min_value=0,
            value=0,
            step=1,
            format="%d",
            key="n_stk_i",
        )
    with col_s2:
      if n_es_dec:
        n_min = st.number_input(
            "Stock mínimo (avisa en Pedidos)",
            min_value=0.0,
            value=5.0,
            step=0.5,
            key="n_min_d",
        )
      else:
        n_min = st.number_input(
            "Stock mínimo (avisa en Pedidos)",
            min_value=0,
            value=5,
            step=1,
            format="%d",
            key="n_min_i",
        )

    col_p1, col_p2 = st.columns(2)
    with col_p1:
      n_costo_txt = st.text_input(
          "Costo por unidad (S/)", value="0.00", key="n_costo"
      )
    with col_p2:
      n_precio_txt = st.text_input(
          "Precio de venta (S/)", value="0.00", key="n_precio"
      )

    n_costo = parse_num(n_costo_txt)
    n_precio = parse_num(n_precio_txt)
    ganancia_unit = round(n_precio - n_costo, 2)
    n_margen = round((ganancia_unit / n_costo), 4) if n_costo > 0 else 0.0
    margen_pct = n_margen * 100
    ganancia_total = round(ganancia_unit * float(n_stock), 2)

    st.info(
        f"**Ganancia por unidad:** S/ {ganancia_unit:.2f} ({margen_pct:.1f}%)  \n"
        f"**Ganancia total ({fmt_stock(n_stock, n_uni)} en stock):** S/ {ganancia_total:.2f}"
    )

    if st.button("Guardar Producto", type="primary", use_container_width=True):
      if not n_cod or not n_nom:
        st.warning("Ingresa al menos el código y el nombre del producto.")
      else:
        foto_final = ""
        if n_archivo is not None:
          with st.spinner("Guardando imagen en Google Sheets..."):
            foto_final = imagen_a_texto_sheets(n_archivo)
          if not foto_final:
            st.stop()
        elif n_url_manual.startswith("http"):
          foto_final = n_url_manual

        ws_productos.append_row(
            [
                n_cod,
                n_nom,
                n_cat,
                n_tam,
                n_uni,
                n_ubi,
                foto_final,
                limpiar_stock(n_stock, n_uni),
                limpiar_stock(n_min, n_uni),
                f"{n_costo:.2f}",
                f"{n_margen:.4f}",
                f"{n_precio:.2f}",
                n_prov,
            ],
            value_input_option="RAW",
        )
        st.success(f"Producto {n_cod} guardado correctamente.")
        st.rerun()

  # --- 2. EDITAR PRODUCTO ---
  elif accion == "Editar Producto" and not df.empty:
    cod_edit = st.selectbox(
        "Selecciona el producto a editar:", df["codigo"].astype(str).tolist()
    )
    fila_e = df[df["codigo"].astype(str) == cod_edit].iloc[0]
    e_uni = str(fila_e.get("unidad", "Unidad"))
    e_es_dec = es_unidad_decimal(e_uni)

    e_nom = st.text_input(
        "Nombre", value=str(fila_e.get("nombre", "")), key=f"e_nom_{cod_edit}"
    )
    e_ubi = st.text_input(
        "Ubicación",
        value=str(fila_e.get("ubicacion", "")),
        key=f"e_ubi_{cod_edit}",
    )

    prov_actual = str(fila_e.get("proveedor", "")).strip()
    idx_prov = (
        PROVEEDORES.index(prov_actual) if prov_actual in PROVEEDORES else 0
    )
    e_prov = st.selectbox(
        "Proveedor:", PROVEEDORES, index=idx_prov, key=f"e_prov_{cod_edit}"
    )

    e_foto_actual = str(fila_e.get("foto_url", "")).strip()
    if e_foto_actual.startswith("data:image") or e_foto_actual.startswith(
        "http"
    ):
      st.caption("Foto actual:")
      mostrar_imagen(e_foto_actual, width=160)

    e_archivo, e_url_manual = selector_foto(f"edit_{cod_edit}")

    col_es1, col_es2 = st.columns(2)
    with col_es1:
      if e_es_dec:
        e_stock = st.number_input(
            f"Stock actual ({e_uni})",
            value=float(limpiar_stock(fila_e.get("stock_actual", 0), e_uni)),
            step=0.5,
            key=f"e_stk_{cod_edit}",
        )
      else:
        e_stock = st.number_input(
            f"Stock actual ({e_uni})",
            value=int(limpiar_stock(fila_e.get("stock_actual", 0), e_uni)),
            step=1,
            format="%d",
            key=f"e_stk_{cod_edit}",
        )
    with col_es2:
      if e_es_dec:
        e_min = st.number_input(
            "Stock mínimo (avisa en Pedidos)",
            min_value=0.0,
            value=float(limpiar_stock(fila_e.get("stock_minimo", 5), e_uni)),
            step=0.5,
            key=f"e_min_{cod_edit}",
        )
      else:
        e_min = st.number_input(
            "Stock mínimo (avisa en Pedidos)",
            min_value=0,
            value=int(limpiar_stock(fila_e.get("stock_minimo", 5), e_uni)),
            step=1,
            format="%d",
            key=f"e_min_{cod_edit}",
        )

    col_ep1, col_ep2 = st.columns(2)
    with col_ep1:
      e_costo_txt = st.text_input(
          "Costo por unidad (S/)",
          value=f"{parse_num(fila_e.get('costo', 0)):.2f}",
          key=f"e_costo_{cod_edit}",
      )
    with col_ep2:
      e_precio_txt = st.text_input(
          "Precio de venta (S/)",
          value=f"{parse_num(fila_e.get('precio_venta', 0)):.2f}",
          key=f"e_precio_{cod_edit}",
      )

    e_costo = parse_num(e_costo_txt)
    e_precio = parse_num(e_precio_txt)
    e_ganancia_unit = round(e_precio - e_costo, 2)
    e_margen = round((e_ganancia_unit / e_costo), 4) if e_costo > 0 else 0.0
    e_margen_pct = e_margen * 100
    e_ganancia_total = round(e_ganancia_unit * float(e_stock), 2)

    st.info(
        f"**Ganancia por unidad:** S/ {e_ganancia_unit:.2f} ({e_margen_pct:.1f}%)  \n"
        f"**Ganancia total ({fmt_stock(e_stock, e_uni)} en stock):** S/ {e_ganancia_total:.2f}"
    )

    if st.button("Actualizar Producto", type="primary", use_container_width=True):
      e_foto_final = e_foto_actual
      if e_archivo is not None:
        with st.spinner("Guardando imagen en Google Sheets..."):
          nueva_foto = imagen_a_texto_sheets(e_archivo)
        if not nueva_foto:
          st.stop()
        e_foto_final = nueva_foto
      elif e_url_manual.startswith("http"):
        e_foto_final = e_url_manual

      todos_cod = ws_productos.col_values(1)
      idx = todos_cod.index(cod_edit) + 1
      ws_productos.update_cell(idx, 2, e_nom)
      ws_productos.update_cell(idx, 6, e_ubi)
      ws_productos.update_cell(idx, 7, e_foto_final)
      ws_productos.update_cell(idx, 8, limpiar_stock(e_stock, e_uni))
      ws_productos.update_cell(idx, 9, limpiar_stock(e_min, e_uni))
      ws_productos.update(
          range_name=f"J{idx}:M{idx}",
          values=[[f"{e_costo:.2f}", f"{e_margen:.4f}", f"{e_precio:.2f}", e_prov]],
          value_input_option="RAW",
      )
      st.success("Producto actualizado correctamente.")
      st.rerun()

  # --- 3. ELIMINAR PRODUCTO ---
  elif accion == "Eliminar Producto" and not df.empty:
    cod_del = st.selectbox(
        "Selecciona el producto a eliminar:", df["codigo"].astype(str).tolist()
    )
    fila_d = df[df["codigo"].astype(str) == cod_del].iloc[0]
    st.warning(
        f"¿Seguro que deseas eliminar **{fila_d.get('nombre', '')}**"
        f" ({cod_del})?"
    )
    if st.button("Confirmar eliminación", type="primary"):
      todos_cod = ws_productos.col_values(1)
      idx = todos_cod.index(cod_del) + 1
      ws_productos.delete_rows(idx)
      st.success(f"Producto {cod_del} eliminado.")
      st.rerun()
