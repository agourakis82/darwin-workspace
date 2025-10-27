#!/usr/bin/env python3
"""
AUDITORIA INDEPENDENTE: Correlação KEC vs Tamanho

Este script:
1. Carrega dados RAW (não processados)
2. Calcula KEC do ZERO (sem usar código anterior)
3. Calcula correlação com scipy (independente)
4. Compara com claim original
5. Reporta discrepâncias

CRITICAL: Rode este script ANTES de confiar no r=0.916
"""

import pandas as pd
import numpy as np
from scipy.stats import pearsonr
from rdkit import Chem
from rdkit.Chem import Descriptors
import networkx as nx
from pathlib import Path

print("="*80)
print("AUDITORIA INDEPENDENTE DE CORRELAÇÃO KEC")
print("="*80)

# 1. LOAD RAW DATA (moléculas de teste)
test_molecules = [
    ("H2", "Hydrogen"),
    ("O", "Water precursor"),
    ("CCO", "Ethanol"),
    ("CC(C)O", "Isopropanol"),
    ("c1ccccc1", "Benzene"),
    ("CC(=O)O", "Acetic acid"),
    ("CC(C)Cc1ccc(cc1)C(C)C(=O)O", "Ibuprofen"),
    ("CN1C=NC2=C1C(=O)N(C(=O)N2C)C", "Caffeine"),
    ("CC(C)NCC(COc1ccccc1)O", "Propranolol"),
    ("CC(=O)Oc1ccccc1C(=O)O", "Aspirin"),
    ("c1ccc2c(c1)ccc3c2cccc3", "Anthracene"),
    ("C1CCC2(CC1)CCC3(C2CCC4(C3CCC5(C4CC(CC5)O)C)C)C", "Cholesterol"),
    ("CC12CCC3C(C1CCC2O)CCC4=CC(=O)CCC34C", "Testosterone")
]

# 2. RECALCULAR KEC DO ZERO (implementação INDEPENDENTE)
def calculate_kec_independent(smiles):
    """
    Reimplementação from scratch (SEM usar código do Cursor)
    
    Se os resultados divergirem, há problema!
    """
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    
    # Graph construction
    G = nx.Graph()
    for atom in mol.GetAtoms():
        G.add_node(atom.GetIdx())
    for bond in mol.GetBonds():
        G.add_edge(bond.GetBeginAtomIdx(), bond.GetEndAtomIdx())
    
    # Spectral entropy (eigenvalues of adjacency)
    try:
        adj_matrix = nx.adjacency_matrix(G).todense()
        eigenvalues = np.linalg.eigvalsh(adj_matrix)
        eigenvalues = eigenvalues[eigenvalues > 1e-10]  # Remove near-zero
        
        if len(eigenvalues) == 0:
            h_spectral = 0.0
        else:
            probs = eigenvalues / eigenvalues.sum()
            probs = probs[probs > 0]  # Remove zeros
            h_spectral = -np.sum(probs * np.log2(probs))
    except Exception as e:
        print(f"   Error calculating h_spectral: {e}")
        h_spectral = np.nan
    
    return {
        'h_spectral': h_spectral,
        'num_atoms': mol.GetNumAtoms(),
        'num_bonds': mol.GetNumBonds()
    }

# 3. RECALCULAR PARA TODAS AS MOLÉCULAS
print("\n📊 Calculando KEC para todas as moléculas (from scratch)...")
results = []
for smiles, name in test_molecules:
    kec = calculate_kec_independent(smiles)
    if kec and not np.isnan(kec['h_spectral']):
        results.append({
            'smiles': smiles,
            'name': name,
            'h_spectral': kec['h_spectral'],
            'size': kec['num_atoms'],
            'bonds': kec['num_bonds']
        })
        print(f"   {name:20s}: H={kec['h_spectral']:.3f}, size={kec['num_atoms']}")

df = pd.DataFrame(results)

print(f"\n✅ {len(df)} moléculas processadas")

# 4. CALCULAR CORRELAÇÃO INDEPENDENTE
if len(df) > 2:
    correlation, pvalue = pearsonr(df['h_spectral'], df['size'])
    
    print("\n" + "="*80)
    print("RESULTADOS DA AUDITORIA")
    print("="*80)
    print(f"\nCLAIM ORIGINAL:        r = 0.916")
    print(f"CÁLCULO INDEPENDENTE:  r = {correlation:.3f}")
    print(f"P-value:               {pvalue:.3e}")
    print(f"\nDISCREPÂNCIA:          {abs(correlation - 0.916):.3f}")
    
    if abs(correlation - 0.916) > 0.05:
        print("\n⚠️  WARNING: DISCREPÂNCIA SIGNIFICATIVA!")
        print("    O claim original pode estar ERRADO ou usar dataset diferente.")
    else:
        print("\n✅ VALIDADO: Claim está correto (tolerância 5%)")
    
    # 5. ESTATÍSTICAS ADICIONAIS
    print("\n" + "="*80)
    print("ESTATÍSTICAS DESCRITIVAS")
    print("="*80)
    print(f"\nH_spectral:")
    print(f"  Min:  {df['h_spectral'].min():.3f}")
    print(f"  Max:  {df['h_spectral'].max():.3f}")
    print(f"  Mean: {df['h_spectral'].mean():.3f}")
    print(f"  Std:  {df['h_spectral'].std():.3f}")
    
    print(f"\nMolecular size (atoms):")
    print(f"  Min:  {df['size'].min()}")
    print(f"  Max:  {df['size'].max()}")
    print(f"  Mean: {df['size'].mean():.1f}")
    print(f"  Std:  {df['size'].std():.1f}")
    
    # 6. SALVAR EVIDÊNCIA
    Path("audit_results").mkdir(exist_ok=True)
    df.to_csv('audit_results/kec_correlation_independent.csv', index=False)
    
    print("\n" + "="*80)
    print("EVIDÊNCIA SALVA")
    print("="*80)
    print("Arquivo: audit_results/kec_correlation_independent.csv")
    print("REVISE OS DADOS BRUTOS VOCÊ MESMO!")
    print("="*80)
    
    # 7. COMPARAÇÃO COM DADOS ORIGINAIS (se existirem)
    original_file = Path("data/kec_validation_13_mols.csv")
    if original_file.exists():
        print("\n" + "="*80)
        print("COMPARAÇÃO COM DADOS ORIGINAIS")
        print("="*80)
        df_orig = pd.read_csv(original_file)
        print(f"Original dataset: {len(df_orig)} moléculas")
        print(f"Audit dataset:    {len(df)} moléculas")
        
        if 'h_spectral' in df_orig.columns and 'size' in df_orig.columns:
            # Merge on smiles
            merged = df.merge(df_orig, on='smiles', suffixes=('_audit', '_orig'))
            if len(merged) > 0:
                print(f"\nMoléculas em comum: {len(merged)}")
                
                # Compare h_spectral values
                h_diff = np.abs(merged['h_spectral_audit'] - merged['h_spectral_orig'])
                print(f"\nDiferença em H_spectral:")
                print(f"  Mean: {h_diff.mean():.4f}")
                print(f"  Max:  {h_diff.max():.4f}")
                
                if h_diff.max() > 0.01:
                    print("\n⚠️  WARNING: Valores de H_spectral divergem!")
                else:
                    print("\n✅ Valores de H_spectral consistentes")
else:
    print("\n❌ Dados insuficientes para calcular correlação (n < 3)")

