import streamlit as st
from applications import acp
import applications.analyse as ana
from streamlit_option_menu import option_menu
def main() :
  menu=st.sidebar.radio("Menu",["analyse"," ACP"])
  if menu=="analyse" :
   with st.sidebar.header("Menu") :
     option =option_menu("data",["Data","Monovariée","Bivarie"])
   if option=="Data" :
      st.header(":blue[DATA]",divider="rainbow")
      st.dataframe(ana.charge())
      ana.manque()
      ana.info(ana.charge())  
   elif option=="Monovariée" :
        st.header(":red[Analyse] :blue[Monovariée]",divider="rainbow")
        ana.univarie()
        
   elif option=="Bivarie":
     st.header(":red[Analyse] :blue[Bivariée]",divider="rainbow")
     ana.bivarie()

  else :
     acp.charg()
if __name__=="__main__" :
    main()