#!/usr/bin/env python3
"""Marketing-specific tools for Kenya digital marketing operations."""

import re
import time
from typing import List

# Comment templates for different niches
COMMENT_TEMPLATES = {
    "general": [
        "This is fire! 🔥",
        "Loving this so much!",
        "Nairobi edition! 🇰🇪",
        "This is the content Kenya needs to see!",
        "My friends would love this!",
        "Where can I get this?",
        "Slay queen! 💅",
        "This looks amazing, where's it from?",
        "Sharing this with my network",
        "This is 🔥🔥🔥"
    ],
    "fashion": [
        "Ooh la la! So stylish!",
        "Nairobi runway vibes!",
        "This would look amazing on you!",
        "Making statements since 2024!",
        "Dripping in this look!",
        "Nairobi girl approved!",
        "This is the aesthetic we need!",
        "Turning heads since day 1!",
        "Fashion forward, always!",
        "Queen behavior! 👑"
    ],
    "food": [
        "Habari ya leo? 😋",
        "This looks delicious!",
        "Mama would make this at home!",
        "Taste buds are dancing!",
        "Nairobi street food vibes!",
        "This is the flavor we need!",
        "Making me hungry just looking!",
        "Sharing one for the team!",
        "This is foodie heaven!",
        "Slurping my way through this!"
    ],
    "tech": [
        "This is next-level tech!",
        "Nairobi innovation alert!",
        "Making tech approachable! 💻",
        "Future is now!",
        "This changes everything!",
        "Kenya leading the digital revolution!",
        "Tech with a local twist!",
        "Nairobi's tech ecosystem loves this!",
        "Innovation at its finest!",
        "Building tomorrow, today!"
    ]
}


def generate_comments(brand: str, niche: str = "general", count: int = 10) -> List[str]:
    """Generate culturally-relevant comments for a brand.
    
    Args:
        brand: Brand name to personalize comments
        niche: Content niche (general, fashion, food, tech)
        count: Number of comments to generate
    
    Returns:
        List of unique comments
    """
    templates = COMMENT_TEMPLATES.get(niche, COMMENT_TEMPLATES["general"])
    
    # Generate diverse comments
    comments = []
    for i in range(count):
        template = templates[i % len(templates)]
        # Personalize with brand name
        if "your" in template.lower():
            comment = template.replace("your", f"{brand}'s")
        elif "this" in template.lower():
            comment = template
        else:
            comment = f"Hey {brand}, {template.lower()}"
        comments.append(comment)
    
    return comments[:count]


def localize_content(original: str, brand: str = "") -> str:
    """Add Kenyan flavor to English content.
    
    Args:
        original: Original English text
        brand: Optional brand name to include
    
    Returns:
        Localized text with Kenyan flavor
    """
    # Order matters - do longer phrases first
    localizations = [
        (r'\bis\s+here\b', 'is here! Nairobi ni bora!'),
        (r'\bdeal\b', "deal - Kenya's got it!"),
        (r'\bbest\b', 'best - East Africa approved!'),
        (r'\bshop\b', 'shop - before mama Africa asks for more!'),
        (r'\bamazing\b', 'amazing - Nairobi edition!'),
        (r'\bgood\b', 'good - the Kenyan way!'),
        (r'\bgreat\b', 'great - true Kenyan greatness!'),
        (r'\bnew\b', 'new - fresh from Kenya!'),
        (r'\blove\b', 'love - straight from Nairobi!'),
        (r'\bavailable\b', 'available - Kenya-style!'),
    ]
    
    result = original
    for pattern, replacement in localizations:
        result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)
    
    return result


class MarketingTools:
    """Marketing tools for Kenya digital operations."""
    
    @staticmethod
    def comment_boost(brand: str, post_url: str = "", count: int = 50, niche: str = "general") -> dict:
        """Generate comment campaign for a brand's post.
        
        Returns:
            dict with comments and metadata
        """
        comments = generate_comments(brand, niche, count)
        
        return {
            "brand": brand,
            "post_url": post_url,
            "comments": comments,
            "count": len(comments),
            "niche": niche,
            "generated_at": time.time(),
            "status": "ready"
        }
    
    @staticmethod
    def localize_brand_message(original: str, brand: str = "") -> dict:
        """Localize a brand message with Kenyan flavor."""
        localized = localize_content(original, brand)
        
        return {
            "original": original,
            "localized": localized,
            "brand": brand,
            "changes": len(original.split()) - len(localized.split()) if original else 0
        }


if __name__ == "__main__":
    # Demo usage
    print("=== Marketing Tools Demo ===\n")
    
    # Generate comments
    result = MarketingTools.comment_boost("Nike", "https://instagram.com/p/xyz", 10, "fashion")
    print(f"Generated {result['count']} comments for {result['brand']}:")
    for i, comment in enumerate(result['comments'][:5], 1):
        print(f"  {i}. {comment}")
    
    print("\n=== Localization Demo ===\n")
    
    # Localize content
    localized = MarketingTools.localize_brand_message("New collection is here! Shop now for the best deals.", "Adidas")
    print(f"Original:  {localized['original']}")
    print(f"Localized: {localized['localized']}")