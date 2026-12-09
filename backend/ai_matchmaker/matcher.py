import re
from matrimonial.models import UserProfile, Shortlist, ConnectionRequest

INTEREST_SYNONYMS = {
    'coffee': {'coffee', 'cafes', 'cafe', 'espresso', 'tea', 'chai', 'kaapi', 'brewing'},
    'travel': {'travel', 'mountain', 'mountains', 'trek', 'trekking', 'hiking', 'road', 'trip', 'trips', 'nature'},
    'music': {'music', 'indie', 'jazz', 'vinyl', 'guitar', 'singing', 'concerts', 'playlists'},
    'books': {'books', 'reading', 'literature', 'philosophy', 'poetry', 'writing', 'podcasts'},
    'cinema': {'cinema', 'art', 'movies', 'films', 'photography', 'design', 'museums'},
    'cooking': {'cooking', 'baking', 'food', 'culinary', 'ramen', 'pasta', 'markets'},
    'fitness': {'fitness', 'yoga', 'running', 'cycling', 'gym', 'wellness', 'mindful'},
    'tech': {'tech', 'startups', 'ai', 'coding', 'software', 'robotics', 'games', 'gaming'},
    'pets': {'pets', 'dogs', 'cats', 'animals', 'puppies'},
    'games': {'board', 'games', 'puzzles', 'crosswords', 'chess'},
    'volunteering': {'volunteering', 'community', 'sustainability', 'impact', 'charity'},
}

CLASS_LEVELS = {
    'Lower Class': 0,
    'Middle Class': 1,
    'Upper Class': 2,
}


def _tokenize(text_or_list):
    if isinstance(text_or_list, list):
        raw = ' '.join(str(x) for x in text_or_list)
    else:
        raw = str(text_or_list or '')
    tokens = set(re.findall(r'[a-z]+', raw.lower()))
    clusters = set()
    for cluster, words in INTEREST_SYNONYMS.items():
        if tokens & words:
            clusters.add(cluster)
    return tokens, clusters


def _interest_score(user_profile, candidate):
    u_tags = [t.lower() for t in (user_profile.interest_tags or [])]
    c_tags = [t.lower() for t in (candidate.interest_tags or [])]
    u_tokens, u_clusters = _tokenize((user_profile.interest_tags or []) + [user_profile.interests, user_profile.weekend_vibe])
    c_tokens, c_clusters = _tokenize((candidate.interest_tags or []) + [candidate.interests, candidate.weekend_vibe])

    shared_tags = [t for t in (candidate.interest_tags or []) if t.lower() in u_tags]
    shared_clusters = u_clusters & c_clusters

    if not u_clusters and not u_tokens:
        return 76, shared_tags, list(shared_clusters)

    cluster_union = u_clusters | c_clusters
    cluster_ratio = len(shared_clusters) / max(len(cluster_union), 1)
    tag_overlap = len(set(u_tags) & set(c_tags)) / max(min(len(u_tags), len(c_tags)), 1) if u_tags and c_tags else 0.0
    vibe_bonus = 10 if (
        user_profile.weekend_vibe
        and candidate.weekend_vibe
        and user_profile.weekend_vibe.lower() == candidate.weekend_vibe.lower()
    ) else 0

    raw = 52 + (cluster_ratio * 36) + (tag_overlap * 24) + vibe_bonus
    return max(58, min(99, round(raw))), shared_tags, list(shared_clusters)


def _mindset_score(user_profile, candidate):
    score = 62.0
    reasons = []

    u_comm = (user_profile.communication_style or '').lower()
    c_comm = (candidate.communication_style or '').lower()
    if u_comm and c_comm:
        if u_comm == c_comm:
            score += 14
            reasons.append('you handle disagreements in the exact same healthy way')
        elif ('calm' in u_comm and 'cool off' in c_comm) or ('cool off' in u_comm and 'calm' in c_comm):
            score += 10
            reasons.append('your conflict styles balance reflection with calm dialogue')
        elif 'humor' in u_comm or 'humor' in c_comm:
            score += 9
            reasons.append('gentle reassurance and warmth anchor how you communicate')
        else:
            score += 6

    u_soc = (user_profile.social_battery or '').lower()
    c_soc = (candidate.social_battery or '').lower()
    if u_soc and c_soc:
        if u_soc == c_soc:
            score += 9
        elif 'ambivert' in (u_soc, c_soc):
            score += 8
        else:
            score += 4

    u_love = (user_profile.love_language or '').lower()
    c_love = (candidate.love_language or '').lower()
    if u_love and c_love:
        if u_love == c_love:
            score += 9
            reasons.append(f'you both feel most loved through {candidate.love_language.lower()}')
        else:
            score += 5

    u_vals = {v.lower() for v in (user_profile.core_values or [])}
    c_vals = {v.lower() for v in (candidate.core_values or [])}
    shared_values = [v for v in (candidate.core_values or []) if v.lower() in u_vals]
    if u_vals and c_vals:
        val_ratio = len(u_vals & c_vals) / max(min(len(u_vals), len(c_vals)), 1)
        score += val_ratio * 12
    else:
        score += 5

    return max(60, min(99, round(score))), shared_values, reasons


