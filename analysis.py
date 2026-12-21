"""Data-quality checks and feature engineering for Beijing housing data."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REQUIRED={"DOM","elevator","subway","constructionTime","floor","totalPrice","square","Lat","Lng"}
def clean(raw):
    if REQUIRED-set(raw): raise ValueError(f"Missing columns: {sorted(REQUIRED-set(raw))}")
    df=raw.drop(columns=["Cid","id","url","Unnamed: 0"],errors="ignore").copy()
    df["DOM"]=pd.to_numeric(df.DOM,errors="coerce")
    mode=df.DOM.mode()
    if not mode.empty: df["DOM"]=df.DOM.fillna(mode.iloc[0])
    df=df.dropna(subset=["elevator","subway"])
    df["constructionTime"]=pd.to_numeric(df.constructionTime,errors="coerce")
    df["floor"]=pd.to_numeric(df.floor.astype(str).str.extract(r"(\d+)")[0],errors="coerce")
    for col in ["totalPrice","square","Lng","Lat"]:
        df[col]=pd.to_numeric(df[col],errors="coerce")
    df=df.dropna(subset=["constructionTime","floor","totalPrice","square","Lng","Lat"])
    df=df[df.square.gt(0)&df.totalPrice.gt(0)&df.Lat.between(-90,90)&df.Lng.between(-180,180)].copy()
    if df.empty: raise ValueError("No valid housing observations")
    q1,q3=df.totalPrice.quantile([.25,.75]);iqr=q3-q1
    df=df[df.totalPrice.between(q1-1.5*iqr,q3+1.5*iqr)].copy()
    lat=np.deg2rad(df.Lat);lng=np.deg2rad(df.Lng);capital_lat=np.deg2rad(39.9042);capital_lng=np.deg2rad(116.4074)
    cos_angle=np.sin(lat)*np.sin(capital_lat)+np.cos(lat)*np.cos(capital_lat)*np.cos(lng-capital_lng)
    df["distanceToCapital"]=np.arccos(np.clip(cos_angle,-1,1))*6371.0088
    df["pricePerSquare"]=df.totalPrice/df.square*1000
    for col in ["subway","elevator"]:
        df[col]=df[col].replace({0:"No",1:"Yes","0":"No","1":"Yes"})
    return df

def analyze(df,out):
    out.mkdir(parents=True,exist_ok=True)
    df[["totalPrice","square","distanceToCapital","pricePerSquare"]].describe().to_csv(out/"summary.csv")
    fig,axes=plt.subplots(1,2,figsize=(11,4))
    axes[0].hist(df.totalPrice,bins=25,color="#246b9f");axes[0].set(title="Distribution of cleaned prices",xlabel="Total price (source units)",ylabel="Count")
    sample=df.sample(min(len(df),2500),random_state=42)
    axes[1].scatter(sample.distanceToCapital,sample.pricePerSquare,alpha=.3,s=10,color="#278b78")
    axes[1].set(title="Distance and unit price",xlabel="Distance to central Beijing (km)",ylabel="Price per m² (source scaling)")
    fig.tight_layout();fig.savefig(out/"housing_patterns.png",dpi=150);plt.close(fig)
    group=df.groupby("elevator").pricePerSquare.agg(["count","median","mean"])
    group.to_csv(out/"elevator_summary.csv")
    fig,ax=plt.subplots(figsize=(6,4));group["median"].plot.bar(ax=ax,color="#278b78")
    ax.set(title="Median unit price by elevator availability",xlabel="Elevator",ylabel="Price per m² (source scaling)")
    fig.tight_layout();fig.savefig(out/"elevator_comparison.png",dpi=150);plt.close(fig)

def main():
    p=argparse.ArgumentParser();p.add_argument("--input",type=Path,default=Path("data/demo.csv"));p.add_argument("--encoding",default="utf-8");p.add_argument("--output",type=Path,default=Path("outputs"));args=p.parse_args()
    raw=pd.read_csv(args.input,encoding=args.encoding,low_memory=False);df=clean(raw)
    print(f"Input rows: {len(raw):,}; cleaned rows: {len(df):,}")
    analyze(df,args.output)
if __name__=="__main__":main()
