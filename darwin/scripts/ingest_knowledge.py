#!/usr/bin/env python3
"""
Darwin Knowledge Base Ingestion Script

Alimenta a base de conhecimento do Darwin com:
- PDFs de papers
- Datasets
- Notas de pesquisa
- Livros técnicos
"""

import os
import sys
import requests
from pathlib import Path
from typing import List, Dict
import argparse


DARWIN_API = os.getenv("DARWIN_API", "http://localhost:8090/api/v1")


def upload_pdf_to_rag(pdf_path: Path, domain: str, metadata: Dict = None) -> Dict:
    """
    Upload PDF para Darwin RAG++.

    Args:
        pdf_path: Path to PDF file
        domain: Research domain (biomaterials, neuroscience, etc.)
        metadata: Optional metadata dict

    Returns:
        API response with document_id
    """
    url = f"{DARWIN_API}/rag-plus/documents"

    with open(pdf_path, 'rb') as f:
        files = {'file': (pdf_path.name, f, 'application/pdf')}
        data = {
            'domain': domain,
            'metadata': str(metadata or {})
        }

        try:
            response = requests.post(url, files=files, data=data, timeout=60)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"  ❌ Error uploading {pdf_path.name}: {e}")
            return {}


def ingest_directory(directory: Path, domain: str, recursive: bool = True) -> List[Dict]:
    """
    Ingest all PDFs from a directory.

    Args:
        directory: Directory containing PDFs
        domain: Research domain
        recursive: Search subdirectories

    Returns:
        List of upload results
    """
    results = []

    pattern = "**/*.pdf" if recursive else "*.pdf"
    pdf_files = list(directory.glob(pattern))

    print(f"📚 Found {len(pdf_files)} PDFs in {directory}")

    for i, pdf_file in enumerate(pdf_files, 1):
        print(f"  [{i}/{len(pdf_files)}] Uploading {pdf_file.name}...")

        metadata = {
            "filename": pdf_file.name,
            "path": str(pdf_file.relative_to(directory)),
            "size_mb": pdf_file.stat().st_size / (1024 * 1024),
        }

        result = upload_pdf_to_rag(pdf_file, domain, metadata)

        if result:
            print(f"    ✅ Indexed: {result.get('document_id', 'unknown')}")
            results.append(result)

    return results


def ingest_by_domain(base_dir: Path):
    """
    Ingest papers organized by domain.

    Expected structure:
    base_dir/
      biomaterials/*.pdf
      neuroscience/*.pdf
      philosophy/*.pdf
      medicine/*.pdf
    """
    domains = ["biomaterials", "neuroscience", "philosophy", "medicine", "complex_systems"]

    total_ingested = 0

    for domain in domains:
        domain_dir = base_dir / domain

        if not domain_dir.exists():
            print(f"⏭️  Skipping {domain} (directory not found)")
            continue

        print(f"\n🔬 Ingesting {domain.upper()} papers...")
        results = ingest_directory(domain_dir, domain)
        total_ingested += len(results)
        print(f"  ✅ {len(results)} papers indexed for {domain}")

    print(f"\n🎉 Total ingested: {total_ingested} documents")


def test_search(query: str, domain: str = None):
    """Test RAG++ search after ingestion."""
    url = f"{DARWIN_API}/rag-plus/search"

    payload = {
        "query": query,
        "top_k": 5
    }

    if domain:
        payload["domain"] = domain

    try:
        response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        results = response.json()

        print(f"\n🔍 Search results for: '{query}'")
        for i, result in enumerate(results.get("results", []), 1):
            print(f"  [{i}] {result.get('title', 'Untitled')} (score: {result.get('score', 0):.3f})")

    except Exception as e:
        print(f"❌ Search failed: {e}")


def main():
    parser = argparse.ArgumentParser(description="Darwin Knowledge Base Ingestion")
    parser.add_argument("directory", type=Path, help="Base directory with papers")
    parser.add_argument("--domain", help="Single domain to ingest (default: auto-detect)")
    parser.add_argument("--test-query", help="Test query after ingestion")
    parser.add_argument("--api", default="http://localhost:8090/api/v1", help="Darwin API URL")

    args = parser.parse_args()

    global DARWIN_API
    DARWIN_API = args.api

    # Check Darwin is running
    try:
        health = requests.get(f"{args.api.replace('/api/v1', '')}/health", timeout=5)
        health.raise_for_status()
        print("✅ Darwin is running\n")
    except:
        print("❌ Darwin is not running. Start it first:")
        print("   cd darwin/backend/kec_unified_api && python -m app.main")
        sys.exit(1)

    # Ingest
    if args.domain:
        print(f"🔬 Ingesting {args.domain} papers from {args.directory}")
        results = ingest_directory(args.directory, args.domain)
        print(f"✅ {len(results)} documents indexed")
    else:
        ingest_by_domain(args.directory)

    # Test search
    if args.test_query:
        test_search(args.test_query, args.domain)


if __name__ == "__main__":
    main()