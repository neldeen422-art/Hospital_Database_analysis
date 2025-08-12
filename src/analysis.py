import argparse, os
import pandas as pd, numpy as np, matplotlib.pyplot as plt, seaborn as sns
from src.etl import load_hospital
sns.set(style='whitegrid', font_scale=1.0)

def ensure_dir(p): os.makedirs(p, exist_ok=True)

def plot_admissions_over_time(df, out_dir):
    s = df.set_index('admission_date').resample('W').size()
    plt.figure(figsize=(12,4)); plt.plot(s.index, s.values, color='#2a9d8f'); plt.title('Weekly Admissions'); plt.xlabel('Week'); plt.ylabel('Admissions'); plt.tight_layout(); plt.savefig(os.path.join(out_dir,'weekly_admissions.png'), dpi=200); plt.close()

def plot_age_distribution(df, out_dir):
    plt.figure(figsize=(8,4)); sns.histplot(df['age'].clip(0,100), bins=40); plt.title('Age distribution'); plt.xlabel('Age'); plt.tight_layout(); plt.savefig(os.path.join(out_dir,'age_distribution.png'), dpi=200); plt.close()

def plot_gender_pie(df, out_dir):
    counts = df['gender'].value_counts()
    plt.figure(figsize=(5,5)); plt.pie(counts.values, labels=counts.index, autopct='%1.1f%%', startangle=140); plt.title('Gender share'); plt.tight_layout(); plt.savefig(os.path.join(out_dir,'gender_share.png'), dpi=200); plt.close()

def top_diagnoses(df, out_dir):
    top = df['diagnosis'].value_counts().head(15)
    plt.figure(figsize=(8,6)); sns.barplot(x=top.values, y=top.index); plt.title('Top Diagnoses'); plt.tight_layout(); plt.savefig(os.path.join(out_dir,'top_diagnoses.png'), dpi=200); plt.close()

def length_of_stay(df, out_dir):
    plt.figure(figsize=(8,4)); sns.histplot(df['length_of_stay'].clip(0,60), bins=40); plt.title('Length of Stay (days)'); plt.tight_layout(); plt.savefig(os.path.join(out_dir,'length_of_stay.png'), dpi=200); plt.close()

def readmission_rate_by_dept(df, out_dir):
    tmp = df.groupby('department')['readmitted_within_30d'].mean().sort_values(ascending=False)*100
    plt.figure(figsize=(8,5)); sns.barplot(x=tmp.values, y=tmp.index); plt.xlabel('Readmission rate (%)'); plt.title('Readmission rate by department'); plt.tight_layout(); plt.savefig(os.path.join(out_dir,'readmit_by_dept.png'), dpi=200); plt.close()

def bed_occupancy_sim(df, out_dir):
    rng = pd.date_range(df['admission_date'].min().floor('D'), df['discharge_date'].max().ceil('D'), freq='D')
    occ = pd.Series(0, index=rng)
    for _, row in df.iterrows():
        a = row['admission_date'].floor('D'); d = row['discharge_date'].ceil('D')
        occ[a:d] += 1
    occ = occ.rolling(window=7, min_periods=1).mean()
    plt.figure(figsize=(12,4)); plt.plot(occ.index, occ.values); plt.title('Estimated bed occupancy (7-day MA)'); plt.xlabel('Date'); plt.ylabel('Occupied beds'); plt.tight_layout(); plt.savefig(os.path.join(out_dir,'bed_occupancy.png'), dpi=200); plt.close()

def diagnosis_cooccurrence(df, out_dir):
    pairs = {}
    grouped = df.groupby('patient_id')['diagnosis'].apply(lambda x: list(x.unique()))
    for diags in grouped:
        for i in range(len(diags)):
            for j in range(i+1, len(diags)):
                a,b = sorted([diags[i],diags[j]])
                pairs[(a,b)] = pairs.get((a,b),0)+1
    top = df['diagnosis'].value_counts().head(12).index.tolist()
    mat = pd.DataFrame(0, index=top, columns=top)
    for (a,b),v in pairs.items():
        if a in top and b in top:
            mat.loc[a,b] = v; mat.loc[b,a] = v
    plt.figure(figsize=(8,6)); sns.heatmap(mat, annot=True, fmt='d', cmap='Reds'); plt.title('Diagnosis co-occurrence (top diagnoses)'); plt.tight_layout(); plt.savefig(os.path.join(out_dir,'diag_cooccurrence.png'), dpi=200); plt.close()

def cost_distribution(df, out_dir):
    plt.figure(figsize=(8,4)); sns.histplot(df['cost_usd'].clip(0,20000), bins=60); plt.title('Treatment cost distribution (clipped)'); plt.tight_layout(); plt.savefig(os.path.join(out_dir,'cost_distribution.png'), dpi=200); plt.close()

def cluster_patients(df, out_dir):
    from sklearn.cluster import KMeans
    feat = df.groupby('patient_id').agg({'age':'mean','length_of_stay':'mean','cost_usd':'sum','readmitted_within_30d':'sum'}).fillna(0)
    sample = feat.sample(min(2000,len(feat)), random_state=42)
    X = sample[['age','length_of_stay','cost_usd']].copy()
    X['cost_usd'] = np.log1p(X['cost_usd'])
    kmeans = KMeans(n_clusters=4, random_state=42).fit(X)
    sample['cluster'] = kmeans.labels_
    plt.figure(figsize=(8,6)); sns.scatterplot(x=X['age'], y=X['length_of_stay'], hue=sample['cluster'], palette='Set2'); plt.title('Patient clusters (age vs LOS)'); plt.tight_layout(); plt.savefig(os.path.join(out_dir,'patient_clusters.png'), dpi=200); plt.close()

def outcome_by_age(df, out_dir):
    tmp = df.groupby(pd.cut(df['age'], bins=[0,18,35,50,65,80,120]))['outcome'].value_counts(normalize=True).unstack().fillna(0)
    tmp.plot(kind='bar', stacked=True, figsize=(10,5)); plt.title('Outcome by age group'); plt.tight_layout(); plt.savefig(os.path.join(out_dir,'outcome_by_age.png'), dpi=200); plt.close()

def save_summary(df, out_dir):
    summary = {
        'total_admissions': [len(df)],
        'unique_patients': [df['patient_id'].nunique()],
        'date_min': [df['admission_date'].min()],
        'date_max': [df['admission_date'].max()],
        'avg_length_of_stay': [df['length_of_stay'].mean()],
        'avg_cost': [df['cost_usd'].mean()]
    }
    pd.DataFrame(summary).to_csv(os.path.join(out_dir,'summary_metrics.csv'), index=False)

def run_all(input_csv, out_dir, sample_frac=None):
    ensure_dir(out_dir)
    df = load_hospital(input_csv)
    if sample_frac:
        df = df.sample(frac=sample_frac, random_state=42)
    print('Rows:', len(df))
    plot_admissions_over_time(df, out_dir)
    plot_age_distribution(df, out_dir)
    plot_gender_pie(df, out_dir)
    top_diagnoses(df, out_dir)
    length_of_stay(df, out_dir)
    readmission_rate_by_dept(df, out_dir)
    bed_occupancy_sim(df, out_dir)
    diagnosis_cooccurrence(df, out_dir)
    cost_distribution(df, out_dir)
    cluster_patients(df, out_dir)
    outcome_by_age(df, out_dir)
    save_summary(df, out_dir)
    print('Saved plots to', out_dir)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', required=True)
    parser.add_argument('--out', default='reports/')
    parser.add_argument('--sample', type=float, default=None)
    args = parser.parse_args()
    run_all(args.input, args.out, sample_frac=args.sample)
