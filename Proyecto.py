import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

# Configuración del dashboard
st.set_page_config(page_title="Conducta Suicida", layout="wide")
st.title("🔍 Intento de Suicidio - Análisis por año")

# Carga de datos
@st.cache_data
def load_data(path):
    return pd.read_excel(path, engine="openpyxl")

df = load_data("Suicidio.xlsx")

# Crear variable binaria de riesgo suicida
def compute_risk(row):
    c = str(row.get("clasificaciondelaconducta", ""))
    if "Intento" in c:
        return "Intento"
    if "Ideación" in c or "Ideacion" in c:
        return "Ideación"
    return "Otro"

if "riesgo_suicidio" not in df.columns:
    df["riesgo_suicidio"] = df.apply(compute_risk, axis=1)

# Sidebar: filtros principales simplificados
st.sidebar.header("Filtros principales")
ano_values = sorted(df["ano_notificacion"].unique())
sexo_values = sorted(df["sexo"].unique())
ciclovital_values = sorted(df["ciclovital"].unique())
localidad_values = sorted(df["localidad_residencia"].unique())

Ano_filtro = st.sidebar.multiselect("Año(s):", ano_values, default=ano_values)
Sexo_filtro = st.sidebar.multiselect("Sexo:", sexo_values, default=sexo_values)
Ciclo_filtro = st.sidebar.multiselect("Ciclo vital:", ciclovital_values, default=ciclovital_values)
Localidad_filtro = st.sidebar.multiselect("Localidad:", localidad_values, default=localidad_values)

# Filtro inicial por parámetros principales
df_filtrado_base = df[
    (df["ano_notificacion"].isin(Ano_filtro)) &
    (df["sexo"].isin(Sexo_filtro)) &
    (df["ciclovital"].isin(Ciclo_filtro)) &
    (df["localidad_residencia"].isin(Localidad_filtro))
]


# Indicadores clave
st.subheader("📊 Indicadores principales")
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Casos totales", f"{len(df_filtrado_base):,}")
col2.metric("Edad promedio", f"{df_filtrado_base['edad'].mean():.1f}")
col3.metric("Hombres", f"{len(df_filtrado_base[df_filtrado_base['sexo']=='Hombre']):,}")
col4.metric("Mujeres", f"{len(df_filtrado_base[df_filtrado_base['sexo']=='Mujer']):,}")
col5.metric("Conflicto pareja", f"{len(df_filtrado_base[df_filtrado_base['conflicto_pareja']==1]):,}")

# Controles interactivos para gráficos
st.divider()
st.subheader("🎯 Gráficos interactivos")

col_ctrl1, col_ctrl2, col_ctrl3 = st.columns(3)
with col_ctrl1:
    conducta_sel = st.selectbox("Tipo de conducta:", ["Todos", "Intento", "Ideación"], key="conducta_main")
with col_ctrl2:
    conflicto_sel = st.selectbox("Conflicto de pareja:", ["Todos", "Sí", "No"], key="conflicto_main")
with col_ctrl3:
    edad_min_int, edad_max_int = st.slider("Rango de edad para análisis:", int(df['edad'].min()), int(df['edad'].max()), (0, int(df['edad'].max())), key="edad_main")

# Aplicar filtros interactivos
df_analisis = df_filtrado_base.copy()

if conducta_sel != "Todos":
    df_analisis = df_analisis[df_analisis["riesgo_suicidio"] == conducta_sel]

if conflicto_sel == "Sí":
    df_analisis = df_analisis[df_analisis["conflicto_pareja"] == 1]
elif conflicto_sel == "No":
    df_analisis = df_analisis[df_analisis["conflicto_pareja"] == 0]

df_analisis = df_analisis[(df_analisis["edad"] >= edad_min_int) & (df_analisis["edad"] <= edad_max_int)]

# Gráficos principales en dos columnas
st.subheader("📈 Análisis por año (principal)")
col_graph1, col_graph2 = st.columns(2)

with col_graph1:
    if not df_analisis.empty:
        year_data = df_analisis.groupby(['ano_notificacion', 'riesgo_suicidio']).size().reset_index(name='casos')
        fig_line = px.line(year_data, x='ano_notificacion', y='casos', color='riesgo_suicidio', markers=True, 
                          title='Tendencia de casos por año', color_discrete_sequence=["#e377c2", "#7f7f7f", "#17becf"])
        fig_line.update_layout(xaxis_title='Año', yaxis_title='Cantidad de casos', height=400)
        st.plotly_chart(fig_line, use_container_width=True)

