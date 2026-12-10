import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Monitor Biomédico OCGN", layout="wide")

# Paleta de colores del proyecto
PALETTE = ["#B517FF", "#D000D8", "#FF5ACD", "#FF6B4A", "#FF3F5E"]
BG_COLOR = "#F4F0FF"

st.markdown(
    f"""
    <style>
    .stApp {{
        background-color: {BG_COLOR};
    }}
    div[data-testid="stMetric"] {{
        background-color: #FFFFFF;
        border-left: 5px solid #B517FF;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.06);
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

@st.cache_data
def load_data():
    df_bio = pd.read_csv(
        "Detallado_Equipo_Biomedico.csv",
        sep=";",
        na_values=["-"],
        encoding="utf-8-sig",
    )
    df_est = pd.read_csv(
        "Detalle_Equipo_Estados.csv",
        sep=";",
        na_values=["-"],
        encoding="utf-8-sig",
    )

    # Limpieza de Detallado_Equipo_Biomedico
    df_bio["Criticidad_Num"] = (
        df_bio["Criticidad"].astype(str).str.replace("%", "", regex=False).astype(float)
    )
    df_bio["Tiempo_Falla_Días"] = pd.to_numeric(
        df_bio["Tiempo_Falla_Días"], errors="coerce"
    )
    df_bio["Fecha_Reporte"] = pd.to_datetime(
        df_bio["Fecha_Reporte"], dayfirst=True, errors="coerce"
    )
    df_bio["Fecha_Vuelta_al_Servicio"] = pd.to_datetime(
        df_bio["Fecha_Vuelta_al_Servicio"], dayfirst=True, errors="coerce"
    )
    df_bio["Equipo_Modelo"] = (
        df_bio["Equipo"].astype(str).str.strip()
        + "-"
        + df_bio["Marca"].astype(str).str.strip()
        + "-"
        + df_bio["Modelo"].astype(str).str.strip()
        + "-"
        + df_bio["Serial"].astype(str).str.strip()
    )

    # Limpieza de Detalle_Equipo_Estados
    df_est["Criticidad_Num"] = (
        df_est["Criticidad"].astype(str).str.replace("%", "", regex=False).astype(float)
    )
    df_est["Fecha"] = pd.to_datetime(
        df_est["Fecha"], dayfirst=True, errors="coerce"
    )
    df_est["Gestion"] = df_est["Gestion"].fillna("SIN GESTIÓN")

    return df_bio, df_est

df_bio, df_est = load_data()

st.title("Tablero de Control — Equipos Biomédicos OCGN")

# Filtros laterales
with st.sidebar:
    st.header("Filtros")
    servicios = sorted(df_bio["Servicio"].dropna().unique())
    sel_servicio = st.multiselect("Servicio", servicios, default=servicios)
    estados_bio = sorted(df_bio["Estado"].dropna().unique())
    sel_estado = st.multiselect("Estado (Inventario)", estados_bio, default=estados_bio)

df_bio_f = df_bio[
    df_bio["Servicio"].isin(sel_servicio) & df_bio["Estado"].isin(sel_estado)
]
equipos_filtrados = df_bio_f["Equipo_Modelo"].unique()
df_est_f = df_est[df_est["Equipo_Modelo"].isin(equipos_filtrados)]

tab1, tab2, tab3 = st.tabs(
    ["Inventario y Fallas", "Histórico Diario de Estados", "Detalle de Registros"]
)

with tab1:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Equipos Únicos", df_bio_f["Equipo_Modelo"].nunique())
    c2.metric("Eventos Reportados", df_bio_f["Fecha_Reporte"].notna().sum())
    prom_falla = df_bio_f["Tiempo_Falla_Días"].mean()
    c3.metric(
        "Promedio Falla (Días)",
        f"{prom_falla:.1f}" if pd.notna(prom_falla) else "0.0",
    )
    c4.metric(
        "Criticidad Promedio",
        f"{df_bio_f['Criticidad_Num'].mean():.1f}%",
    )

    col_g1, col_g2 = st.columns(2)
    with col_g1:
        fig_est = px.pie(
            df_bio_f,
            names="Estado",
            title="Distribución por Estado Actual",
            color_discrete_sequence=PALETTE,
            hole=0.45,
        )
        fig_est.update_layout(paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_est, use_container_width=True)

    with col_g2:
        fallas_resp = (
            df_bio_f.dropna(subset=["Responsable"])
            .groupby("Responsable", as_index=False)["Tiempo_Falla_Días"]
            .sum()
        )
        fig_resp = px.bar(
            fallas_resp,
            x="Responsable",
            y="Tiempo_Falla_Días",
            title="Días de Falla Acumulados por Responsable",
            color="Responsable",
            color_discrete_sequence=PALETTE,
        )
        fig_resp.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)"
        )
        st.plotly_chart(fig_resp, use_container_width=True)

with tab2:
    if not df_est_f.empty:
        serie_estados = (
            df_est_f.groupby(["Fecha", "Estado"], as_index=False)
            .size()
            .rename(columns={"size": "Cantidad"})
        )
        fig_time = px.area(
            serie_estados,
            x="Fecha",
            y="Cantidad",
            color="Estado",
            title="Evolución Diaria de Estados Operativos",
            color_discrete_sequence=PALETTE,
        )
        fig_time.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)"
        )
        st.plotly_chart(fig_time, use_container_width=True)
    else:
        st.info("No hay registros históricos para los filtros seleccionados.")

with tab3:
    st.subheader("Detallado de Equipos Biomédicos")
    st.dataframe(df_bio_f, use_container_width=True)
