#!/usr/bin/env python3
"""
Theme Configuration for B33KO Mobile App
Official B33KO brand colors from b33ko-theme.css
"""

# Official B33KO Color Palette
B33KO_THEME = {
    # Core brand colors
    'black': '#050505',       # Deep black for top bar
    'ink': '#111111',         # Primary text
    
    # Honey/Gold palette
    'honey': '#ffca05',       # Primary gold/yellow
    'honey_deep': '#f2a900',  # Deeper gold
    'honey_soft': '#fff0a6',  # Soft gold highlight
    
    # Neutrals
    'white': '#fffefa',       # Off-white
    'cream': '#fffaf0',       # Background
    'muted': '#6d6a62',       # Muted gray
    'border': '#eee6d5',      # Border
    
    # Pastel tool tiles from dashboard
    'mint': '#baf2d2',
    'blue': '#b9dcf7',
    'lilac': '#e4c9f7',
    'green': '#bdebd1',
    'purple': '#d8b6f2',
    'yellow': '#ffe36a',
}

def get_css_variables():
    """Generate CSS variables for the theme"""
    colors = B33KO_THEME
    return f"""
:root {{
  --b33ko-black: {colors['black']};
  --b33ko-ink: {colors['ink']};
  --b33ko-honey: {colors['honey']};
  --b33ko-honey-deep: {colors['honey_deep']};
  --b33ko-honey-soft: {colors['honey_soft']};
  --b33ko-white: {colors['white']};
  --b33ko-cream: {colors['cream']};
  --b33ko-muted: {colors['muted']};
  --b33ko-border: {colors['border']};
  
  /* Pastel tool colors */
  --b33ko-mint: {colors['mint']};
  --b33ko-blue: {colors['blue']};
  --b33ko-lilac: {colors['lilac']};
  --b33ko-green: {colors['green']};
  --b33ko-purple: {colors['purple']};
  --b33ko-yellow: {colors['yellow']};
  
  /* Status colors */
  --b33ko-success: #10B981;
  --b33ko-warning: #F59E0B;
  --b33ko-error: #EF4444;
  --b33ko-info: #3B82F6;
  
  /* Typography */
  --font-family: system-ui, sans-serif;
  --font-size-base: 16px;
  --font-weight-regular: 400;
  --font-weight-bold: 600;
}}
"""

def save_to_file(path: str = None):
    """Save CSS to file"""
    path = path or '/home/suts/b33ko-hark/web-engineering/b33ko-mobile-skill/src/styles/theme.css'
    with open(path, 'w') as f:
        f.write(get_css_variables())
    print(f"Theme saved to {path}")

if __name__ == "__main__":
    print("B33KO Theme Configuration")
    print("=" * 50)
    for key, value in B33KO_THEME.items():
        print(f"{key}: {value}")
    print("\nCSS Variables:")
    print(get_css_variables())