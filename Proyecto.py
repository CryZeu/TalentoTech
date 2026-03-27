import pandas as pd
import streamlit as st
import plotly.express as px

# Configuración del dashboard
st.set_page_config(page_title="Conducta Suicida", layout="wide")
st.title("Proyecto: DashBoard Conducta suicida")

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

# Sidebar: filtros interactivos
st.sidebar.header("Filtros")
ano_values = sorted(df["ano_notificacion"].unique())
conducta_values = sorted(df["clasificaciondelaconducta"].unique())
sexo_values = sorted(df["sexo"].unique())
ciclovital_values = sorted(df["ciclovital"].unique())
localidad_values = sorted(df["localidad_residencia"].unique())

Ano_filtro = st.sidebar.multiselect("Año(s):", ano_values, default=ano_values)
Conducta_filtro = st.sidebar.multiselect("Conducta suicida:", conducta_values, default=conducta_values)
Sexo_filtro = st.sidebar.multiselect("Sexo:", sexo_values, default=sexo_values)
Rango_edad_filtro = st.sidebar.multiselect("Ciclo vital:", ciclovital_values, default=ciclovital_values)
Localidad_filtro = st.sidebar.multiselect("Localidad:", localidad_values, default=localidad_values)
Conflicto_filtro = st.sidebar.selectbox("Conflicto de pareja:", ["Todos", "Sí", "No"], index=0)
Edad_min, Edad_max = st.sidebar.slider("Rango de edad", int(df['edad'].min()), int(df['edad'].max()), (int(df['edad'].min()), int(df['edad'].max())))

# Filtro inicial por año (foco central)
df_ano = df[df["ano_notificacion"].isin(Ano_filtro)]

if Conflicto_filtro == "Sí":
    df_ano = df_ano[df_ano["conflicto_pareja"] == 1]
elif Conflicto_filtro == "No":
    df_ano = df_ano[df_ano["conflicto_pareja"] == 0]

# Aplicar filtros adicionales al año seleccionado
df_filtrado = df_ano[
    (df_ano["clasificaciondelaconducta"].isin(Conducta_filtro)) &
    (df_ano["sexo"].isin(Sexo_filtro)) &
    (df_ano["ciclovital"].isin(Rango_edad_filtro)) &
    (df_ano["localidad_residencia"].isin(Localidad_filtro)) &
    (df_ano["edad"] >= Edad_min) & (df_ano["edad"] <= Edad_max)
]

st.subheader("Datos filtrados")
st.dataframe(df_filtrado)

# Indicadores clave
st.subheader("Indicadores clave")
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Casos totales", f"{len(df_filtrado):,}")
col2.metric("Edad promedio", f"{df_filtrado['edad'].mean():.1f}" if not df_filtrado.empty else "N/A")
col3.metric("% Riesgo intento", f"{(df_filtrado['riesgo_suicidio'] == 'Intento').mean() * 100:.1f}%" if not df_filtrado.empty else "N/A")
col4.metric("Hombres", f"{len(df_filtrado[df_filtrado['sexo']=='Hombre']):,}")
col5.metric("Mujeres", f"{len(df_filtrado[df_filtrado['sexo']=='Mujer']):,}")

# Métricas adicionales
st.subheader("Métricas adicionales")
col6, col7, col8 = st.columns(3)
col6.metric("Casos con conflicto pareja", f"{len(df_filtrado[df_filtrado['conflicto_pareja'] == 1]):,}")
col7.metric("Edad mínima", f"{df_filtrado['edad'].min():.0f}" if not df_filtrado.empty else "N/A")
col8.metric("Edad máxima", f"{df_filtrado['edad'].max():.0f}" if not df_filtrado.empty else "N/A")

# Comparación por localidad rápida
if not df_filtrado.empty:
    top_loc = df_filtrado['localidad_residencia'].value_counts().head(8)
    st.write("### Top localidades en el filtro actual")
    st.bar_chart(top_loc)

# Gráficos interactivos con Plotly
st.subheader("Distribución de edad")
if not df_filtrado.empty:
    fig = px.histogram(df_filtrado, x="edad", nbins=15, title="Histograma interactivo de edad", marginal="box", color_discrete_sequence=["#636EFA"])
    fig.update_layout(xaxis_title="Edad", yaxis_title="Count")
    st.plotly_chart(fig, width='stretch')
else:
    st.write("No hay datos para mostrar")

st.subheader("Casos por sexo")
fig = px.bar(df_filtrado.groupby('sexo', as_index=False).size(), x='sexo', y='size', title='Casos por sexo', text='size')
fig.update_layout(xaxis_title='Sexo', yaxis_title='Cantidad')
st.plotly_chart(fig, width='stretch')

st.subheader("Clasificación de riesgo suicida")
fig = px.pie(df_filtrado, names='riesgo_suicidio', title='Proporción de ideación vs intento', hole=0.35)
st.plotly_chart(fig, width='stretch')