with col_graph2:
    if not df_analisis.empty:
        sexo_data = df_analisis.groupby(['sexo', 'riesgo_suicidio']).size().reset_index(name='casos')
        fig_bar_sexo = px.bar(sexo_data, x='sexo', y='casos', color='riesgo_suicidio', barmode='group',
                              title='Casos por sexo y tipo de conducta', color_discrete_sequence=["#2ca02c", "#d62728"])
        fig_bar_sexo.update_layout(xaxis_title='Sexo', yaxis_title='Cantidad', height=400)
        st.plotly_chart(fig_bar_sexo, use_container_width=True)

# Tabla comparativa de años
st.subheader("📋 Tabla comparativa por año")
if not df_analisis.empty:
    tabla_años = df_analisis.groupby(['ano_notificacion', 'sexo', 'riesgo_suicidio']).size().reset_index(name='casos')
    tabla_pivot = tabla_años.pivot_table(index='ano_notificacion', columns=['sexo', 'riesgo_suicidio'], values='casos', fill_value=0)
    st.dataframe(tabla_pivot, use_container_width=True)

# Gráficos secundarios
st.subheader("🔍 Análisis complementarios")
col_graph3, col_graph4 = st.columns(2)

with col_graph3:
    if not df_analisis.empty:
        ciclo_data = df_analisis.groupby('ciclovital').size().reset_index(name='casos')
        fig_ciclo = px.bar(ciclo_data, x='ciclovital', y='casos', title='Casos por ciclo vital',
                          color='casos', color_continuous_scale='Teal')
        fig_ciclo.update_layout(xaxis_title='Ciclo vital', yaxis_title='Cantidad', height=350)
        st.plotly_chart(fig_ciclo, use_container_width=True)

with col_graph4:
    if not df_analisis.empty:
        loc_data = df_analisis.groupby('localidad_residencia').size().reset_index(name='casos').sort_values('casos', ascending=False).head(10)
        fig_loc = px.bar(loc_data, x='localidad_residencia', y='casos', title='Top 10 localidades',
                        color='casos', color_continuous_scale='Blues')
        fig_loc.update_layout(xaxis_tickangle=-45, height=350)
        st.plotly_chart(fig_loc, use_container_width=True)

col_graph5, col_graph6 = st.columns(2)

with col_graph5:
    if not df_analisis.empty:
        edad_hist = px.histogram(df_analisis, x='edad', nbins=20, title='Distribución de edad',
                                color_discrete_sequence=['#1f77b4'])
        edad_hist.update_layout(xaxis_title='Edad', yaxis_title='Cantidad', height=300)
        st.plotly_chart(edad_hist, use_container_width=True)

with col_graph6:
    if not df_analisis.empty:
        conflict_data = df_analisis.groupby(['conflicto_pareja', 'riesgo_suicidio']).size().reset_index(name='casos')
        conflict_data['conflicto_pareja'] = conflict_data['conflicto_pareja'].map({0: 'No', 1: 'Sí'})
        fig_conflict = px.bar(conflict_data, x='conflicto_pareja', y='casos', color='riesgo_suicidio',
                             title='Conflicto de pareja vs conducta', color_discrete_sequence=["#ff7f0e", "#d62728"])
        fig_conflict.update_layout(xaxis_title='Conflicto de pareja', yaxis_title='Cantidad', height=300)
        st.plotly_chart(fig_conflict, use_container_width=True)


# Exportar datos filtrados y reporte final
st.divider()
col_export1, col_export2 = st.columns(2)

with col_export1:
    if not df_analisis.empty:
        csv = df_analisis.to_csv(index=False).encode('utf-8')
        st.download_button(label='📥 Descargar datos (CSV)', data=csv, 
                          file_name=f'analisis_suicidio_{"_".join(map(str, Ano_filtro))}.csv', mime='text/csv')

with col_export2:
    st.info(f"✅ Total registros en análisis: {len(df_analisis):,} | Rango edad: {edad_min_int}-{edad_max_int}")

# Insights finales
with st.expander("💡 Insights clave"):
    if not df_analisis.empty:
        intento_pct = (df_analisis['riesgo_suicidio'] == 'Intento').mean() * 100
        hombres_pct = (df_analisis['sexo'] == 'Hombre').mean() * 100
        edad_prom = df_analisis['edad'].mean()
        
        col_insight1, col_insight2, col_insight3 = st.columns(3)
        col_insight1.metric("% Intentos", f"{intento_pct:.1f}%")
        col_insight2.metric("% Hombres", f"{hombres_pct:.1f}%")
        col_insight3.metric("Edad prom.", f"{edad_prom:.0f} años")
        
        st.write(f"**Mayor localidad:** {df_analisis['localidad_residencia'].value_counts().index[0]}")
        st.write(f"**Mayor ciclo vital:** {df_analisis['ciclovital'].value_counts().index[0]}")



