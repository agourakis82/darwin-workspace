#!/usr/bin/env python3
"""
Auditoria de NOVELTY: KEC Molecular Descriptors

Busca sistemática para verificar se KEC molecular já foi publicado.

Queries de busca:
1. "Forman curvature" + "molecules"
2. "Ricci curvature" + "molecular graphs"
3. "spectral entropy" + "QSAR"
4. "small-worldness" + "chemical space"
5. "fractal dimension" + "drug discovery"

CRITICAL: Se achar 1+ paper similar, KEC molecular NÃO é novel!
"""

import requests
import json
from pathlib import Path
import time

print("="*80)
print("AUDITORIA DE NOVELTY: KEC MOLECULAR DESCRIPTORS")
print("="*80)

# Queries de busca
queries = [
    {
        'term': 'Forman curvature molecules',
        'rationale': 'Busca direta por Forman curvature em moléculas'
    },
    {
        'term': 'Ricci curvature molecular graphs',
        'rationale': 'Busca por Ricci curvature (relacionada a Forman) em grafos moleculares'
    },
    {
        'term': 'spectral entropy QSAR molecular',
        'rationale': 'Busca por entropia espectral em QSAR'
    },
    {
        'term': 'small-worldness chemical space drug',
        'rationale': 'Busca por small-worldness em espaço químico'
    },
    {
        'term': 'graph curvature drug discovery',
        'rationale': 'Busca ampla por curvatura de grafos em drug discovery'
    },
    {
        'term': 'topological descriptors entropy curvature molecular',
        'rationale': 'Busca por combinação de entropy + curvature em descritores moleculares'
    }
]

# PubMed search via NCBI E-utilities (sem API key, mas com rate limiting)
def search_pubmed(query, max_results=20):
    """Search PubMed using NCBI E-utilities."""
    base_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
    params = {
        'db': 'pubmed',
        'term': query,
        'retmax': max_results,
        'retmode': 'json'
    }
    
    try:
        response = requests.get(base_url, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            pmids = data.get('esearchresult', {}).get('idlist', [])
            count = int(data.get('esearchresult', {}).get('count', 0))
            return {'pmids': pmids, 'count': count}
        else:
            return {'pmids': [], 'count': 0, 'error': f'HTTP {response.status_code}'}
    except Exception as e:
        return {'pmids': [], 'count': 0, 'error': str(e)}

# Google Scholar suggestion (manual)
def get_google_scholar_url(query):
    """Generate Google Scholar search URL."""
    query_encoded = query.replace(' ', '+')
    return f"https://scholar.google.com/scholar?q={query_encoded}"

# arXiv API search
def search_arxiv(query, max_results=20):
    """Search arXiv using their API."""
    base_url = "http://export.arxiv.org/api/query"
    params = {
        'search_query': f'all:{query}',
        'start': 0,
        'max_results': max_results
    }
    
    try:
        response = requests.get(base_url, params=params, timeout=10)
        if response.status_code == 200:
            # Parse XML response
            import xml.etree.ElementTree as ET
            root = ET.fromstring(response.content)
            entries = root.findall('{http://www.w3.org/2005/Atom}entry')
            return {'count': len(entries), 'entries': entries}
        else:
            return {'count': 0, 'error': f'HTTP {response.status_code}'}
    except Exception as e:
        return {'count': 0, 'error': str(e)}

# Run searches
results = []

print("\n🔍 Executando buscas sistemáticas...\n")

for i, query_info in enumerate(queries, 1):
    query = query_info['term']
    print(f"{i}. Query: \"{query}\"")
    print(f"   Rationale: {query_info['rationale']}")
    
    # PubMed search
    print(f"   Searching PubMed...", end='')
    pubmed_result = search_pubmed(query)
    print(f" {pubmed_result['count']} results")
    
    # arXiv search
    print(f"   Searching arXiv...", end='')
    arxiv_result = search_arxiv(query)
    print(f" {arxiv_result['count']} results")
    
    # Google Scholar URL
    scholar_url = get_google_scholar_url(query)
    
    result = {
        'query': query,
        'rationale': query_info['rationale'],
        'pubmed': {
            'count': pubmed_result['count'],
            'pmids': pubmed_result.get('pmids', [])[:5],  # Top 5
            'url': f"https://pubmed.ncbi.nlm.nih.gov/?term={query.replace(' ', '+')}"
        },
        'arxiv': {
            'count': arxiv_result['count']
        },
        'google_scholar_url': scholar_url
    }
    
    results.append(result)
    
    print(f"   Google Scholar: {scholar_url}")
    print()
    
    # Rate limiting (be nice to APIs)
    time.sleep(1)

# Summary
print("="*80)
print("RESUMO DA BUSCA")
print("="*80)

total_pubmed = sum(r['pubmed']['count'] for r in results)
total_arxiv = sum(r['arxiv']['count'] for r in results)

print(f"\nTotal PubMed results: {total_pubmed}")
print(f"Total arXiv results: {total_arxiv}")

# Critical results
critical_queries = [r for r in results if r['pubmed']['count'] > 0 or r['arxiv']['count'] > 0]

if len(critical_queries) > 0:
    print(f"\n⚠️  ATENÇÃO: {len(critical_queries)} queries retornaram resultados!")
    print("\nQueries com resultados:")
    for r in critical_queries:
        print(f"  - \"{r['query']}\"")
        print(f"    PubMed: {r['pubmed']['count']}, arXiv: {r['arxiv']['count']}")
        if r['pubmed']['pmids']:
            print(f"    PMIDs: {', '.join(r['pubmed']['pmids'][:5])}")
else:
    print("\n✅ Nenhum resultado encontrado em nenhuma database!")
    print("   Isso SUGERE (mas não prova) que KEC molecular é NOVEL.")

# Save results
output_dir = Path("audit_results")
output_dir.mkdir(exist_ok=True)

with open(output_dir / "novelty_search_results.json", 'w') as f:
    json.dump(results, f, indent=2)

print("\n" + "="*80)
print("PRÓXIMOS PASSOS - REVISÃO MANUAL")
print("="*80)
print("\n🔍 VOCÊ DEVE:")
print("\n1. REVISAR OS PMIDs encontrados:")
for r in results:
    if r['pubmed']['count'] > 0:
        print(f"\n   Query: \"{r['query']}\"")
        print(f"   URL: {r['pubmed']['url']}")

print("\n2. BUSCAR NO GOOGLE SCHOLAR:")
for r in results:
    print(f"\n   Query: \"{r['query']}\"")
    print(f"   URL: {r['google_scholar_url']}")

print("\n3. VERIFICAR SE ALGUM PAPER:")
print("   a) Usa Forman curvature em moléculas")
print("   b) Usa Ricci curvature em grafos moleculares")
print("   c) Combina entropy + curvature para descritores moleculares")
print("   d) Aplica KEC-like metrics em QSAR/drug discovery")

print("\n4. SE ENCONTRAR PAPER SIMILAR:")
print("   ❌ SEU CLAIM DE NOVELTY ESTÁ ERRADO")
print("   → Citar o paper como prior work")
print("   → Ajustar o claim para \"First application to PBPK\" ou similar")

print("\n5. SE NÃO ENCONTRAR:")
print("   ✅ KEC molecular PODE ser NOVEL")
print("   → Mas faça busca mais ampla (Web of Science, Scopus)")
print("   → Consulte especialistas em quimioinformática")

print("\n" + "="*80)
print("Resultados salvos em: audit_results/novelty_search_results.json")
print("="*80)

