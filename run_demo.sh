#!/usr/bin/env bash
python data/generate_hospital_data.py --out data/hospital_records.csv --n 20000
python src/analysis.py --input data/hospital_records.csv --out reports/ --sample 0.05
echo "Done. Try: streamlit run app/streamlit_dashboard.py -- --data data/hospital_records.csv"
