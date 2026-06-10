import streamlit as st
import sqlite3
import pandas as pd
from datetime import date

# -------------------------
# CONFIGURACIÓN
# -------------------------

st.set_page_config(
    page_title="Agenda Médica",
    page_icon="🏥",
    layout="wide"
)

HORARIOS = [
    "08:00","08:30",
    "09:00","09:30",
    "10:00","10:30",
    "11:00","11:30",
    "12:00","12:30",
    "14:00","14:30",
    "15:00","15:30",
    "16:00","16:30",
    "17:00","17:30"
]

# -------------------------
# BASE DE DATOS
# -------------------------

conn = sqlite3.connect(
    "agenda_medica.db",
    check_same_thread=False
)

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS reservas(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT,
    rut TEXT,
    telefono TEXT,
    correo TEXT,
    tipo TEXT,
    fecha TEXT,
    hora TEXT
)
""")

conn.commit()

# -------------------------
# TÍTULO
# -------------------------

st.title("🏥 Agenda Médica")
st.markdown("Sistema de reserva de horas")

# -------------------------
# FORMULARIO
# -------------------------

with st.form("reserva"):

    st.subheader("Datos del paciente")

    nombre = st.text_input("Nombre completo")

    rut = st.text_input("RUT")

    telefono = st.text_input("Teléfono")

    correo = st.text_input("Correo electrónico")

    tipo = st.selectbox(
        "Tipo de atención",
        [
            "Presencial",
            "Telemedicina"
        ]
    )

    fecha = st.date_input(
        "Fecha de atención",
        min_value=date.today()
    )

    cursor.execute(
        """
        SELECT hora
        FROM reservas
        WHERE fecha = ?
        """,
        (str(fecha),)
    )

    ocupadas = [fila[0] for fila in cursor.fetchall()]

    disponibles = [
        h for h in HORARIOS
        if h not in ocupadas
    ]

    if disponibles:

        hora = st.selectbox(
            "Hora disponible",
            disponibles
        )

    else:

        st.warning(
            "No quedan horas disponibles para esta fecha."
        )

        hora = None

    enviar = st.form_submit_button(
        "Reservar Hora"
    )

# -------------------------
# GUARDAR RESERVA
# -------------------------

if enviar:

    if not nombre:
        st.error("Ingrese el nombre.")
    elif not rut:
        st.error("Ingrese el RUT.")
    elif hora is None:
        st.error("No existen horas disponibles.")
    else:

        cursor.execute(
            """
            INSERT INTO reservas(
                nombre,
                rut,
                telefono,
                correo,
                tipo,
                fecha,
                hora
            )
            VALUES (?,?,?,?,?,?,?)
            """,
            (
                nombre,
                rut,
                telefono,
                correo,
                tipo,
                str(fecha),
                hora
            )
        )

        conn.commit()

        st.success(
            f"Hora reservada para {nombre} el {fecha} a las {hora}"
        )

# -------------------------
# PANEL ADMINISTRADOR
# -------------------------

st.divider()

st.subheader("📋 Reservas registradas")

df = pd.read_sql_query(
    """
    SELECT *
    FROM reservas
    ORDER BY fecha,hora
    """,
    conn
)

st.dataframe(
    df,
    use_container_width=True
)

# -------------------------
# EXPORTAR EXCEL
# -------------------------

if not df.empty:

    archivo = "reservas.xlsx"

    df.to_excel(
        archivo,
        index=False
    )

    with open(
        archivo,
        "rb"
    ) as f:

        st.download_button(
            "📥 Descargar Excel",
            f,
            file_name="reservas.xlsx"
        )