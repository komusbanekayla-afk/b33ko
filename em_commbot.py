#!/usr/bin/env python3
"""
KENYA EMERGENCY COMMENT BOT v1.0
All-inclusive bot for $5-15 digital marketing services
Run: python3 em_commbot.py --help
"""

import argparse
import json
import os
import time
from datetime import datetime
from typing import List

# ============================================================
# COMMENT LIBRARIES
# ============================================================

GENERAL_COMMENTS = [
    "This is 🔥!",
    "Nairobi edition! 🇰🇪",
    "Loving this so much!",
    "This makes me happy 🥳",
    "Where can I get this?",
    "Sharing with my network",
    "This is fire! 🔥🔥🔥",
    "Perfect for my feed!",
    "My friends would love this!",
    "This hits different",
    "Yes queen! 💅",
    "This is the vibes!",
    "Making my scroll amazing!",
    "This deserves more love",
    "Nairobi girl approved!",
    "Good energy only ✨",
    "This is culture! 🇳🇬✨🇰🇪",
    "Yasss! So good!",
    "This is what I'm talking about",
    "Adding this to my faves"
]

FASHION_COMMENTS = [
    "Ooh la la! So stylish!",
    "Nairobi runway vibes!",
    "This would look amazing!",
    "Making statements!",
    "Dripping in this look!",
    "Nairobi girl approved!",
    "This is the aesthetic!",
    "Turning heads!",
    "Fashion forward!",
    "Queen behavior! 👑",
    "Slay! 💅",
    "This is couture!",
    "Kenya style alert!",
    "Making me book an appointment!",
    "This is a mood!"
]

FOOD_COMMENTS = [
    "Habari ya leo? 😋",
    "This looks delicious!",
    "Mama would make this at home!",
    "Taste buds are dancing!",
    "Nairobi street food vibes!",
    "This is flavor we need!",
    "Making me hungry!",
    "Sharing one for the team!",
    "This is foodie heaven!",
    "Slurping my way through this!",
    "Mama Africa would approve!",
    "This is home cooked love!",
    "Kila mtu anapenda!",
    "This is the taste of joy!",
    "Hapa ni chakula mzuri!"
]

TECH_COMMENTS = [
    "This is next-level tech!",
    "Nairobi innovation alert!",
    "Making tech approachable! 💻",
    "Future is now!",
    "This changes everything!",
    "Kenya leading the digital revolution!",
    "Tech with a local twist!",
    "Nairobi's tech ecosystem loves this!",
    "Innovation at its finest!",
    "Building tomorrow, today!",
    "This is game-changing!",
    "Smart Kenya is growing!",
    "Digital hustle in the building!",
    "Made in Africa, loved worldwide!",
    "Local minds, global impact!"
]

BEAUTY_COMMENTS = [
    "Glow up achieved!",
    "Nairobi beauty standard!",
    "Skin goals!",
    "This glow lives here!",
    "Natural beauty queen!",
    "Kenya's got the look!",
    "Radiance level 100!",
    "This makes me shine!",
    "Beauty is local too!",
    "Slay queen! 💅",
    "This is confidence!",
    "My face is tired but I'm glowing!",
    "Nairobi nights beauty!",
    "This is the look!",
    "Gorgeously Kenyan!"
]

# ============================================================
# MAIN BOT CLASS
# ============================================================

class CommentBot:
    """All-inclusive Kenya digital marketing comment bot."""
    
    def __init__(self, output_file: str = None):
        self.output_file = output_file or f"comments_{int(time.time())}.json"
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        self.templates = {
            "general": GENERAL_COMMENTS,
            "fashion": FASHION_COMMENTS,
            "food": FOOD_COMMENTS,
            "tech": TECH_COMMENTS,
            "beauty": BEAUTY_COMMENTS
        }
    
    def generate_comments(self, brand: str, niche: str = "general", 
                          count: int = 50, prefix: str = "") -> List[str]:
        """Generate culturally-relevant comments for a brand."""
        
        if niche not in self.templates:
            niche = "general"
        
        pool = self.templates[niche]
        
        # Generate comments with rotation
        comments = []
        for i in range(count):
            template = pool[i % len(pool)]
            
            # Personalize
            if not prefix:
                if template.startswith("This") or template.startswith("This is"):
                    comment = template
                else:
                    comment = f"Hey {brand}, {template}"
            else:
                if template.startswith("This") or template.startswith("This is"):
                    comment = f"{template}"
                else:
                    comment = f"Hey {brand}, {template}"
            
            comments.append(f"{comment}")
        
        return comments[:count]
    
    def generate_gig_template(self, service: str) -> str:
        """Generate Fiverr/Upwork gig template."""
        
        gigs = {
            "comment_boost": f"""TITLE: Boost Instagram Comments - Kenyan Perspective ($15)

DESCRIPTION:
I'm a Kenyan digital marketer offering comment campaigns that boost engagement.

What I do:
• Add 50 culturally-relevant English comments per $15
• Comments like: "This is fire! 🔥", "Nairobi ni bora!", "Where can I get this?"
• Perfect for foreign brands targeting global English-speaking audiences

Package:
- 50 comments per $15
- 24-hour delivery  
- 100% relevance

Why hire me?
- I understand English-speaking markets from Nairobi
- I've lived this hustle for 17 days until bankruptcy (serious motivation!)
- Fast, friendly, and reliable

DM me on Instagram @yourhandle or email youremail@email.com
""",
            "localize": f"""TITLE: Localize Brand Content - Kenyan Perspective ($15)

DESCRIPTION:
Take your English content and make it resonate with Kenyan/global audiences.

What I do:
• Add local flavor to captions: "This is so bae!" or "Habari ya leo?"
• Create comments like: "Mama would buy this", "Nairobi edition!"
• Perfect for fashion, beauty, food, tech brands

Package:
- 30 localized comments + caption tweaks for $15
- 24-hour delivery
- 5 changes included

Why hire me?
- I know what makes content pop in East Africa
- English with local flavor = higher engagement
- Fast turnaround

DM me or email youremail@email.com
""",
            "ad_test": f"""TITLE: Run & Test Facebook/Instagram Ads ($20)

DESCRIPTION:
Need to test ads but don't have budget? I run $5 FB/IG ads for you.

What I do:
• Run $5 ad spend on your behalf
• Test 3 different audiences
• Report back with results
• You keep the profit margin ($15)

Package:
- $5 ad spend + my service fee = $20
- 3 audience tests
- Results report within 24 hours

Why hire me?
- I understand social media from Nairobi
- Low budget, high impact
- Data-driven approach

Contact me to get started!
"""
        }
        
        return gigs.get(service, gigs["comment_boost"])
    
    def generate_dm_template(self, brand: str = "[Brand Name]", 
                             product: str = "[recent post]") -> str:
        """Generate DM outreach template."""
        return f"""Hi {brand}!

I noticed your {product}. I'm a digital marketer in Kenya who helps foreign brands boost engagement through culturally-relevant comment campaigns.

For $15, I can add 50 comments like "This is fire! 🔥" or "Nairobi edition!" that drive engagement and make your brand pop.

Would you like to try this service? I can start today.

Best,
[Your Name]
"""
    
    def save_campaign(self, brand: str, comments: List[str], 
                      post_url: str = "", niche: str = "general") -> dict:
        """Save a campaign to file."""
        
        campaign = {
            "session_id": self.session_id,
            "brand": brand,
            "post_url": post_url,
            "niche": niche,
            "generated_at": datetime.now().isoformat(),
            "comment_count": len(comments),
            "comments": comments,
            "price": "$15",
            "status": "ready_to_send"
        }
        
        # Append to file
        all_campaigns = []
        if os.path.exists(self.output_file):
            try:
                with open(self.output_file, 'r') as f:
                    all_campaigns = json.load(f)
            except:
                all_campaigns = []
        
        all_campaigns.append(campaign)
        
        with open(self.output_file, 'w') as f:
            json.dump(all_campaigns, f, indent=2)
        
        return campaign


