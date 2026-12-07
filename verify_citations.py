#!/usr/bin/env python3
"""Verify all citations in main.tex exist in references.bib"""

import re
from pathlib import Path

# Extract all citations from main.tex
main_tex = Path("paper/main.tex").read_text()
citations = set()
for match in re.finditer(r'\\cite\{([^}]+)\}', main_tex):
    for cite in match.group(1).split(','):
        citations.add(cite.strip())

# Extract all BibTeX keys from references.bib
refs_bib = Path("paper/references.bib").read_text()
bibtex_keys = set()
for match in re.finditer(r'@\w+\{([^,]+),', refs_bib):
    bibtex_keys.add(match.group(1).strip())

# Check for missing citations
missing = citations - bibtex_keys
present = citations & bibtex_keys

print(f"📊 Citation Verification Report")
print(f"=" * 60)
print(f"Total citations in main.tex: {len(citations)}")
print(f"Total entries in references.bib: {len(bibtex_keys)}")
print(f"Citations found in bibliography: {len(present)} ✓")
print(f"Missing citations: {len(missing)}")

if missing:
    print(f"\n⚠️  MISSING CITATIONS:")
    for cite in sorted(missing):
        print(f"  - {cite}")
    exit(1)
else:
    print(f"\n✅ All citations verified successfully!")
    print(f"\nMost recent additions (from Phase 1):")
    phase1_cites = ['agha1986actors', 'hewitt1973universal', 'hohpe2003enterprise', 
                    'martin2003agile', 'michelson2006event', 'newman2015building', 
                    'nygard2018release', 'zhou2026fragmentation']
    for cite in phase1_cites:
        status = "✓" if cite in bibtex_keys else "✗"
        print(f"  {status} {cite}")
