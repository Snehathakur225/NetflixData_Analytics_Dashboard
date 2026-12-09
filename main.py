import streamlit as st
import pandas as pd
import plotly.express as px
from jinja2.lexer import operator_re

st.set_page_config(page_title="Netflix Dashboard",layout="wide")
st.header("Netflix DashBoard")

@st.cache_data
def load_data():
    df=pd.read_csv("netflix_titles.csv")
    df["date_added"]=pd.to_datetime(df["date_added"],errors="coerce")
    df["year_added"]=df["date_added"].dt.year
    return df

df=load_data()

st.sidebar.header("DashBoard Filters")
cnttyp=st.sidebar.multiselect(label="Select Content Type",options=df["type"].dropna().unique(),
                       default=df["type"].dropna().unique())
cnts=df["country"].str.split(",").explode()
cnt=st.sidebar.multiselect(label="Select Country",options=cnts.dropna().unique())
rating=st.sidebar.multiselect(label="Select Rating",options=df["rating"].dropna().unique())
relyear=st.sidebar.slider(label="Select Year Added",min_value=df["release_year"].dropna().min(),
                            max_value=df["release_year"].dropna().max(),value=(2000,2020))

# filtering data
fil_df=df[df["type"].isin(cnttyp)]
if cnt:
    fil_df = fil_df[fil_df["country"].fillna("").apply(lambda x: any(c.strip() in cnt for c in x.split(",")))]
if rating:
    fil_df=fil_df[fil_df["rating"].isin(rating)]
if relyear:
    fil_df=fil_df[(fil_df["release_year"]>=relyear[0]) & (fil_df["release_year"]<=relyear[1])]

#key metrics
col1,col2,col3,col4=st.columns(4)
tottitles=len(fil_df)
totcnt=len(cnts.dropna().unique()) if not cnt else len(cnt)
totmov=len(fil_df[fil_df["type"]=="Movie"])
totshows=len(fil_df[fil_df["type"]=="TV Show"])
col1.metric("Total Titles",tottitles)
col2.metric("Countries",totcnt)
col3.metric("Movies",totmov)
col4.metric("TV Shows",totshows)
st.divider()
col1,col2=st.columns(2)
with col1:
    st.subheader("Movies Vs TV Shows")
    data=fil_df["type"].value_counts()
    fig=px.pie(data,names=data.index,values=data.values,color_discrete_sequence=px.colors.sequential.Reds)
    st.plotly_chart(fig,width="stretch")
with col2:
    st.subheader("Content added over years")
    data=fil_df["release_year"].value_counts().sort_index()
    fig=px.line(data,x=data.index,y=data.values,markers=True)
    fig.update_layout(xaxis_title="Year",yaxis_title="Titles added")
    st.plotly_chart(fig, width="stretch")
st.divider()
col1,col2=st.columns(2)
with col1:
    st.subheader("Top Countries Producing Content")
    data=fil_df["country"].str.split(",").explode().str.strip().value_counts().head(10)
    fig=px.bar(data,x=data.values,y=data.index,color=data.values,color_continuous_scale="Reds",orientation="h")
    fig.update_layout(xaxis_title="Content Count", yaxis_title="Country")
    st.plotly_chart(fig,width="stretch")
with col2:
    st.subheader("Rating Distribution")
    data=fil_df["rating"].value_counts()
    fig=px.bar(data,x=data.index,y=data.values,color=data.values,color_continuous_scale="Reds")
    fig.update_layout(xaxis_title="Rating", yaxis_title="Count")
    st.plotly_chart(fig, width="stretch")
st.divider()
st.subheader("Top Genres")
genres=fil_df["listed_in"].str.split(",").explode()
data=genres.value_counts().head(10)
fig=px.bar(data,x=data.index,y=data.values,color=data.values,color_continuous_scale="Reds")
fig.update_layout(xaxis_title="Genres", yaxis_title="Count")
st.plotly_chart(fig, width="stretch")
st.divider()
st.subheader("Global Distribution")
data=fil_df["country"].str.split(",").explode().str.strip().value_counts().reset_index()
data.columns=["Country","Count"]
fig=px.choropleth(data,locations="Country",locationmode="country names",color="Count",color_continuous_scale="Reds")
st.plotly_chart(fig, width="stretch")
st.divider()
st.subheader("Dataset Preview")
txtsrc=st.text_input("Enter Title to Search")
if txtsrc:
    data=fil_df[fil_df["title"].str.contains(txtsrc,case=False)]
    st.write(data)