def _family_class_score(user_profile, candidate):
    preferred = (user_profile.preferred_partner_family_class or '').strip()
    target_cls = preferred if preferred else (user_profile.family_class or '').strip()
    c_cls = (candidate.family_class or '').strip()

    if preferred == 'Any Family Class':
        return 92
    if not target_cls or not c_cls:
        return 75
    if target_cls == c_cls:
        return 98
    diff = abs(CLASS_LEVELS.get(target_cls, 1) - CLASS_LEVELS.get(c_cls, 1))
    if diff == 1:
        return 68
    return 42


def _partner_fit_score(user_profile, candidate):
    score = 68.0
    if candidate.age:
        if user_profile.preferred_age_min <= candidate.age <= user_profile.preferred_age_max:
            score += 16
        else:
            dist = min(
                abs(candidate.age - user_profile.preferred_age_min),
                abs(candidate.age - user_profile.preferred_age_max),
            )
            score += max(2, 14 - dist * 3)

    pref_tokens, _ = _tokenize(
        (user_profile.preferred_partner_qualities or [])
        + (user_profile.partner_top3_qualities or [])
        + [user_profile.partner_key_quality, user_profile.preferred_partner_notes]
    )
    cand_tokens, _ = _tokenize(
        (candidate.core_values or [])
        + (candidate.preferred_partner_qualities or [])
        + (candidate.partner_top3_qualities or [])
        + [candidate.bio, candidate.tagline, candidate.green_flag_note, candidate.mind_archetype, candidate.partner_key_quality]
    )
    if pref_tokens:
        overlap = len(pref_tokens & cand_tokens)
        score += min(15, overlap * 4.5)
    else:
        score += 10

    return max(60, min(98, round(score)))


def _lifestyle_score(user_profile, candidate):
    score = 72
    u_city = (user_profile.location or '').strip().lower()
    c_city = (candidate.location or '').strip().lower()
    if u_city and c_city:
        if u_city == c_city:
            score += 22
        elif 'open' in (candidate.relocation_openness or '').lower() or 'open' in (user_profile.relocation_openness or '').lower():
            score += 14
        else:
            score += 6
    else:
        score += 12

    if user_profile.life_pace and candidate.life_pace and user_profile.life_pace == candidate.life_pace:
        score += 6
    return min(98, score)


def _effective_seeking(profile):
    """Determine strict target gender; defaults Male->Female and Female->Male unless Everyone."""
    seeking = (profile.seeking_gender or '').strip()
    if seeking in ('Male', 'Female', 'Everyone'):
        return seeking
    if profile.gender == 'Male':
        return 'Female'
    if profile.gender == 'Female':
        return 'Male'
    return 'Everyone'


def _is_gender_compatible(user_profile, candidate):
    seeking = _effective_seeking(user_profile).lower()
    cand_gender = (candidate.gender or '').strip().lower()

    if seeking in ('male', 'female'):
        if cand_gender != seeking:
            return False

    cand_seeking = _effective_seeking(candidate).lower()
    user_gender = (user_profile.gender or '').strip().lower()
    if cand_seeking in ('male', 'female') and user_gender:
        if user_gender != cand_seeking:
            return False

    return True


def _build_brocai_note(user_profile, candidate, shared_tags, shared_values, mind_reasons):
    name = user_profile.display_name()
    c_name = candidate.display_name()
    parts = []
    if shared_tags:
        joined = ' & '.join(shared_tags[:2])
        parts.append(f'Both of you light up over {joined}')
    elif candidate.weekend_vibe:
        parts.append(f'{c_name} loves a "{candidate.weekend_vibe.lower()}" rhythm')

    preferred_cls = (user_profile.preferred_partner_family_class or user_profile.family_class or '').strip()
    if preferred_cls and candidate.family_class and preferred_cls == candidate.family_class:
        parts.append(f'they match your preferred {candidate.family_class.lower()} family background')

    u_rel = (user_profile.religion or '').strip().lower()
    c_rel = (candidate.religion or '').strip().lower()
    u_caste = (user_profile.caste or '').strip().lower()
    c_caste = (candidate.caste or '').strip().lower()
    if user_profile.prefer_caste and u_caste and c_caste and (u_caste == c_caste or u_caste in c_caste or c_caste in u_caste):
        parts.append(f'they match your {candidate.caste} caste preference')
    elif u_rel and c_rel and u_rel != 'prefer not to say' and (u_rel == c_rel or u_rel in c_rel or c_rel in u_rel):
        parts.append(f'you share the same {candidate.religion} faith background')

    if mind_reasons:
        parts.append(mind_reasons[0])
    elif shared_values:
        parts.append(f'you share core values around {", ".join(shared_values[:2]).lower()}')

    if not parts:
        return f'Hey {name}, {c_name} has a {candidate.mind_archetype or "thoughtful"} energy that pairs naturally with your outlook.'

    sentence = ', and '.join(parts)
    return f'{sentence[0].upper()}{sentence[1:]}.'


