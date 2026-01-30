import pandas as pd
import os
import zipfile
import io

def build_brick():
    # Paths
    zip_path = "download/data.zip"
    brick_path = "brick/data.parquet"
    os.makedirs(os.path.dirname(brick_path), exist_ok=True)
    
    # Open zip
    with zipfile.ZipFile(zip_path, 'r') as z:
        # Helper to read file from zip
        def read_csv_from_zip(filename, **kwargs):
            with z.open(filename) as f:
                return pd.read_csv(f, sep='|', low_memory=False, **kwargs)

        # Find the folder name (e.g. ecotox_ascii_12_11_2025)
        root_dir = [n for n in z.namelist() if n.endswith('/')][0]
        
        print("Loading chemicals...")
        chemicals = read_csv_from_zip(f"{root_dir}validation/chemicals.txt", dtype=str)
        
        print("Loading species...")
        species = read_csv_from_zip(f"{root_dir}validation/species.txt", dtype=str)
        
        print("Loading tests...")
        tests = read_csv_from_zip(f"{root_dir}tests.txt", dtype=str)
        
        print("Loading results...")
        results = read_csv_from_zip(f"{root_dir}results.txt", dtype=str)

    print("Processing data...")
    
    # 1. Prepare Chemicals
    # chemicals columns: cas_number|chemical_name|ecotox_group|dtxsid
    # We rename to match target schema or to avoid collisions
    chemicals = chemicals.rename(columns={
        'cas_number': 'test_cas', 
        'ecotox_group': 'chemical_group'
    })
    # Now columns are: test_cas, chemical_name, chemical_group, dtxsid
    chem_cols = ['test_cas', 'chemical_name', 'chemical_group', 'dtxsid']
    
    # 2. Prepare Species
    # species columns: species_number|common_name|latin_name|...|ecotox_group|ncbi_taxid
    species = species.rename(columns={
        'latin_name': 'species_latin', 
        'common_name': 'species_common'
    })
    # We only need specific columns
    species_cols = ['species_number', 'species_latin', 'species_common']
    
    # 3. Merge Tests with Chemicals and Species
    # tests columns: test_id|test_cas|species_number|...
    
    # tests -> chemicals
    tests_merged = tests.merge(chemicals[chem_cols], on='test_cas', how='left')
    
    # tests -> species
    tests_merged = tests_merged.merge(species[species_cols], on='species_number', how='left')
    
    # 4. Merge Results with Tests
    # results columns: result_id|test_id|endpoint|...
    final_df = results.merge(tests_merged, on='test_id', how='left')
    
    # 5. Select Final Columns
    cols_to_keep = [
        # Chemical
        'test_cas', 'chemical_name', 'chemical_group', 'dtxsid',
        # Species
        'species_latin', 'species_common',
        # Test/Result
        'endpoint', 'effect', 'measurement', 
        'conc1_mean', 'conc1_unit',
        'obs_duration_mean', 'obs_duration_unit',
        'study_duration_mean', 'study_duration_unit',
        'test_location', 'media_type'
    ]
    
    # Add smiles placeholder
    final_df['smiles'] = None
    
    # Filter only columns that exist
    available_cols = [c for c in cols_to_keep if c in final_df.columns]
    final_df = final_df[available_cols + ['smiles']]
    
    # Rename for standard schema
    final_df = final_df.rename(columns={
        'test_cas': 'cas_number',
        'conc1_mean': 'concentration_mean',
        'conc1_unit': 'concentration_unit',
        'obs_duration_mean': 'observation_duration_mean',
        'obs_duration_unit': 'observation_duration_unit'
    })
    
    # 6. Cleanup
    # Drop rows where cas_number or endpoint is really missing if desired, but we keep as much as possible.
    # We might want to convert numeric columns to proper types to save space, but keeping as string is safer for raw data brick.
    
    print(f"Saving {len(final_df)} records to parquet...")
    final_df.to_parquet(brick_path, compression='snappy')

if __name__ == "__main__":
    build_brick()
