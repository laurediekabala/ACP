import streamlit as st
import applications.charger as charger
import matplotlib.pyplot as plt
import plotly.express as pl
import seaborn as sn
import pandas as pd

def charge() :
    # utilise le chemin par défaut si aucun chemin n'est fourni
    data = charger.charge().chargi()
    return data
def info(charge):
         charge= charge
         dat = pd.DataFrame(index=range(0,len(charge.columns)))
         dat["columns"]= [col for col in charge.columns]
         dat["values"] = [col for col in charge.count()]
         dat["dtypes"] =[col for col in charge.dtypes]
         st.table(dat.style.background_gradient(cmap='Greens').set_properties(**{'border-color': 'black', 'border-top': '2px', 'border-style': 'solid'})),
         data=charge.dtypes.value_counts().reset_index()
         st.write(data.style.background_gradient(cmap='Greens').set_properties(**{'border-color': 'black', 'border-top': '2px', 'border-style': 'solid'}))
def manque():
    data=charge()
    fig ,ax =plt.subplots()
    ax=sn.heatmap(data.isnull())
    st.pyplot(fig)
def  nettoyer() :
    # charger().chargi() renvoie le DataFrame, puis on applique nettoyer
    df = charge()
    return charger.charge().nettoyer(df, "status_published")
def univarie():
    df = nettoyer()
    charger.charge().univarie(df)
def bivarie():
    df = nettoyer()
    charger.charge().bivarie(df)

       

   
         
   