import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Equipos Críticos Biomédicos | OCGN",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------
# 1. PALETAS DE COLORES (CLARO / OSCURO)
# ---------------------------------------------------------
THEMES = {
    "Claro": {
        "bg": "#F4F5FA",
        "card": "#FFFFFF",
        "text": "#17172E",
        "subtext": "#5A5A72",
        "border": "#B41478",
        "grid": "#E2E4F0",
        "primary": "#B41478",    # Magenta
        "secondary": "#FF5638",  # Coral
        "accent": "#9B91FF",     # Lavanda digital
        "mint": "#B5EDE4",       # Menta
        "palette": ["#B41478", "#FF5638", "#9B91FF", "#B5EDE4", "#6C63FF"],
    },
    "Oscuro": {
        "bg": "#090914",         # Negro profundo
        "card": "#17172E",       # Azul noche
        "text": "#F4F5FA",
        "subtext": "#A8A8C2",
        "border": "#B41478",
        "grid": "#262645",
        "primary": "#B41478",    # Magenta
        "secondary": "#FF5638",  # Coral
        "accent": "#6C63FF",     # Violeta digital
        "mint": "#9B91FF",
        "palette": ["#B41478", "#FF5638", "#6C63FF", "#9B91FF", "#B5EDE4"],
    },
}

# ---------------------------------------------------------
# 2. ESTADO DE SESIÓN PARA FILTRADO CRUZADO (CLIC)
# ---------------------------------------------------------
for key in ["cf_servicio", "cf_estado", "cf_equipo", "cf_equipo_modelo"]:
    if key not in st.session_state:
        st.session_state[key] = None


def reset_cross_filters():
    st.session_state.cf_servicio = None
    st.session_state.cf_estado = None
    st.session_state.cf_equipo = None
    st.session_state.cf_equipo_modelo = None


# ---------------------------------------------------------
# 3. BARRA LATERAL: NAVEGACIÓN Y MODO DE TEMA
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("### zentria")
    st.caption("14.3.1 ADM - Equipos Biomédicos")
    modo = st.radio("Tema visual", ["Claro", "Oscuro"], horizontal=True)
    T = THEMES[modo]

    st.divider()
    vista = st.radio(
        "Módulo",
        [
            "Equipos Críticos Biomédicos",
            "Detalle Equipos Críticos Biomédicos",
            "Disponibilidad de Equipos",
        ],
        index=0,
    )

    if any(
        [
            st.session_state.cf_servicio,
            st.session_state.cf_estado,
            st.session_state.cf_equipo,
            st.session_state.cf_equipo_modelo,
        ]
    ):
        st.divider()
        st.info("Filtro interactivo activo")
        if st.button("Limpiar selección cruzada", use_container_width=True):
            reset_cross_filters()
            st.rerun()

