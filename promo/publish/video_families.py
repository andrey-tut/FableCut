"""Which finished videos are versions or parts of each other (owner 01.01.2027: «вести облік, щоб не повторюватись на
кожному ресурсі»). A platform that already has one of them must not get the other: xpost.py refuses it, video_ledger.py
shows it. Topic neighbours (same subject, different video) are only shown, never blocked.
"""
REPLACES = {            # new version → the versions it replaces (the old one is never published again)
    "53-ad-ukrbiz": ["34-ukrbiz"],
    "52-ad-together": ["47-ad-people"],
    "20-app-gif-v2": ["20-app-gif"],
}
COMBOS = {              # New Year combo reels (owner posted them in groups himself) → the reels whose clips they reuse
    "54-ad-work-home": ["43-ad-jobs", "44-ad-housing"],
    "55-ad-fly-events": ["42-ad-flights", "51-ad-events"],
    "56-ad-firms-deals": ["53-ad-ukrbiz", "15-deals"],
}
TOPICS = {              # shown in the record only
    "jobs without Danish": ["01-jobs", "43-ad-jobs", "41-ad-general"],
    "bus home": ["03-travel", "25-bus", "48-ad-bus"],
    "flights": ["26-flights", "42-ad-flights"],
    "free Danish": ["21-danish", "45-ad-danish"],
    "statistics": ["35-stats", "46-ad-stats"],
    "events": ["02-weekend", "51-ad-events", "52-ad-together"],
    "games": ["04-games", "09-evening", "18-games"],
    "IGU": ["11-igu", "16-igu-pay"],
    "law changes": ["19-jan2027", "49-ad-jan2027", "50-ad-dates"],
}


def related(reel):
    """Reels that count as the same video for the no-repeat rule (direct links only, not transitive)."""
    out = set(REPLACES.get(reel, [])) | set(COMBOS.get(reel, []))
    out |= {k for k, v in {**REPLACES, **COMBOS}.items() if reel in v}
    out.discard(reel)
    return sorted(out)


def replaced_by(reel):
    return [k for k, v in REPLACES.items() if reel in v]
