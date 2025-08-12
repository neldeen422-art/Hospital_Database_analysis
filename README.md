Hospital Analytics - Portfolio Project

Quick run:
1. Create & activate venv:
   python -m venv .venv
   source .venv/bin/activate   # or .venv\Scripts\activate on Windows
2. Install dependencies:
   pip install -r requirements.txt
3. Generate & analyze (demo):
   python data/generate_hospital_data.py --out data/hospital_records.csv --n 20000
   python src/analysis.py --input data/hospital_records.csv --out reports/ --sample 0.05
4. Optional: open notebook or run dashboard:
   streamlit run app/streamlit_dashboard.py -- --data data/hospital_records.csv