# ---------------------------------------------------------
# 4. CSS Y TRANSICIONES SUAVES
# ---------------------------------------------------------
st.markdown(
    f"""
    <style>
    @keyframes fadeSlideIn {{
        0% {{ opacity: 0; transform: translateY(6px); }}
        100% {{ opacity: 1; transform: translateY(0); }}
    }}

    .stApp {{
        background-color: {T['bg']};
        color: {T['text']};
        transition: background-color 0.45s ease, color 0.45s ease;
    }}

    section[data-testid="stSidebar"] {{
        background-color: {T['card']};
        border-right: 1px solid {T['grid']};
        transition: background-color 0.45s ease;
    }}

    /* Banner superior */
    .header-banner {{
        background-color: {T['card']};
        border-bottom: 3px solid {T['primary']};
        padding: 18px 24px;
        border-radius: 10px;
        margin-bottom: 18px;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.08);
        animation: fadeSlideIn 0.5s cubic-bezier(0.22, 1, 0.36, 1);
        transition: all 0.4s ease;
    }}
    .header-banner h1 {{
        margin: 0;
        font-size: 1.65rem;
        color: {T['text']};
        font-weight: 700;
    }}
    .header-banner p {{
        margin: 4px 0 0 0;
        font-size: 0.9rem;
        color: {T['subtext']};
    }}

    /* Tarjetas KPI izquierdas */
    .kpi-card {{
        background-color: {T['card']};
        border: 1.5px solid {T['border']};
        border-radius: 12px;
        padding: 14px 12px;
        text-align: center;
        margin-bottom: 14px;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.06);
        animation: fadeSlideIn 0.45s cubic-bezier(0.22, 1, 0.36, 1);
        transition: transform 0.25s ease, box-shadow 0.25s ease, background-color 0.4s ease;
    }}
    .kpi-card:hover {{
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(180, 20, 120, 0.18);
    }}
    .kpi-title {{
        font-size: 0.85rem;
        color: {T['subtext']};
        font-weight: 600;
        margin-bottom: 4px;
    }}
    .kpi-value {{
        font-size: 1.75rem;
        color: {T['primary']};
        font-weight: 800;
        letter-spacing: -0.5px;
        transition: color 0.3s ease;
    }}

    /* Encabezados de sección */
    .section-header {{
        font-size: 0.95rem;
        font-weight: 700;
        color: {T['text']};
        border-bottom: 2px solid {T['primary']};
        padding-bottom: 6px;
        margin-bottom: 12px;
        text-transform: uppercase;
        letter-spacing: 0.4px;
    }}

    /* Contenedores de gráficos */
    div[data-testid="stPlotlyChart"], div[data-testid="stDataFrame"] {{
        background-color: {T['card']};
        border-radius: 12px;
        padding: 8px;
        border: 1px solid {T['grid']};
        animation: fadeSlideIn 0.5s cubic-bezier(0.22, 1, 0.36, 1);
        transition: all 0.4s ease;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# 5. CARGA Y PREPARACIÓN DE DATOS
# ---------------------------------------------------------
def read_csv_safe(path):
    for enc in ("utf-8-sig", "cp1252", "latin1"):
        try:
            return pd.read_csv(
                path,
                sep=";",
                na_values=["-"],
                encoding=enc,
            )
        except UnicodeDecodeError:
            continue
    return pd.read_csv(
        path,
        sep=";",
        na_values=["-"],
        encoding="latin1",
        encoding_errors="replace",
    )

@st.cache_data
def load_data():
    df_bio = read_csv_safe("Detallado_Equipo_Biomedico.csv")
    df_est = read_csv_safe("Detalle_Equipo_Estados.csv")

    for col in ["Clinica", "Sede", "Servicio", "Equipo", "Marca", "Modelo", "Serial", "Estado"]:
        if col in df_bio.columns:
            df_bio[col] = df_bio[col].astype(str).str.strip()

    df_bio["Criticidad_Num"] = (
        df_bio["Criticidad"].astype(str).str.replace("%", "", regex=False).astype(float)
    )
    df_bio["Fecha_Reporte"] = pd.to_datetime(
        df_bio["Fecha_Reporte"], dayfirst=True, errors="coerce"
    )
    df_bio["Equipo_Modelo"] = (
        df_bio["Equipo"] + "-" + df_bio["Marca"] + "-" + df_bio["Modelo"] + "-" + df_bio["Serial"]
    )

    # Deduplicar inventario único por equipo físico (priorizando estado crítico si hay duplicados)
    prioridad_estado = {"FUERA DE SERVICIO": 1, "OPERATIVO CON FALLAS": 2, "OPERATIVO": 3}
    df_bio["_prio"] = df_bio["Estado"].map(prioridad_estado).fillna(4)
    df_inv = (
        df_bio.sort_values("_prio")
        .drop_duplicates(subset=["Equipo_Modelo"], keep="first")
        .drop(columns=["_prio"])
    )

    # Histórico de estados
    df_est["Equipo_Modelo"] = df_est["Equipo_Modelo"].astype(str).str.strip()
    df_est["Estado"] = df_est["Estado"].astype(str).str.strip()
    df_est["Fecha"] = pd.to_datetime(df_est["Fecha"], dayfirst=True, errors="coerce")
    df_est["Año"] = df_est["Fecha"].dt.year.fillna(0).astype(int)
    df_est["Mes"] = df_est["Fecha"].dt.month_name()
    df_est["Día"] = df_est["Fecha"].dt.day.fillna(0).astype(int)

    return df_bio, df_inv, df_est


df_bio_raw, df_inv_base, df_est_raw = load_data()

# ---------------------------------------------------------
# 6. ENCABEZADO Y FILTROS SUPERIORES
# ---------------------------------------------------------
st.markdown(
    f"""
    <div class="header-banner">
        <h1>{vista}</h1>
        <p>14.3.1 ADM - Equipos Biomédicos - OCGN</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Fila de filtros superiores (Año, Mes, Día, Equipo, Equipo_Modelo)
f1, f2, f3, f4, f5 = st.columns(5)

anios = ["Todos"] + sorted([a for a in df_est_raw["Año"].unique() if a > 0], reverse=True)
sel_anio = f1.selectbox("Año", anios)

meses = ["Todos"] + sorted(df_est_raw["Mes"].dropna().unique().tolist())
sel_mes = f2.selectbox("Mes", meses)

dias = ["Todos"] + sorted([d for d in df_est_raw["Día"].unique() if d > 0])
sel_dia = f3.selectbox("Día", dias)

equipos_opts = ["Todos"] + sorted(df_inv_base["Equipo"].dropna().unique().tolist())
idx_eq = (
    equipos_opts.index(st.session_state.cf_equipo)
    if st.session_state.cf_equipo in equipos_opts
    else 0
)
sel_equipo = f4.selectbox("Equipo", equipos_opts, index=idx_eq)

modelos_opts = ["Todos"] + sorted(df_inv_base["Equipo_Modelo"].dropna().unique().tolist())
sel_modelo = f5.selectbox("Equipo_Modelo", modelos_opts)

# Aplicar filtros globales + filtros cruzados por clic
df_inv = df_inv_base.copy()
df_est = df_est_raw.copy()

if sel_anio != "Todos":
    df_est = df_est[df_est["Año"] == sel_anio]
if sel_mes != "Todos":
    df_est = df_est[df_est["Mes"] == sel_mes]
if sel_dia != "Todos":
    df_est = df_est[df_est["Día"] == sel_dia]
if sel_equipo != "Todos":
    df_inv = df_inv[df_inv["Equipo"] == sel_equipo]
if sel_modelo != "Todos":
    df_inv = df_inv[df_inv["Equipo_Modelo"] == sel_modelo]

# Filtros cruzados activos (desde clics en gráficas o tabla)
if st.session_state.cf_servicio:
    df_inv = df_inv[df_inv["Servicio"] == st.session_state.cf_servicio]
if st.session_state.cf_estado:
    df_inv = df_inv[df_inv["Estado"] == st.session_state.cf_estado]
if st.session_state.cf_equipo_modelo:
    df_inv = df_inv[df_inv["Equipo_Modelo"] == st.session_state.cf_equipo_modelo]

# Sincronizar histórico con los equipos filtrados
df_est = df_est[df_est["Equipo_Modelo"].isin(df_inv["Equipo_Modelo"].unique())]

# ---------------------------------------------------------
# 7. HELPER PARA GRÁFICOS CON TRANSICIÓN SUAVE
# ---------------------------------------------------------
def style_plotly(fig, height=250):
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=20, t=32, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=T["text"], size=11),
        title_font=dict(size=12, color=T["text"]),
        transition=dict(duration=550, easing="cubic-in-out"),
        showlegend=False,
    )
    fig.update_xaxes(showgrid=True, gridcolor=T["grid"], zeroline=False)
    fig.update_yaxes(showgrid=False, categoryorder="total ascending")
    return fig


