import pandas as pd, os
def load_hospital(path, nrows=None):
    if not os.path.exists(path):
        raise FileNotFoundError(f'Data file not found: {path}')
    return pd.read_csv(path, parse_dates=['admission_date','discharge_date'], nrows=nrows)
if __name__ == '__main__':
    print('etl: use load_hospital(path)')
