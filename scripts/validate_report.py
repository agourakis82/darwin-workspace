#!/usr/bin/env python3
"""
Validate the qualification report for completeness and consistency.
"""

import re
from pathlib import Path
from typing import List, Tuple

def check_file_exists(filepath: Path) -> bool:
    """Check if file exists"""
    return filepath.exists()

def check_figures_exist(report_path: Path) -> List[Tuple[str, bool]]:
    """Check if all referenced figures exist"""
    with open(report_path, 'r') as f:
        content = f.read()
    
    # Find all image references
    image_pattern = r'!\[.*?\]\((.*?)\)'
    images = re.findall(image_pattern, content)
    
    results = []
    workspace = report_path.parent
    
    for img_path in images:
        full_path = workspace / img_path
        exists = full_path.exists()
        results.append((img_path, exists))
    
    return results

def check_placeholders(report_path: Path) -> List[Tuple[int, str]]:
    """Check for remaining placeholders like [TBD]"""
    placeholders = []
    
    with open(report_path, 'r') as f:
        lines = f.readlines()
    
    placeholder_patterns = [
        r'\[TBD\]',
        r'\[TODO\]',
        r'\[FILL\]',
        r'\[XXX\]',
        r'\[To be filled\]'
    ]
    
    for line_num, line in enumerate(lines, 1):
        for pattern in placeholder_patterns:
            if re.search(pattern, line, re.IGNORECASE):
                placeholders.append((line_num, line.strip()))
    
    return placeholders

def check_data_consistency(report_path: Path) -> List[str]:
    """Check for data consistency (e.g., n=200 mentioned consistently)"""
    issues = []
    
    with open(report_path, 'r') as f:
        content = f.read()
    
    # Check for n= mentions
    n_values = re.findall(r'n\s*=\s*(\d+)', content, re.IGNORECASE)
    unique_n = set(n_values)
    
    if len(unique_n) > 2:  # Allow n=200 and maybe n=37 (old reference)
        issues.append(f"⚠️  Multiple sample sizes mentioned: {unique_n}")
    
    # Check for consistent p-value formatting
    p_patterns = [
        (r'p\s*=\s*0\.014', 'H1'),
        (r'p\s*<\s*0\.0001', 'H3'),
        (r'p\s*=\s*0\.79', 'H2')
    ]
    
    for pattern, hyp in p_patterns:
        count = len(re.findall(pattern, content))
        if count == 0:
            issues.append(f"⚠️  {hyp} p-value not consistently formatted")
    
    return issues

def check_sections_complete(report_path: Path) -> List[str]:
    """Check if all major sections exist"""
    required_sections = [
        'ABSTRACT',
        'INTRODUCTION',
        'METHODS',
        'RESULTS',
        'DISCUSSION',
        'CONCLUSIONS',
        'REFERENCES'
    ]
    
    with open(report_path, 'r') as f:
        content = f.read().upper()
    
    missing = []
    for section in required_sections:
        if section not in content:
            missing.append(f"❌ Missing section: {section}")
    
    return missing

def main():
    workspace = Path(__file__).parent.parent
    report_path = workspace / "QUALIFICATION_REPORT_DRAFT.md"
    
    print("=" * 70)
    print("📋 QUALIFICATION REPORT VALIDATION")
    print("=" * 70)
    
    # 1. Check if report exists
    print("\n1️⃣  Checking report file...")
    if not report_path.exists():
        print(f"❌ Report not found: {report_path}")
        return
    print(f"✅ Report found: {report_path.name}")
    
    # 2. Check sections
    print("\n2️⃣  Checking required sections...")
    missing_sections = check_sections_complete(report_path)
    if missing_sections:
        for msg in missing_sections:
            print(msg)
    else:
        print("✅ All required sections present")
    
    # 3. Check figures
    print("\n3️⃣  Checking figure references...")
    figures = check_figures_exist(report_path)
    all_exist = True
    for fig_path, exists in figures:
        status = "✅" if exists else "❌"
        print(f"{status} {fig_path}")
        if not exists:
            all_exist = False
    
    if all_exist:
        print(f"✅ All {len(figures)} figures found")
    else:
        print(f"⚠️  Some figures missing")
    
    # 4. Check placeholders
    print("\n4️⃣  Checking for placeholders...")
    placeholders = check_placeholders(report_path)
    if placeholders:
        print(f"⚠️  Found {len(placeholders)} placeholder(s):")
        for line_num, line in placeholders[:5]:  # Show first 5
            print(f"   Line {line_num}: {line[:60]}...")
    else:
        print("✅ No placeholders found")
    
    # 5. Check data consistency
    print("\n5️⃣  Checking data consistency...")
    issues = check_data_consistency(report_path)
    if issues:
        for issue in issues:
            print(issue)
    else:
        print("✅ Data appears consistent")
    
    # 6. Summary
    print("\n" + "=" * 70)
    print("📊 VALIDATION SUMMARY")
    print("=" * 70)
    
    total_issues = len(missing_sections) + len(issues)
    missing_figs = sum(1 for _, exists in figures if not exists)
    
    if total_issues == 0 and missing_figs == 0 and len(placeholders) <= 2:
        print("✅ REPORT READY FOR REVIEW")
        print(f"   - Sections: Complete")
        print(f"   - Figures: {len(figures)} found")
        print(f"   - Placeholders: {len(placeholders)} (acceptable)")
        print(f"   - Data: Consistent")
    else:
        print("⚠️  REPORT NEEDS ATTENTION")
        if missing_sections:
            print(f"   - Missing sections: {len(missing_sections)}")
        if missing_figs:
            print(f"   - Missing figures: {missing_figs}")
        if placeholders:
            print(f"   - Placeholders: {len(placeholders)}")
        if issues:
            print(f"   - Data issues: {len(issues)}")
    
    print("=" * 70)


if __name__ == "__main__":
    main()

