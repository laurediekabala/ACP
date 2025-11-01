import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sn
import numpy as pn
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
import plotly.express as pl
from pathlib import Path


class charge:
   """Classe utilitaire pour charger et préparer les données.

   Accepts a file path (absolute or relative to the project root). If no
   path is given, the default `donnees/Live.csv` inside the project root is used.
   """

   def __init__(self, file: str | Path | None = None):
      # Résoudre le chemin fourni ou utiliser le CSV par défaut dans le repo
      if file is None:
         # default relative path inside project root
         default = Path(__file__).resolve().parents[1] / "donnees" / "Live.csv"
         self.file = default
      else:
         self.file = Path(file)

   def chargi(self) -> pd.DataFrame:
      """Lire le fichier CSV après vérification d'existence.

      Raises FileNotFoundError si le fichier n'existe pas.
      """
      if not self.file.exists():
         raise FileNotFoundError(f"Fichier introuvable: {self.file}")
      return pd.read_csv(self.file)

   def nettoyer(self, df: pd.DataFrame, col: str) -> pd.DataFrame:
      """Nettoyer un DataFrame:

      - Retire colonnes très manquantes
      - Supprime doublons
      - Convertit `col` en datetime
      """
      data = df[df.columns[df.isnull().sum() / df.shape[1] < 0.22]]
      data = data.drop_duplicates()
      data[col] = pd.to_datetime(data[col])
      return data
   def univarie(self, nettoyer) :
   
       nombre = nettoyer.select_dtypes("int64").shape[1] if nettoyer.select_dtypes("int64").shape[1]%2==0 else nettoyer.select_dtypes("int64").shape[1]//2+1
       nbr = nettoyer.select_dtypes("object").shape[1] if nettoyer.select_dtypes("object").shape[1]%2==0 else nettoyer.select_dtypes("object").shape[1]//2+1
       dat= nettoyer.select_dtypes("object")
       dato =nettoyer.select_dtypes("int64")
       for i,col in enumerate (dat) :
         if col!="status_id" :
            if dat[col].nunique()< 5 :
               da= nettoyer[col].value_counts().reset_index()
               fig=pl.pie(da,names=col,values="count",title=f"la variable {col}")
               st.plotly_chart(fig)  
            elif(dat[col].nunique()>=5)&(dat[col].nunique()<21) :
                    da= nettoyer[col].value_counts().reset_index()
                    fig=pl.bar(da,x=col,y="count",title=f"la variable {col}",text_auto="")
                    st.plotly_chart(fig) 
       for i,col in enumerate (dato) :
        figs= pl.histogram(x=dato[col],title=f"distribution de la var {col}")
        st.plotly_chart(figs)
       
   def bivarie(self, nettoyer:pd.DataFrame) :
                nombre = nettoyer.shape[1] if nettoyer.shape[1]%2==0 else nettoyer.shape[1]//2+1
                dat=nettoyer.select_dtypes("int64")
                st.header(":blue[Status]",divider="rainbow") 
                for i,col in enumerate(dat) :
                     fig=pl.box(nettoyer,x="status_type",y=col)     
                     st.plotly_chart(fig)
                for j,col in enumerate(dat) :
                        xi =nettoyer.groupby("status_type").agg(mean=(col,"mean"),median=(col,"median"))
                        figs =pl.bar(xi,text_auto=".s",title=f"La relation entre {col} et status_type")
                        st.plotly_chart(figs)
                st.header(":red[Matrice] de :blue[correlation]",divider="rainbow")        
                st.dataframe(dat.corr(method="spearman").style.background_gradient(cmap="Blues",high=0.2,low=0))
   def acp(self, nettoyer) :
         frame =nettoyer.copy()
         frame = frame.drop(["status_id","status_published"],axis=1)
         x= frame.copy()
         y =x.pop("status_type")
         sc = StandardScaler()
         x_s= sc.fit_transform(x)
         # nombre des variables
         p=x_s.shape[1]
         n= x_s.shape[0]    
         pca = PCA(svd_solver="auto")
         coord =pca.fit_transform(x_s) 
         eigval =(n-1)/n*pca.explained_variance_
         visuel, tab = st.tabs(["📈 Chart", "🗃 Data"])
         dat=pd.DataFrame({"dimension":[f"dim{str(i+1)}"for i in range(p)],"eigval":eigval,"variance":pn.round(pca.explained_variance_ratio_*100),"cumul":pn.round(pn.cumsum(pca.explained_variance_ratio_)*100)})
         with visuel :
              fig=pl.line(dat,x=dat.index,y="cumul",symbol="cumul")
              st.plotly_chart(fig)
         with tab :     
           st.subheader(":blue[Tableau] des :red[facteurs]",divider="rainbow")
           st.dataframe(dat.head(5).style.background_gradient(cmap="Blues",high=0.2,low=0)) 
           plt.figure()
         di = pn.sum(coord**2,axis=1)
         cos2=coord**2
         for j in range(p) :
               cos2[:,j]=cos2[:,j]/di
         pd.DataFrame({"individus":x.index,"cos1":cos2[:,0],"cos2":cos2[:,1]})     
         tab1, tab2 = st.tabs(["tab", "🗃 Data"])
         with tab1 :
               st.subheader(":blue[Qualité de représentation] :red[des individus sur les facteurs]")
               st.dataframe(pd.DataFrame({"individus":x.index,"cos1":cos2[:,0],"cos2":cos2[:,1]}).sample(n=5,replace=True).style.background_gradient(cmap="Blues",high=0.2,low=0))
         ctr = coord**2
         for j in range(p):
               ctr[:,j]=ctr[:,j]/(n*eigval[j])
  
         with tab2 :
                st.subheader(":blue[contribution des individus] :red[pour la formations des facteurs]",divider="rainbow")
                st.dataframe(pd.DataFrame({"individus":x.index,"ctr1":ctr[:,0],"ctr2":ctr[:,1]}).sample(n=5,replace=True).style.background_gradient(cmap="Blues",high=0.2,low=0))
         tab3, tab4 = st.tabs(["📈 Chart", "🗃 Data"])
         eigsqrt= pn.sqrt(eigval)
           # correltion des vars avec les axes
         corvar=pn.zeros((p,p))
         for k in range(p) :
                # matrice de correlation vars x facteurs 
              corvar[:,k]=pca.components_[k,:]*eigsqrt[k]
         cos2var= corvar**2
         mv=pd.DataFrame({"var":x.columns,"cos1":cos2var[:,0],"cos2":cos2var[:,1]})
         with tab3 :
              st.subheader(":red[Qual de représentation] :blue[des variables sur axée 1]",divider="rainbow")
              fig =pl.bar(mv,x="cos1",y="var",orientation="h")
              st.plotly_chart(fig)
              st.subheader(":blue[Qual de représentation des variables] :red[sur axée 2]",divider="rainbow")
              fig =pl.bar(mv,x="cos2",y="var",orientation="h")
              st.plotly_chart(fig)
         with tab4 :
              st.dataframe(pd.DataFrame(mv).sample(n=5,replace=True))
                   
        #cercle de correlation
         tab5,tab6,tab7= st.tabs(["📈 correlation", "📈 individus","📈 illustratif"])
         with tab5 :
            st.subheader(":blue[carte] de:red[correlation]",divider="rainbow")
            figs,ax =plt.subplots(figsize=(10,10))
            for i in range(p) :
               plt.arrow(0,0,corvar[i,0],corvar[i,1],color="k",alpha=0.4,head_width=0.02)
               plt.text(corvar[i,0]*1.0,corvar[i,1]*1.05,x.columns[i],color='red',ha="center",va="center")
            ax =plt.Circle((0,0),1,fill=False,color="blue",linestyle="--")
            plt.gca().add_artist(ax)
            plt.xlim(-1,1)
            plt.ylim(-1,1)
            plt.axhline(0,color="blue")
            plt.axvline(0,color="blue")
            plt.xlabel("pc1")
            plt.ylabel("pc2")
            st.pyplot(figs)
         with tab6 :
               st.subheader(":blue[carte] des :red[individus]",divider="rainbow")
               couleurs=["r","b","g","y"]
               modalites = y.unique()
               fig1,ax1=plt.subplots(figsize=(10,10))
               for c in range(len(modalites)) :
                  # numérote les individus concernés
                  numero = pn.where(y==modalites[c])
                  for i in numero[0] :
                     # affichage des individus en les coloriant
                     ax1=plt.annotate(x.index[i],(coord[i,0],coord[i,1]),color=couleurs[c])
               plt.plot([-6,6],[0,0],color='silver',linestyle='-',linewidth=1)
               plt.plot([0,0],[-6,6],color='silver',linestyle='-',linewidth=1)
               plt.xlim(-6,6)
               plt.ylim(-6,6)
               st.pyplot(fig1)
         with tab7 :  
               # création d'un dataframe pour placer la var qualitative dans le repére.
               st.subheader(":blue[illustration] :red[status]",divider="rainbow")
               corr=pd.DataFrame({"f1":coord[:,0],"f2":coord[:,1]})
               corr["var"]=y
               # moyenne conditionnelle
               coorv=pd.pivot_table(corr,index="var",values=["f1","f2"],aggfunc="mean")
               coorx=coorv.values   
               # carte des variables
               fig2,ax2=plt.subplots(figsize=(10,10))
               for i in range(p) :
                  plt.arrow(0,0,corvar[i,0],corvar[i,1],color="k",alpha=0.4,head_width=0.02)
                  plt.text(corvar[i,0]*1.0,corvar[i,1]*1.05,x.columns[i],color='red',ha="center",va="center")
               for i in range(coorv.shape[0])  :
                  plt.annotate(coorv.index[i],(coorx[i,0],coorx[i,1]))   
               ax2 =plt.Circle((0,0),1,fill=False,color="blue",linestyle="--")
               plt.gca().add_artist(ax2)
               plt.xlim(-1,1)
               plt.ylim(-1,1)
               plt.axhline(0,color="blue")
               plt.axvline(0,color="blue")
               plt.xlabel("pc1")
               plt.ylabel("pc2")
               st.pyplot(fig2)