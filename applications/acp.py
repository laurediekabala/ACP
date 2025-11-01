import streamlit as st
import applications.analyse as ana
from applications.charger import charge

def charg() :
 df=ana.nettoyer()
 return charge().acp(df)


 
