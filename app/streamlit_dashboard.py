import streamlit as st
import pandas as pd
import plotly.express as px
import sys, os
from PIL import Image

# Make sure 'src' folder is on Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.etl import load_hospital

st.set_page_config(layout='wide', page_title='Hospital Analytics Dashboard')
st.title('Hospital Analytics - Dashboard')

# Sidebar: data path input
data_path = st.sidebar.text_input('Data CSV path', 'data/hospital_records.csv')

try:
    df = load_hospital(data_path)
except Exception as e:
    st.error(f'Failed to load data: {e}')
    st.stop()

# Combine first_name and last_name into patient_name
df["patient_name"] = df["first_name"].str.strip() + " " + df["last_name"].str.strip()

# Sidebar: filters
st.sidebar.header('Filters')

# Patient search
search_name = st.sidebar.text_input("🔍 Search patient by name")

# Date filter
min_date, max_date = df['admission_date'].min().date(), df['admission_date'].max().date()
start_date, end_date = st.sidebar.date_input(
    'Date range',
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)
if isinstance(start_date, (list, tuple)):
    start_date, end_date = start_date

# Department filter
dept = st.sidebar.multiselect(
    'Department',
    options=sorted(df['department'].unique()),
    default=sorted(df['department'].unique())[:5]
)

# Apply filters
mask = (df['admission_date'].dt.date >= start_date) & (df['admission_date'].dt.date <= end_date)
if dept:
    mask &= df['department'].isin(dept)
if search_name:
    mask &= df['patient_name'].str.contains(search_name, case=False, na=False)

dff = df[mask]

# Metrics
c1, c2, c3 = st.columns(3)
c1.metric('Admissions', f"{len(dff):,}")
c2.metric('Unique patients', f"{dff['patient_id'].nunique():,}")
c3.metric('Avg LOS (days)', f"{dff['length_of_stay'].mean():.2f}")

# Show filtered table
st.subheader('Filtered Records')
st.dataframe(dff)

# Charts
st.subheader('Admissions over time')
weekly = dff.set_index('admission_date').resample('W').size()
st.line_chart(weekly)

st.subheader('Top diagnoses')
top = dff['diagnosis'].value_counts().head(10)
st.bar_chart(top)

st.subheader('Age distribution')
fig = px.histogram(dff, x='age', nbins=40, title='Age distribution')
st.plotly_chart(fig, use_container_width=True)

# Display PNG images from reports/ folder (without title and with fixed parameter)
report_dir = "reports"
image_files = [f for f in os.listdir(report_dir) if f.endswith(".png")]

if not image_files:
    st.info("No PNG charts found in the reports folder.")
else:
    for img_file in sorted(image_files):
        img_path = os.path.join(report_dir, img_file)
        st.image(Image.open(img_path), caption=img_file, use_container_width=True)

st.caption('This is a demo dashboard using synthetic data done by Nour')
