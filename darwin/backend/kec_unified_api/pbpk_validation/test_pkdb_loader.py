#!/usr/bin/env python3
"""
Test script for PK-DB Individual Data Loader
"""

from pkdb_individual_data_loader import PKDBIndividualDataLoader
import pandas as pd

print("=" * 80)
print("PK-DB Individual Data Loader - Comprehensive Test")
print("=" * 80)
print()

# Initialize loader
loader = PKDBIndividualDataLoader()

print(f"Total substances in PK-DB: {len(loader.available_substances)}")
print()

# Test drugs (top ones from PK-DB)
test_drugs = ['caffeine', 'midazolam', 'paracetamol', 'morphine', 'omeprazole']

print("Testing individual drugs:")
print("-" * 80)

for drug in test_drugs:
    print(f"\nDRUG: {drug}")
    print("-" * 40)
    
    # Get individual data
    data = loader.get_individual_pk_data(drug)
    
    if len(data) > 0:
        print(f"✓ Observations: {len(data)}")
        
        # Get statistics
        stats = loader.get_drug_statistics(drug)
        print(f"  Studies: {stats.get('n_studies', 'N/A')}")
        print(f"  Columns available: {len(stats.get('data_columns', []))}")
        
        # Show first few rows
        print(f"\n  First 3 rows:")
        print(data.head(3).to_string())
        
        # Try to prepare for Stan
        try:
            stan_data = loader.prepare_for_stan(drug)
            print(f"\n  ✓ Stan data prepared:")
            print(f"    Subjects: {stan_data['N_subjects']}")
            print(f"    Observations: {stan_data['N_obs']}")
            print(f"    Time range: {stan_data['time'].min():.1f} - {stan_data['time'].max():.1f} hours")
            print(f"    Conc range: {stan_data['concentration'].min():.3e} - {stan_data['concentration'].max():.3e}")
        except Exception as e:
            print(f"  ❌ Stan prep failed: {e}")
    else:
        print(f"❌ No data found")

print()
print("=" * 80)
print("Test complete!")
print("=" * 80)