# ============================================================
# CLI INTERFACE
# ============================================================

def main():
    parser = argparse.ArgumentParser(
        description="KENYA EMERGENCY COMMENT BOT",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s comments --brand Nike --niche fashion --count 50
  %(prog)s gig --service comment_boost
  %(prog)s dm --brand Nike
  %(prog)s campaign --brand Nike --post-url "https://..." --save
""")
    
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # Comments command
    comment_parser = subparsers.add_parser("comments", help="Generate comments")
    comment_parser.add_argument("--brand", required=True, help="Brand name")
    comment_parser.add_argument("--niche", default="general", 
                                choices=["general", "fashion", "food", "tech", "beauty"],
                                help="Content niche")
    comment_parser.add_argument("--count", type=int, default=50, help="Number of comments")
    comment_parser.add_argument("--post-url", help="Post URL to save with campaign")
    comment_parser.add_argument("--save", action="store_true", help="Save to file")
    
    # Gig command
    gig_parser = subparsers.add_parser("gig", help="Generate gig template")
    gig_parser.add_argument("--service", default="comment_boost",
                            choices=["comment_boost", "localize", "ad_test"],
                            help="Service type")
    gig_parser.add_argument("--output", help="Output file path")
    
    # DM command
    dm_parser = subparsers.add_parser("dm", help="Generate DM template")
    dm_parser.add_argument("--brand", default="[Brand Name]", help="Brand name")
    dm_parser.add_argument("--product", default="[recent post]", help="Product/post reference")
    
    # Campaign command
    campaign_parser = subparsers.add_parser("campaign", help="Generate and save campaign")
    campaign_parser.add_argument("--brand", required=True, help="Brand name")
    campaign_parser.add_argument("--post-url", help="Post URL")
    campaign_parser.add_argument("--niche", default="general",
                                choices=["general", "fashion", "food", "tech", "beauty"],
                                help="Content niche")
    campaign_parser.add_argument("--count", type=int, default=50, help="Number of comments")
    
    args = parser.parse_args()
    
    bot = CommentBot()
    
    if args.command == "comments":
        comments = bot.generate_comments(args.brand, args.niche, args.count)
        print(f"\n=== {args.count} Comments for {args.brand} ({args.niche}) ===\n")
        for i, comment in enumerate(comments, 1):
            print(f"{i:2}. {comment}")
        
        if args.save:
            campaign = bot.save_campaign(args.brand, comments, args.post_url or "", args.niche)
            print(f"\n[SAVED] Campaign saved to {bot.output_file}")
    
    elif args.command == "gig":
        gig = bot.generate_gig_template(args.service)
        if args.output:
            with open(args.output, 'w') as f:
                f.write(gig)
            print(f"Gig saved to {args.output}")
        else:
            print(f"\n{gig}")
    
    elif args.command == "dm":
        dm = bot.generate_dm_template(args.brand, args.product)
        print(f"\n{dm}")
    
    elif args.command == "campaign":
        comments = bot.generate_comments(args.brand, args.niche, args.count)
        campaign = bot.save_campaign(args.brand, comments, args.post_url or "", args.niche)
        print(f"Campaign saved to {bot.output_file}")
        print(f"Brand: {campaign['brand']}")
        print(f"Comments: {campaign['comment_count']}")
        print(f"Status: {campaign['status']}")
        print(f"\nFirst 5 comments:")
        for i, c in enumerate(comments[:5], 1):
            print(f"  {i}. {c}")
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()