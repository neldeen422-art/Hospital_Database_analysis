#!/usr/bin/env python3
import argparse, os, random
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

FIRST = ['James','Mary','John','Patricia','Robert','Jennifer','Michael','Linda','William','Elizabeth','David','Barbara','Richard','Susan','Joseph','Jessica','Thomas','Sarah','Charles','Karen']
LAST = ['Smith','Johnson','Williams','Brown','Jones','Garcia','Miller','Davis','Rodriguez','Martinez','Hernandez','Lopez','Gonzalez','Wilson','Anderson','Thomas','Taylor','Moore','Jackson','Martin']
GENDERS = ['M','F','Other']

DEPARTMENTS = ['Emergency','Cardiology','Neurology','Oncology','Pediatrics','Orthopedics','General Surgery','ENT','Maternity','ICU']
DIAGNOSES = ['Hypertension','Diabetes','Fracture','Stroke','Asthma','COPD','Cancer','Infection','Delivery','Appendicitis','Migraine','Pneumonia','Sepsis','COVID-19','Chest Pain']
PROCEDURES = ['X-Ray','MRI','CT','Surgery','Blood Test','IV Therapy','Physiotherapy','Chemotherapy','Vaccination','Ultrasound']
OUTCOMES = ['Recovered','Transferred','Deceased','Against Advice']

def rand_name():
    return random.choice(FIRST), random.choice(LAST)

def rand_date(start, end):
    delta = end - start
    return start + timedelta(seconds=random.randint(0, int(delta.total_seconds())))

def generate(out_path, n=50000, start_year=2018, end_year=2025):
    random.seed(42)
    np.random.seed(42)
    start = datetime(start_year,1,1)
    end = datetime(end_year,12,31,23,59,59)

    patient_pool = ['P' + str(i).zfill(7) for i in range(1, max(20000, n//2))]
    bed_pool = ['B' + str(i).zfill(4) for i in range(1, 501)]
    physicians = ['Dr. ' + s for s in ['Adams','Baker','Clark','Davis','Evans','Frank','Green','Hall','Irwin','Jenkins','Khan','Lopez','Miller','Norris']]

    rows = []
    for i in range(n):
        patient_id = random.choice(patient_pool)
        first, last = rand_name()
        gender = random.choices(GENDERS, weights=[0.49,0.49,0.02])[0]
        age = int(abs(np.random.normal(50, 22))) + 1
        admission_id = 'A' + str(i+1).zfill(9)
        admission_date = rand_date(start, end)
        los = max(1, int(abs(np.random.exponential(scale=4)) ))
        discharge_date = admission_date + timedelta(days=los, hours=random.randint(0,23), minutes=random.randint(0,59))
        dept = random.choices(DEPARTMENTS, weights=[0.18,0.12,0.08,0.06,0.1,0.1,0.12,0.06,0.1,0.08])[0]
        diagnosis = random.choice(DIAGNOSES)
        procs = '|'.join(random.sample(PROCEDURES, k=random.randint(1,3)))
        outcome = random.choices(OUTCOMES, weights=[0.85,0.05,0.03,0.07])[0]
        readmit = 1 if random.random() < 0.08 else 0
        bed = random.choice(bed_pool)
        physician = random.choice(physicians)
        cost = round(np.random.gamma(2.0, 2000.0) + los*500 + random.uniform(0,1000),2)

        rows.append({
            'patient_id': patient_id,
            'first_name': first,
            'last_name': last,
            'gender': gender,
            'age': age,
            'admission_id': admission_id,
            'admission_date': admission_date.isoformat(sep=' '),
            'discharge_date': discharge_date.isoformat(sep=' '),
            'department': dept,
            'diagnosis': diagnosis,
            'procedures': procs,
            'length_of_stay': los,
            'outcome': outcome,
            'readmitted_within_30d': readmit,
            'bed_id': bed,
            'attending_physician': physician,
            'cost_usd': cost
        })

    df = pd.DataFrame(rows)
    os.makedirs(os.path.dirname(out_path) or '.', exist_ok=True)
    df.to_csv(out_path, index=False)
    print(f'Wrote {len(df)} rows to {out_path}')

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', default='data/hospital_records.csv')
    parser.add_argument('--n', type=int, default=50000)
    args = parser.parse_args()
    generate(args.out, args.n)
