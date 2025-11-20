"""
File I/O utilities for SEO Unification Engine
"""
import json
import csv
from pathlib import Path
from typing import Dict, List, Any

def save_json(path: Path, data: Dict[str, Any], indent: int = 2):
    """Save data as JSON file"""
    path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=indent, ensure_ascii=False)

def load_json(path: Path) -> Dict[str, Any]:
    """Load JSON file"""
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_csv(path: Path, rows: List[Dict[str, Any]], fieldnames: List[str] = None):
    """Save data as CSV file"""
    if not rows:
        return
    
    path.parent.mkdir(parents=True, exist_ok=True)
    
    if fieldnames is None:
        fieldnames = list(rows[0].keys())
    
    with open(path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

def load_csv(path: Path) -> List[Dict[str, Any]]:
    """Load CSV file"""
    with open(path, 'r', encoding='utf-8') as f:
        return list(csv.DictReader(f))

def save_text(path: Path, text: str):
    """Save text file"""
    path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)

def load_text(path: Path) -> str:
    """Load text file"""
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()

def load_domains(path: Path) -> List[str]:
    """Load domains from text file (one per line, strip comments)"""
    if not path.exists():
        return []
    
    domains = []
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            # Skip empty lines and comments
            if line and not line.startswith('#'):
                # Remove inline comments
                domain = line.split('#')[0].strip()
                if domain:
                    domains.append(domain)
    
    return domains