st.subheader("Ciclo vital vs clasificación de conducta")
if not df_filtrado.empty:
    chart_cv = df_filtrado.groupby(['ciclovital', 'clasificaciondelaconducta']).size().reset_index(name='cuenta')
    fig = px.bar(chart_cv, x='ciclovital', y='cuenta', color='clasificaciondelaconducta', barmode='group', title='Conducta por ciclo vital')
    fig.update_layout(xaxis_title='Ciclo vital', yaxis_title='Cantidad')
    st.plotly_chart(fig, width='stretch')

st.subheader("Tendencias por año de notificación")
if not df_filtrado.empty:
    year_chart = df_filtrado.groupby(['ano_notificacion', 'clasificaciondelaconducta']).size().reset_index(name='cuenta')
    fig = px.line(year_chart, x='ano_notificacion', y='cuenta', color='clasificaciondelaconducta', markers=True, title='Tendencia por año')
    fig.update_layout(xaxis_title='Año', yaxis_title='Cantidad')
    st.plotly_chart(fig, width='stretch')

st.subheader("Localidad con conflicto de pareja")
if 'conflicto_pareja' in df_filtrado.columns and not df_filtrado[df_filtrado['conflicto_pareja'] == 1].empty:
    conflict_chart = df_filtrado[df_filtrado['conflicto_pareja'] == 1].groupby(['localidad_residencia', 'clasificaciondelaconducta']).size().reset_index(name='cuenta')
    fig = px.bar(conflict_chart, x='localidad_residencia', y='cuenta', color='clasificaciondelaconducta', barmode='stack', title='Conflicto de pareja (1) por localidad')
    fig.update_layout(xaxis_title='Localidad', yaxis_title='Cantidad', xaxis_tickangle=-45)
    st.plotly_chart(fig, width='stretch')
else:
    st.write('No hay registros de conflicto de pareja=1 para mostrar')

st.subheader('Población diferencial')
if 'poblacion_diferencial' in df_filtrado.columns:
    pop_df = df_filtrado['poblacion_diferencial'].value_counts().reset_index()
    pop_df.columns = ['poblacion_diferencial', 'cuenta']
    fig = px.bar(pop_df, x='poblacion_diferencial', y='cuenta', title='Frecuencia de población diferencial')
    fig.update_layout(xaxis_title='Población diferencial', yaxis_title='Cantidad', xaxis_tickangle=-45)
    st.plotly_chart(fig, width='stretch')

# Exportar datos filtrados
if not df_filtrado.empty:
    csv = df_filtrado.to_csv(index=False).encode('utf-8')
    st.download_button(label='Descargar datos filtrados (CSV)', data=csv, file_name=f'datos_suicidio_{"_".join(map(str, sorted(Ano_filtro)))}.csv', mime='text/csv')

# Insights clave
with st.expander("Insights clave del filtro actual"):
    if not df_filtrado.empty:
        # Mayor localidad impactada
        top_loc = df_filtrado['localidad_residencia'].value_counts().idxmax()
        top_loc_count = df_filtrado['localidad_residencia'].value_counts().max()
        st.write(f"**Mayor localidad impactada:** {top_loc} ({top_loc_count} casos)")

        # Brecha hombre vs mujer
        hombres = len(df_filtrado[df_filtrado['sexo'] == 'Hombre'])
        mujeres = len(df_filtrado[df_filtrado['sexo'] == 'Mujer'])
        brecha = abs(hombres - mujeres)
        st.write(f"**Brecha hombre-mujer:** {brecha} casos ({'Hombres' if hombres > mujeres else 'Mujeres'} predominan)")

        # Top ciclo vital con intento
        if 'riesgo_suicidio' in df_filtrado.columns:
            intento_df = df_filtrado[df_filtrado['riesgo_suicidio'] == 'Intento']
            if not intento_df.empty:
                top_ciclo = intento_df['ciclovital'].value_counts().idxmax()
                top_ciclo_count = intento_df['ciclovital'].value_counts().max()
                st.write(f"**Ciclo vital con más intentos:** {top_ciclo} ({top_ciclo_count} casos)")
            else:
                st.write("**Ciclo vital con más intentos:** No hay intentos en el filtro")

        # Indicador de crecimiento anual (comparación con años previos)
        if len(Ano_filtro) == 1:
            prev_year = Ano_filtro[0] - 1
            if prev_year in df['ano_notificacion'].values:
                prev_count = len(df[df['ano_notificacion'] == prev_year])
                current_count = len(df_filtrado)
                growth = ((current_count - prev_count) / prev_count * 100) if prev_count > 0 else 0
                st.write(f"**Crecimiento vs año anterior ({prev_year}):** {growth:.1f}%")
            else:
                st.write("**Crecimiento vs año anterior:** No hay datos del año anterior")
        else:
            st.write("**Crecimiento vs año anterior:** Selecciona un solo año para comparar")

# Botón de reset filtros
if st.button('Reset filtros'):
    st.rerun()



