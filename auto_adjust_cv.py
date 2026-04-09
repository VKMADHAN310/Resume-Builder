#!/usr/bin/env python3
"""
Auto-adjust RenderCV spacing to fill exactly one page.
Preserves page margins, adjusts content spacing only.

Usage:
    python3 auto_adjust_cv.py Madhan_Vemana_Karunakar_CV.yaml
"""

import subprocess
import sys
import re
import shutil
from pathlib import Path


def get_page_count(pdf_path: str) -> int:
    result = subprocess.run(["pdfinfo", pdf_path], capture_output=True, text=True)
    for line in result.stdout.split("\n"):
        if line.startswith("Pages:"):
            return int(line.split(":")[1].strip())
    return -1


def render_cv(yaml_path: str) -> bool:
    result = subprocess.run(
        ["rendercv", "render", yaml_path],
        capture_output=True, text=True,
        cwd=Path(yaml_path).parent
    )
    return result.returncode == 0


def scale_spacing_value(line: str, factor: float, field_name: str = "") -> str:
    """Scale spacing value in a YAML line.
    
    For leading, we use a smaller minimum and scale factor to ensure
    lines within bullet points have tighter spacing than between bullets.
    """
    # Match patterns like "leading: 0.5em" or "vertical_space_above: 0.3cm"
    pattern = r'^(\s+\w+:\s*)([\d.]+)(cm|em)(\s*)$'
    match = re.match(pattern, line)
    if match:
        prefix = match.group(1)
        value = float(match.group(2))
        unit = match.group(3)
        suffix = match.group(4)
        
        new_value = round(value * factor, 3)
        
        # Special handling for leading vs vertical_space_between_highlights
        # Leading (line spacing within text) should be smaller than bullet spacing
        if 'leading' in prefix:
            if unit == 'em':
                # Leading minimum: keep tight at 0.3em minimum
                new_value = max(new_value, 0.3)
                # Cap leading to prevent it from getting too large
                new_value = min(new_value, 0.4)
            elif unit == 'cm':
                new_value = max(new_value, 0.04)
                new_value = min(new_value, 0.06)
        elif 'vertical_space_between_highlights' in prefix:
            # Bullet spacing should have a higher minimum than leading
            if unit == 'em':
                new_value = max(new_value, 0.35)
            elif unit == 'cm':
                new_value = max(new_value, 0.06)
        else:
            # Other spacing fields
            if unit == 'em':
                new_value = max(new_value, 0.35)
            elif unit == 'cm':
                new_value = max(new_value, 0.05)
        
        return f"{prefix}{new_value}{unit}{suffix}"
    return line


def adjust_content_spacing(yaml_content: str, factor: float) -> str:
    """Adjust content spacing, preserve page margins."""
    
    # Fields to adjust (content spacing)
    content_fields = [
        'leading',
        'vertical_space_between_name_and_connections',
        'vertical_space_between_connections_and_first_section',
        'vertical_space_above',
        'vertical_space_below',
        'vertical_space_between_entries',
        'vertical_space_between_highlights',
    ]
    
    # Fields to NEVER adjust (page margins under page: section)
    page_margin_field_names = ['top_margin', 'bottom_margin', 'left_margin', 'right_margin']
    
    lines = yaml_content.split('\n')
    result = []
    in_page_section = False
    in_highlights_section = False
    
    for line in lines:
        stripped = line.strip()
        
        # Track sections
        if stripped == 'page:':
            in_page_section = True
            in_highlights_section = False
        elif stripped == 'highlights:':
            in_highlights_section = True
            in_page_section = False
        elif re.match(r'\w+:\s*$', stripped) and ':' in stripped:
            # New section starts
            in_page_section = False
            in_highlights_section = False
        
        # Check if this is a page margin (don't modify)
        is_page_margin = in_page_section and any(f'{m}:' in stripped for m in page_margin_field_names)
        
        # Check if this is a content spacing field
        is_content_spacing = any(f'{f}:' in stripped for f in content_fields)
        
        # Also allow top_margin in highlights section
        is_highlights_top_margin = in_highlights_section and 'top_margin:' in stripped
        
        if (is_content_spacing or is_highlights_top_margin) and not is_page_margin:
            line = scale_spacing_value(line, factor)
        
        result.append(line)
    
    return '\n'.join(result)


def get_pdf_path(yaml_path: str) -> str:
    """Get the PDF output path based on cv.name in the YAML."""
    yaml_file = Path(yaml_path)
    
    # RenderCV names output based on cv.name, not filename
    # Extract name from YAML
    with open(yaml_path, 'r') as f:
        content = f.read()
    
    # Find cv.name value
    import re
    match = re.search(r'^\s*name:\s*(.+)$', content, re.MULTILINE)
    if match:
        name = match.group(1).strip().strip('"').strip("'")
        # Convert "First Last" to "First_Last_CV"
        name_parts = name.replace(' ', '_')
        pdf_name = f"{name_parts}_CV.pdf"
    else:
        # Fallback to filename-based
        pdf_name = f"{yaml_file.stem}.pdf"
    
    return str(yaml_file.parent / "rendercv_output" / pdf_name)


def auto_adjust(yaml_path: str, target_pages: int = 1):
    print(f"🔧 Auto-adjusting {yaml_path} to fit {target_pages} page...")
    
    backup_path = yaml_path + ".backup"
    shutil.copy(yaml_path, backup_path)
    print(f"📁 Backup: {backup_path}")
    
    with open(backup_path, 'r') as f:
        original = f.read()
    
    pdf_path = get_pdf_path(yaml_path)
    
    print("\n📄 Initial render...")
    if not render_cv(yaml_path):
        print("❌ Render failed!")
        return False
    
    pages = get_page_count(pdf_path)
    print(f"   Pages: {pages}")
    
    if pages == target_pages:
        low, high = 1.0, 1.2
    elif pages > target_pages:
        low, high = 0.3, 1.0
    else:
        low, high = 1.0, 1.5
    
    best = 1.0
    best_content = original
    
    for i in range(15):
        factor = (low + high) / 2
        print(f"\n🔄 Iter {i+1}: factor {factor:.3f}")
        
        adjusted = adjust_content_spacing(original, factor)
        with open(yaml_path, 'w') as f:
            f.write(adjusted)
        
        if not render_cv(yaml_path):
            print("   ❌ Failed")
            if pages > target_pages:
                low = factor
            else:
                high = factor
            continue
        
        pages = get_page_count(pdf_path)
        print(f"   📊 Pages: {pages}")
        
        if pages == target_pages:
            best = factor
            best_content = adjusted
            low = factor
        elif pages > target_pages:
            high = factor
        else:
            low = factor
        
        if high - low < 0.02:
            break
    
    with open(yaml_path, 'w') as f:
        f.write(best_content)
    render_cv(yaml_path)
    
    final = get_page_count(pdf_path)
    print(f"\n{'✅' if final == target_pages else '⚠️'} Done! Pages: {final}")
    return final == target_pages


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 auto_adjust_cv.py <yaml_file>")
        sys.exit(1)
    
    if not Path(sys.argv[1]).exists():
        print(f"Error: {sys.argv[1]} not found")
        sys.exit(1)
    
    success = auto_adjust(sys.argv[1])
    sys.exit(0 if success else 1)