# ---------------------------------------------------------
# 8. CUERPO PRINCIPAL: COLUMNA KPI + 3 COLUMNAS DE VISUALIZACIÓN
# ---------------------------------------------------------
if vista == "Equipos Críticos Biomédicos":
    col_kpi, col_main = st.columns([1.15, 4.85], gap="medium")

    # --- COLUMNA IZQUIERDA: TARJETAS KPI ---
    with col_kpi:
        ultima_fecha = (
            df_est["Fecha"].max().strftime("%d/%m/%Y")
            if not df_est.empty and pd.notna(df_est["Fecha"].max())
            else "04/12/2026"
        )
        cnt_fuera = int((df_inv["Estado"] == "FUERA DE SERVICIO").sum())
        cnt_fallas = int((df_inv["Estado"] == "OPERATIVO CON FALLAS").sum())
        cnt_operativo = int((df_inv["Estado"] == "OPERATIVO").sum())
        cnt_total = len(df_inv)

        kpis = [
            ("Última Actualización", ultima_fecha),
            ("Equipos Fuera de Servicio", f"{cnt_fuera:,}".replace(",", ".")),
            ("Equipos Operativo con fallas", f"{cnt_fallas:,}".replace(",", ".")),
            ("Equipos Operativo", f"{cnt_operativo:,}".replace(",", ".")),
            ("Equipos Total", f"{cnt_total:,}".replace(",", ".")),
        ]
        for titulo, valor in kpis:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-title">{titulo}</div>
                    <div class="kpi-value">{valor}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # --- ZONA DERECHA: 3 COLUMNAS SUPERIORES + TABLA INFERIOR ---
    with col_main:
        c1, c2, c3 = st.columns(3, gap="medium")

        # === COLUMNA 1: EQUIPOS FUERA DE SERVICIO ===
        with c1:
            st.markdown(
                '<div class="section-header">EQUIPOS FUERA DE SERVICIO</div>',
                unsafe_allow_html=True,
            )
            df_fs = df_inv[df_inv["Estado"] == "FUERA DE SERVICIO"]

            # Barras por servicio
            serv_fs = (
                df_fs.groupby("Servicio", as_index=False)
                .size()
                .rename(columns={"size": "Equipos"})
            )
            fig_fs_bar = px.bar(
                serv_fs,
                x="Equipos",
                y="Servicio",
                orientation="h",
                text="Equipos",
                title="% Equipos por servicio",
                color_discrete_sequence=[T["primary"]],
            )
            fig_fs_bar.update_traces(textposition="outside")
            style_plotly(fig_fs_bar, height=230)
            ev_fs_bar = st.plotly_chart(
                fig_fs_bar,
                use_container_width=True,
                on_select="rerun",
                selection_mode="points",
                key="chart_fs_bar",
            )
            if ev_fs_bar and ev_fs_bar.selection and ev_fs_bar.selection.points:
                clicked_serv = ev_fs_bar.selection.points[0]["y"]
                st.session_state.cf_servicio = (
                    None if st.session_state.cf_servicio == clicked_serv else clicked_serv
                )
                st.rerun()

            # Treemap por equipo
            tree_fs = (
                df_fs.groupby("Equipo_Modelo", as_index=False)
                .size()
                .rename(columns={"size": "Equipos"})
            )
            if not tree_fs.empty:
                fig_fs_tree = px.treemap(
                    tree_fs,
                    path=["Equipo_Modelo"],
                    values="Equipos",
                    title="Equipos biomédicos por tipo:",
                    color="Equipo_Modelo",
                    color_discrete_sequence=T["palette"],
                )
                fig_fs_tree.update_layout(
                    height=220,
                    margin=dict(l=8, r=8, t=32, b=8),
                    paper_bgcolor="rgba(0,0,0,0)",
                    font=dict(color=T["text"], size=10),
                    transition=dict(duration=550, easing="cubic-in-out"),
                )
                ev_fs_tree = st.plotly_chart(
                    fig_fs_tree,
                    use_container_width=True,
                    on_select="rerun",
                    selection_mode="points",
                    key="chart_fs_tree",
                )
                if ev_fs_tree and ev_fs_tree.selection and ev_fs_tree.selection.points:
                    clicked_mod = ev_fs_tree.selection.points[0].get("label")
                    if clicked_mod:
                        st.session_state.cf_equipo_modelo = (
                            None
                            if st.session_state.cf_equipo_modelo == clicked_mod
                            else clicked_mod
                        )
                        st.rerun()
            else:
                st.info("Sin equipos fuera de servicio en esta selección.")

        # === COLUMNA 2: EQUIPOS OPERATIVOS CON FALLAS ===
        with c2:
            st.markdown(
                '<div class="section-header">EQUIPOS OPERATIVOS CON FALLAS</div>',
                unsafe_allow_html=True,
            )
            df_of = df_inv[df_inv["Estado"] == "OPERATIVO CON FALLAS"]

            serv_of = (
                df_of.groupby("Servicio", as_index=False)
                .size()
                .rename(columns={"size": "Equipos"})
            )
            fig_of_bar = px.bar(
                serv_of,
                x="Equipos",
                y="Servicio",
                orientation="h",
                text="Equipos",
                title="% Equipos por servicio",
                color_discrete_sequence=[T["primary"]],
            )
            fig_of_bar.update_traces(textposition="outside")
            style_plotly(fig_of_bar, height=230)
            ev_of_bar = st.plotly_chart(
                fig_of_bar,
                use_container_width=True,
                on_select="rerun",
                selection_mode="points",
                key="chart_of_bar",
            )
            if ev_of_bar and ev_of_bar.selection and ev_of_bar.selection.points:
                clicked_serv = ev_of_bar.selection.points[0]["y"]
                st.session_state.cf_servicio = (
                    None if st.session_state.cf_servicio == clicked_serv else clicked_serv
                )
                st.rerun()

            tree_of = (
                df_of.groupby("Equipo_Modelo", as_index=False)
                .size()
                .rename(columns={"size": "Equipos"})
            )
            if not tree_of.empty:
                fig_of_tree = px.treemap(
                    tree_of,
                    path=["Equipo_Modelo"],
                    values="Equipos",
                    title="Equipos biomédicos por tipo:",
                    color="Equipo_Modelo",
                    color_discrete_sequence=T["palette"],
                )
                fig_of_tree.update_layout(
                    height=220,
                    margin=dict(l=8, r=8, t=32, b=8),
                    paper_bgcolor="rgba(0,0,0,0)",
                    font=dict(color=T["text"], size=10),
                    transition=dict(duration=550, easing="cubic-in-out"),
                )
                ev_of_tree = st.plotly_chart(
                    fig_of_tree,
                    use_container_width=True,
                    on_select="rerun",
                    selection_mode="points",
                    key="chart_of_tree",
                )
                if ev_of_tree and ev_of_tree.selection and ev_of_tree.selection.points:
                    clicked_mod = ev_of_tree.selection.points[0].get("label")
                    if clicked_mod:
                        st.session_state.cf_equipo_modelo = (
                            None
                            if st.session_state.cf_equipo_modelo == clicked_mod
                            else clicked_mod
                        )
                        st.rerun()
            else:
                st.info("Sin equipos con fallas en esta selección.")

        # === COLUMNA 3: EQUIPOS DISPONIBLES + INVENTARIO INTERACTIVO ===
        with c3:
            st.markdown(
                '<div class="section-header">EQUIPOS DISPONIBLES</div>',
                unsafe_allow_html=True,
            )
            disp_df = (
                df_inv.groupby("Estado", as_index=False)
                .size()
                .rename(columns={"size": "Equipos"})
            )
            fig_disp = px.bar(
                disp_df,
                x="Equipos",
                y="Estado",
                orientation="h",
                text="Equipos",
                color_discrete_sequence=[T["primary"]],
            )
            fig_disp.update_traces(textposition="outside")
            style_plotly(fig_disp, height=195)
            ev_disp = st.plotly_chart(
                fig_disp,
                use_container_width=True,
                on_select="rerun",
                selection_mode="points",
                key="chart_disp",
            )
            if ev_disp and ev_disp.selection and ev_disp.selection.points:
                clicked_est = ev_disp.selection.points[0]["y"]
                st.session_state.cf_estado = (
                    None if st.session_state.cf_estado == clicked_est else clicked_est
                )
                st.rerun()

            st.markdown("**Inventario Equipos Críticos** *(Haz clic en una fila para filtrar)*")
            inv_tabla = (
                df_inv_base.groupby("Equipo", as_index=False)
                .size()
                .rename(columns={"size": "Equipos"})
                .sort_values("Equipo")
            )
            ev_tabla = st.dataframe(
                inv_tabla,
                use_container_width=True,
                height=215,
                hide_index=True,
                on_select="rerun",
                selection_mode="single-row",
                key="tabla_inventario",
            )
            if ev_tabla and ev_tabla.selection and ev_tabla.selection.rows:
                row_idx = ev_tabla.selection.rows[0]
                equipo_seleccionado = inv_tabla.iloc[row_idx]["Equipo"]
                if st.session_state.cf_equipo != equipo_seleccionado:
                    st.session_state.cf_equipo = equipo_seleccionado
                    st.rerun()
            elif (
                ev_tabla
                and ev_tabla.selection
                and len(ev_tabla.selection.rows) == 0
                and st.session_state.cf_equipo is not None
            ):
                st.session_state.cf_equipo = None
                st.rerun()

            st.download_button(
                "Descargar CSV",
                data=inv_tabla.to_csv(index=False, sep=";").encode("utf-8-sig"),
                file_name="inventario_equipos_criticos.csv",
                mime="text/csv",
            )

        # === TABLA INFERIOR: % OPERATIVIDAD POR CLÍNICA ===
        st.markdown(
            '<div class="section-header" style="margin-top:16px;">% OPERATIVIDAD POR CLÍNICA</div>',
            unsafe_allow_html=True,
        )
        dias_disp = int((df_est["Estado"] == "OPERATIVO").sum())
        dias_fs = int((df_est["Estado"] == "FUERA DE SERVICIO").sum())
        dias_of = int((df_est["Estado"] == "OPERATIVO CON FALLAS").sum())
        total_dias = max(dias_disp + dias_fs + dias_of, 1)

        df_op_clinica = pd.DataFrame(
            [
                {
                    "Clínica": "OCGN",
                    "Días Equipos Disponibles": f"{dias_disp:,}".replace(",", "."),
                    "% Operativo": f"{(dias_disp / total_dias) * 100:.1f}%".replace(".", ","),
                    "Días Equipos Fuera de Servicio": f"{dias_fs:,}".replace(",", "."),
                    "% Fuera de Servicio": f"{(dias_fs / total_dias) * 100:.1f}%".replace(".", ","),
                    "Días Equipos Operativo con Fallas": f"{dias_of:,}".replace(",", "."),
                    "% Operativo con Fallas": f"{(dias_of / total_dias) * 100:.1f}%".replace(".", ","),
                    "Total Días Equipos": f"{(dias_disp + dias_fs + dias_of):,}".replace(",", "."),
                }
            ]
        )
        st.dataframe(df_op_clinica, use_container_width=True, hide_index=True)
        st.download_button(
            "Descargar CSV",
            data=df_op_clinica.to_csv(index=False, sep=";").encode("utf-8-sig"),
            file_name="operatividad_por_clinica.csv",
            mime="text/csv",
            key="dl_operatividad",
        )

elif vista == "Detalle Equipos Críticos Biomédicos":
    st.dataframe(df_bio_raw, use_container_width=True, height=580)

elif vista == "Disponibilidad de Equipos":
    serie = (
        df_est.groupby(["Fecha", "Estado"], as_index=False)
        .size()
        .rename(columns={"size": "Equipos"})
    )
    fig_disp_hist = px.area(
        serie,
        x="Fecha",
        y="Equipos",
        color="Estado",
        title="Evolución Histórica de Disponibilidad",
        color_discrete_sequence=T["palette"],
    )
    style_plotly(fig_disp_hist, height=480)
    fig_disp_hist.update_layout(showlegend=True)
    st.plotly_chart(fig_disp_hist, use_container_width=True)
