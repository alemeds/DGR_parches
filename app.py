import streamlit as st
from PIL import Image
import pathlib
from datetime import datetime
import gspread
from google.oauth2.service_account import Credentials

# ── Config ──────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="DGR Colón 2026 — Pedido de Parches",
    page_icon="🏍️",
    layout="centered",
)

PRECIO_UNITARIO = 8000
IMG_DIR = pathlib.Path("images")
THUMB_SIZE = (320, 320)
SHEET_NAME = "DGR Colón 2026 — Pedidos"
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

PARCHES = [
    {
        "id": "blanco",
        "nombre": "Parche Blanco",
        "descripcion": "Diseño COLÓN 2026 — fondo blanco, bordado negro",
        "imagen": "colon blanco.jpeg",
    },
    {
        "id": "amarillo",
        "nombre": "Parche Amarillo",
        "descripcion": "Diseño COLÓN 2026 — fondo amarillo, bordado negro",
        "imagen": "colon amarillo.jpeg",
    },
    {
        "id": "rojo",
        "nombre": "Parche Rojo",
        "descripcion": "Diseño COLÓN 2026 — fondo rojo, bordado blanco",
        "imagen": "colon rojo.jpeg",
    },
    {
        "id": "circular",
        "nombre": "Parche Circular DGR",
        "descripcion": "The Distinguished Gentleman's Ride — circular rojo y blanco",
        "imagen": "Colon Clasico.jpeg",
    },
]

HEADER = (
    ["Fecha y hora", "Nombre", "Teléfono"]
    + [p["nombre"] for p in PARCHES]
    + ["Total ($)", "Notas"]
)


@st.cache_resource
def get_sheet():
    creds = Credentials.from_service_account_info(
        st.secrets["gcp_service_account"], scopes=SCOPES
    )
    client = gspread.authorize(creds)
    try:
        sheet = client.open(SHEET_NAME).sheet1
    except gspread.SpreadsheetNotFound:
        spreadsheet = client.create(SHEET_NAME)
        spreadsheet.share(st.secrets["sheet_owner_email"], perm_type="user", role="writer")
        sheet = spreadsheet.sheet1
        sheet.append_row(HEADER)
    # Agregar encabezado si la hoja está vacía
    if sheet.row_count == 0 or sheet.row_values(1) != HEADER:
        sheet.insert_row(HEADER, 1)
    return sheet


def guardar_pedido(nombre: str, telefono: str, cantidades: dict, total: int, notas: str):
    sheet = get_sheet()
    row = (
        [datetime.now().strftime("%Y-%m-%d %H:%M"), nombre, telefono]
        + [cantidades.get(p["id"], 0) for p in PARCHES]
        + [total, notas]
    )
    sheet.append_row(row, value_input_option="RAW")


def load_thumb(filename: str):
    path = IMG_DIR / filename
    if not path.exists():
        return None
    img = Image.open(path).convert("RGB")
    img.thumbnail(THUMB_SIZE, Image.LANCZOS)
    canvas = Image.new("RGB", THUMB_SIZE, (245, 245, 245))
    offset = ((THUMB_SIZE[0] - img.width) // 2, (THUMB_SIZE[1] - img.height) // 2)
    canvas.paste(img, offset)
    return canvas


# ── Header ───────────────────────────────────────────────────────────────────
st.markdown(
    """
    <div style="text-align:center; padding: 1.5rem 0 0.5rem;">
        <h1 style="font-size:2rem; margin-bottom:0.2rem;">🏍️ DGR Colón 2026</h1>
        <p style="color:#888; font-size:1rem;">
            Distinguished Gentleman's Ride &mdash; Pedido de Parches
        </p>
        <hr style="border-color:#333; margin-top:1rem;">
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    f"**Precio por parche:** `${PRECIO_UNITARIO:,.0f}` pesos (envío incluido) · "
    "Completá el formulario y te contactamos para coordinar el pago y la entrega."
)

# ── Catálogo ─────────────────────────────────────────────────────────────────
st.subheader("Catálogo")

cols = st.columns(2, gap="medium")
cantidades: dict[str, int] = {}

for i, parche in enumerate(PARCHES):
    with cols[i % 2]:
        img = load_thumb(parche["imagen"])
        if img:
            st.image(img, use_container_width=True)
        else:
            st.markdown(
                "<div style='height:320px; background:#2a2a2a; border-radius:8px;"
                " display:flex; align-items:center; justify-content:center;"
                " color:#666; font-size:0.85rem;'>imagen no disponible</div>",
                unsafe_allow_html=True,
            )
        st.markdown(f"**{parche['nombre']}**")
        st.caption(parche["descripcion"])
        cant = st.number_input(
            f"Cantidad — {parche['nombre']}",
            min_value=0,
            max_value=20,
            value=0,
            step=1,
            key=parche["id"],
            label_visibility="collapsed",
        )
        cantidades[parche["id"]] = cant

# ── Resumen ───────────────────────────────────────────────────────────────────
total_unidades = sum(cantidades.values())
total_precio = total_unidades * PRECIO_UNITARIO

st.markdown("---")

if total_unidades > 0:
    st.markdown(
        f"**Resumen:** {total_unidades} parche{'s' if total_unidades > 1 else ''} "
        f"→ **`${total_precio:,.0f}` pesos**"
    )
    detalle = "  |  ".join(
        f"{PARCHES[i]['nombre']}: {cantidades[p['id']]}"
        for i, p in enumerate(PARCHES)
        if cantidades[p["id"]] > 0
    )
    st.caption(detalle)
else:
    st.info("Seleccioná al menos un parche para continuar.")

# ── Datos de contacto ─────────────────────────────────────────────────────────
st.subheader("Tus datos")

col_n, col_t = st.columns(2)
with col_n:
    nombre = st.text_input("Nombre y apellido", placeholder="Juan Pérez")
with col_t:
    telefono = st.text_input("Número de teléfono / WhatsApp", placeholder="+54 9 351 123-4567")

notas = st.text_area(
    "Notas adicionales (opcional)",
    placeholder="Dirección, forma de entrega, etc.",
    height=80,
)

# ── Submit ────────────────────────────────────────────────────────────────────
st.markdown("")
enviar = st.button(
    "✅ Confirmar pedido",
    type="primary",
    use_container_width=True,
    disabled=(total_unidades == 0),
)

if enviar:
    errores = []
    if not nombre.strip():
        errores.append("Ingresá tu nombre.")
    if not telefono.strip():
        errores.append("Ingresá tu número de teléfono.")

    if errores:
        for e in errores:
            st.error(e)
    else:
        try:
            guardar_pedido(nombre.strip(), telefono.strip(), cantidades, total_precio, notas.strip())
            st.success(
                f"¡Pedido registrado, {nombre.split()[0]}! "
                f"Te contactamos al {telefono} para coordinar el pago. 🤙"
            )
            st.balloons()
            lineas = "".join(
                f"- {PARCHES[i]['nombre']}: {cantidades[p['id']]} unidad{'es' if cantidades[p['id']] > 1 else ''}\n"
                for i, p in enumerate(PARCHES)
                if cantidades[p["id"]] > 0
            )
            st.markdown(f"**Resumen de tu pedido:**\n{lineas}**Total: `${total_precio:,.0f}` pesos**")
        except Exception as e:
            st.error(f"Error al guardar el pedido. Intentá de nuevo o contactanos directamente. ({e})")

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <div style="text-align:center; color:#555; font-size:0.78rem; padding:2rem 0 1rem;">
        DGR Colón 2026 &mdash; Distinguished Gentleman's Ride
    </div>
    """,
    unsafe_allow_html=True,
)