def _build_icebreakers(candidate, shared_tags, user_profile=None):
    starters = []
    if user_profile and user_profile.first_partner_place:
        starters.append(f'I told BrocAi my dream first trip together would be {user_profile.first_partner_place} — what would yours be?')
    if shared_tags:
        starters.append(f'I noticed we both love {shared_tags[0]} — what’s your favorite memory or go-to ritual around it?')
    if candidate.weekend_vibe:
        starters.append(f'Your "{candidate.weekend_vibe.lower()}" Sunday sounds ideal. What makes it a 10/10 weekend for you?')
    if candidate.green_flag_note:
        starters.append('BrocAi told me your green flag mindset — what’s a small gesture that always makes you feel truly heard?')
    return starters[:3]


def _priority_tier_and_badge(user_profile, candidate):
    """Prioritize caste first for users preferring caste; prioritize religion first for others."""
    u_rel = (user_profile.religion or '').strip().lower()
    c_rel = (candidate.religion or '').strip().lower()
    valid_rel = bool(
        u_rel
        and c_rel
        and 'prefer not' not in u_rel
        and 'prefer not' not in c_rel
    )
    same_religion = bool(valid_rel and (u_rel == c_rel or u_rel in c_rel or c_rel in u_rel))

    u_caste = (user_profile.caste or '').strip().lower()
    c_caste = (candidate.caste or '').strip().lower()
    same_caste = bool(u_caste and c_caste and (u_caste == c_caste or u_caste in c_caste or c_caste in u_caste))

    if user_profile.prefer_caste and u_caste:
        if same_caste and same_religion:
            return 3, 'Caste & Religion Match'
        if same_caste:
            return 2, 'Caste Priority'
        if same_religion:
            return 1, 'Same Religion'
        return 0, ''

    if same_religion:
        return 2, 'Religion Priority'
    return 0, ''


def compute_matches_for_profile(user_profile):
    """Compute ranked compatibility matches filtered by gender and sorted first by caste (if preferred) or religion."""
    candidates = UserProfile.objects.exclude(id=user_profile.id).filter(onboarding_completed=True)

    shortlisted_ids = set(
        Shortlist.objects.filter(user_profile=user_profile).values_list('target_profile_id', flat=True)
    )
    connections = {}
    for conn in ConnectionRequest.objects.filter(sender=user_profile) | ConnectionRequest.objects.filter(receiver=user_profile):
        other_id = conn.receiver_id if conn.sender_id == user_profile.id else conn.sender_id
        connections[other_id] = conn.id

    compatible = [c for c in candidates if _is_gender_compatible(user_profile, c)]

    results = []
    for cand in compatible:
        interest_sc, shared_tags, shared_clusters = _interest_score(user_profile, cand)
        mind_sc, shared_values, mind_reasons = _mindset_score(user_profile, cand)
        class_sc = _family_class_score(user_profile, cand)
        partner_sc = _partner_fit_score(user_profile, cand)
        lifestyle_sc = _lifestyle_score(user_profile, cand)

        overall = round(
            interest_sc * 0.30
            + mind_sc * 0.30
            + class_sc * 0.25
            + partner_sc * 0.10
            + lifestyle_sc * 0.05
        )
        overall = max(56, min(98, overall))
        priority_tier, priority_badge = _priority_tier_and_badge(user_profile, cand)

        results.append({
            'profile': cand,
            'compatibility_score': overall,
            'priority_tier': priority_tier,
            'priority_badge': priority_badge,
            'breakdown': {
                'interests': interest_sc,
                'mindset': mind_sc,
                'family_class': class_sc,
                'partner_fit': partner_sc,
                'lifestyle': lifestyle_sc,
            },
            'shared_interests': shared_tags if shared_tags else [c.title() for c in shared_clusters[:3]],
            'shared_values': shared_values,
            'brocai_note': _build_brocai_note(user_profile, cand, shared_tags, shared_values, mind_reasons),
            'icebreakers': _build_icebreakers(cand, shared_tags, user_profile),
            'is_shortlisted': cand.id in shortlisted_ids,
            'connection_id': connections.get(cand.id),
        })

    results.sort(key=lambda x: (x['priority_tier'], x['compatibility_score']), reverse=True)
    return results
