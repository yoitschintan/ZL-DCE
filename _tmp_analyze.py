import pandas as pd
df = pd.read_csv('mastr_data_cleaned/EinheitenWind_normalized.csv')
for bl in sorted(df['Bundesland'].unique()):
    sub = df[df['Bundesland']==bl].dropna(subset=['Breitengrad','Laengengrad'])
    if len(sub) > 0:
        med_lat = sub['Breitengrad'].median()
        med_lon = sub['Laengengrad'].median()
        ort = sub.iloc[0]['Ort']
        lk = sub.iloc[0]['Landkreis']
        print(f"{bl}: lat={med_lat:.2f} lon={med_lon:.2f} n={len(sub)} ort={ort} lk={lk}")
