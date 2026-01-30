import pandas as pd
import os

try:
    df = pd.read_parquet("brick/data.parquet")
    print(f"Loaded {len(df)} rows.")
    print("Columns:", df.columns.tolist())
    print("First row:", df.iloc[0].to_dict())
    
    # Check for meaningful data
    non_null_conc = df['concentration_mean'].notna().sum()
    print(f"Rows with concentration: {non_null_conc}")
    
    non_null_cas = df['cas_number'].notna().sum()
    print(f"Rows with CAS: {non_null_cas}")

except Exception as e:
    print(f"Error: {e}")
