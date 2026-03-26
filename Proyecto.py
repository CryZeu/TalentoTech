import pandas as pd
import streamlit as st 

st.set_page_config(page_title="Conducta Suicida", layout="wide")
st.title("Proyecto: DashBoard Conducta suicida")

df = pd.read_excel("Suicidio.xlsx", engine="openpyxl")



st.sidebar.header("Filtros")

Conducta_filtro = st.sidebar.multiselect(
        "Conducta suicida:", 
            options=df["clasificaciondelaconducta"].unique(), 
                default=df["clasificaciondelaconducta"].unique()                
)

Sexo_filtro = st.sidebar.multiselect(
        "Sexo:", 
            options=df["sexo"].unique(), 
                default=df["sexo"].unique()                
)

Rango_edad_filtro = st.sidebar.multiselect(
        "Rango edad:", 
            options=df["ciclovital"].unique(), 
                default=df["ciclovital"].unique()                
)

df_filtrado = df[
    (df["ciclovital"].isin(Rango_edad_filtro)) &
    (df["sexo"].isin(Sexo_filtro)) &
    (df["clasificaciondelaconducta"].isin(Conducta_filtro))
]

st.dataframe(df_filtrado)