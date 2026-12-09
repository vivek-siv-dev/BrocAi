import re

STEP_ORDER = [
    'name',
    'gender_seeking',
    'age_city',
    'height',
    'weight',
    'skin_color',
    'religion',
    'prefer_caste',
    'caste',
    'qualification_work',
    'family_members',
    'parents_jobs',
    'family_class',
    'preferred_partner_family_class',
    'interests',
    'favorite_movie',
    'favorite_color',
    'weekend_vibe',
    'loved_most',
    'first_partner_place',
    'mind_conflict',
    'mind_social',
    'mind_love_language',
    'mind_values',
    'mind_green_flag',
    'partner_key_quality',
    'partner_top3_qualities',
    'completed',
]

INTEREST_CHIPS = [
    'Coffee & Cafes',
    'Mountain Travel',
    'Indie Music',
    'Books & Philosophy',
    'Cinema & Art',
    'Cooking',
    'Fitness & Yoga',
    'Tech & Startups',
    'Photography',
    'Pets',
    'Board Games',
    'Volunteering',
]

ML_INTEREST_MAP = {
    'കോഫിയും കഫേകളും': 'Coffee & Cafes',
    'മലയാത്രയും ട്രാവലും': 'Mountain Travel',
    'സംഗീതവും പാട്ടുകളും': 'Indie Music',
    'വായനയും ചിന്തകളും': 'Books & Philosophy',
    'സിനിമയും കലയും': 'Cinema & Art',
    'പാചകം': 'Cooking',
    'ഫിറ്റ്നസും യോഗയും': 'Fitness & Yoga',
    'ടെക്കും സ്റ്റാർട്ടപ്പുകളും': 'Tech & Startups',
    'ഫോട്ടോഗ്രാഫി': 'Photography',
    'പെറ്റ്സ് (നായ്ക്കൾ/പൂച്ചകൾ)': 'Pets',
    'ബോർഡ് ഗെയിമുകൾ': 'Board Games',
    'സാമൂഹ്യ സേവനം': 'Volunteering',
}

COLOR_CHIPS = [
    'Royal Plum',
    'Ocean Blue',
    'Emerald Green',
    'Warm Ivory',
    'Sunset Rose',
    'Midnight Black',
    'Golden Yellow',
]

ML_COLOR_MAP = {
    'വയലറ്റ് / പ്ലം': 'Royal Plum',
    'നീല (Ocean Blue)': 'Ocean Blue',
    'പച്ച (Emerald Green)': 'Emerald Green',
    'വെള്ള / ഐവറി': 'Warm Ivory',
    'റോസ് ഗോൾഡ്': 'Sunset Rose',
    'കറുപ്പ് (Midnight Black)': 'Midnight Black',
    'മഞ്ഞ / ഗോൾഡൻ': 'Golden Yellow',
}

LOVED_MOST_CHIPS = [
    'My Mom',
    'My Dad',
    'My Parents',
    'My Sibling',
    'My Best Friend',
    'My Grandparents',
]

ML_LOVED_MOST_MAP = {
    'അമ്മ': 'My Mom',
    'അച്ഛൻ': 'My Dad',
    'മാതാപിതാക്കൾ': 'My Parents',
    'സഹോദരൻ / സഹോദരി': 'My Sibling',
    'അടുത്ത സുഹൃത്ത്': 'My Best Friend',
    'മുത്തശ്ശൻ / മുത്തശ്ശി': 'My Grandparents',
}

FIRST_PLACE_CHIPS = [
    'Misty Hills (Munnar / Wayanad)',
    'Cozy Rainy-Day Cafe',
    'Quiet Beach Sunset Walk',
    'Long Night Drive & Music',
    'Temple & Heritage Walk',
    'Paris / Dream International Trip',
]

ML_FIRST_PLACE_MAP = {
    'മൂന്നാർ / വയനാട് പോലൊരു മലയോരം': 'Misty Hills (Munnar / Wayanad)',
    'മഴയുള്ള വൈകുന്നേരത്തെ ഒരു കഫേ': 'Cozy Rainy-Day Cafe',
    'ശാന്തമായ ബീച്ചിലെ സൺസെറ്റ് നടത്തം': 'Quiet Beach Sunset Walk',
    'പാട്ടും കേട്ട് ഒരു ലോങ് നൈറ്റ് ഡ്രൈവ്': 'Long Night Drive & Music',
    'ക്ഷേത്രദർശനവും പൈതൃക യാത്രയും': 'Temple & Heritage Walk',
    'ഒരുമിച്ച് ഒരു സ്വപ്ന വിദേശ യാത്ര': 'Paris / Dream International Trip',
}

WEEKEND_CHIPS = [
    'Slow coffee & deep conversation',
    'Spontaneous road trip',
    'Farmers market & cooking together',
    'Quiet reading & music',
]

ML_WEEKEND_MAP = {
    'പതിയെ കോഫി കുടിച്ച് മനസ്സുതുറന്ന് സംസാരിക്കുക': 'Slow coffee & deep conversation',
    'പെട്ടെന്നൊരു റോഡ് ട്രിപ്പ്': 'Spontaneous road trip',
    'ഒരുമിച്ച് പാചകവും മാർക്കറ്റ് കറക്കവും': 'Farmers market & cooking together',
    'ശാന്തമായി വായനയും പാട്ടും': 'Quiet reading & music',
}

CONFLICT_CHIPS = [
    'Talk it out calmly right away',
    'Take 30 mins to cool off, then reconnect',
    'Use gentle humor & reassurance first',
    'Write down thoughts so we don’t hurt each other',
]

ML_CONFLICT_MAP = {
    'അപ്പോൾ തന്നെ ശാന്തമായി സംസാരിച്ച് തീർക്കും': 'Talk it out calmly right away',
    '30 മിനിറ്റ് ശാന്തമായ ശേഷം മനസ്സുതുറക്കും': 'Take 30 mins to cool off, then reconnect',
    'ചെറിയ തമാശയിലൂടെയും സ്നേഹത്തിലൂടെയും അടുക്കും': 'Use gentle humor & reassurance first',
    'വേദനിപ്പിക്കാതിരിക്കാൻ മനസ്സിലുള്ളത് എഴുതി അറിയിക്കും': 'Write down thoughts so we don’t hurt each other',
}

SOCIAL_CHIPS = [
    'Introvert — cozy nights & 1-on-1 depth',
    'Ambivert — love people, need quiet recharge',
    'Extrovert — energized by friends & gatherings',
]

ML_SOCIAL_MAP = {
    'ഇൻട്രോവേർട്ട് — ശാന്തമായ നിമിഷങ്ങളും അടുത്ത സംഭാഷണവും': 'Introvert — cozy nights & 1-on-1 depth',
    'ആംബിവേർട്ട് — ആളുകളെയും ഇഷ്ടം, സ്വന്തം ശാന്തതയും വേണം': 'Ambivert — love people, need quiet recharge',
    'എക്സ്‌ട്രോവേർട്ട് — കൂട്ടുകൂടലും യാത്രകളും എനർജി തരും': 'Extrovert — energized by friends & gatherings',
}

LOVE_CHIPS = [
    'Deep conversations',
    'Quality time',
    'Acts of care',
    'Shared humor & inside jokes',
]

ML_LOVE_MAP = {
    'ആഴമുള്ള സംഭാഷണങ്ങൾ': 'Deep conversations',
    'ഒരുമിച്ച് ചെലവഴിക്കുന്ന സമയം': 'Quality time',
    'കരുതലോടെയുള്ള ചെറിയ പ്രവർത്തികൾ': 'Acts of care',
    'ഒരുമിച്ചുള്ള ചിരിയും തമാശകളും': 'Shared humor & inside jokes',
}

VALUE_CHIPS = [
    'Empathy & Kindness',
    'Intellectual Curiosity',
    'Family Warmth',
    'Ambition & Growth',
    'Honesty & Transparency',
    'Playfulness & Humor',
    'Spiritual/Mindful Grounding',
]

ML_VALUE_MAP = {
    'കരുണയും സഹാനുഭൂതിയും': 'Empathy & Kindness',
    'പുതിയ കാര്യങ്ങൾ അറിയാനുള്ള കൗതുകം': 'Intellectual Curiosity',
    'കുടുംബബന്ധങ്ങളിലെ സ്നേഹം': 'Family Warmth',
    'വളർച്ചയും ലക്ഷ്യബോധവും': 'Ambition & Growth',
    'സത്യസന്ധതയും വ്യക്തതയും': 'Honesty & Transparency',
    'തമാശയും സന്തോഷവും': 'Playfulness & Humor',
    'മനസ്സമാധാനവും ആത്മീയതയും': 'Spiritual/Mindful Grounding',
}

PARTNER_QUALITY_CHIPS = [
    'Emotional Maturity',
    'Kindness',
    'Sense of Humor',
    'Intellectual Curiosity',
    'Family Values',
    'Calm Presence',
    'Ambition',
    'Honesty',
]

ML_PARTNER_MAP = {
    'ഇമോഷണൽ മെച്യൂരിറ്റി': 'Emotional Maturity',
    'നല്ല മനസ്സും കരുണയും': 'Kindness',
    'നർമ്മബോധം (Sense of Humor)': 'Sense of Humor',
    'ചിന്താശേഷിയും കൗതുകവും': 'Intellectual Curiosity',
    'കുടുംബമൂല്യങ്ങൾ': 'Family Values',
    'ശാന്തമായ സാന്നിധ്യം': 'Calm Presence',
    'ലക്ഷ്യബോധം': 'Ambition',
    'സത്യസന്ധത': 'Honesty',
}

ML_GENDER_OPTIONS = [
    'ഞാൻ ഒരു പുരുഷനാണ്, സ്ത്രീയെ അന്വേഷിക്കുന്നു',
    'ഞാൻ ഒരു സ്ത്രീയാണ്, പുരുഷനെ അന്വേഷിക്കുന്നു',
    'ഞാൻ പുരുഷനാണ്, എല്ലാവരുമായും ഓപ്പൺ ആണ്',
    'ഞാൻ സ്ത്രീയാണ്, എല്ലാവരുമായും ഓപ്പൺ ആണ്',
    'നോൺ-ബൈനറി, എല്ലാവരുമായും ഓപ്പൺ ആണ്',
]

FAMILY_CLASS_CHIPS = [
    'Middle Class',
    'Upper Class',
    'Lower Class',
]

PARTNER_FAMILY_CLASS_CHIPS = [
    'Middle Class',
    'Upper Class',
    'Lower Class',
    'Any / Doesn’t Matter',
]

ML_FAMILY_CLASS_MAP = {
    'മിഡിൽ ക്ലാസ് (Middle Class)': 'Middle Class',
    'അപ്പർ ക്ലാസ് (Upper Class)': 'Upper Class',
    'ലോവർ ക്ലാസ് (Lower Class)': 'Lower Class',
}

ML_PARTNER_FAMILY_CLASS_MAP = {
    'മിഡിൽ ക്ലാസ് (Middle Class)': 'Middle Class',
    'അപ്പർ ക്ലാസ് (Upper Class)': 'Upper Class',
    'ലോവർ ക്ലാസ് (Lower Class)': 'Lower Class',
    'ഏത് ക്ലാസ് ആയാലും കുഴപ്പമില്ല (Any)': 'Any Family Class',
}

SKIN_COLOR_CHIPS = [
    'Fair',
    'Wheatish',
    'Medium / Olive',
    'Dusky',
    'Rich Dark',
]

ML_SKIN_COLOR_MAP = {
    'വെളുത്ത നിറം (Fair)': 'Fair',
    'ഗോതമ്പ് നിറം (Wheatish)': 'Wheatish',
    'മീഡിയം (Medium / Olive)': 'Medium / Olive',
    'ഇരുനിറം (Dusky)': 'Dusky',
    'ഡീപ് / കറുപ്പ് (Rich Dark)': 'Rich Dark',
}

RELIGION_CHIPS = [
    'Hindu',
    'Christian',
    'Muslim',
    'Sikh',
    'Jain',
    'Buddhist',
    'Spiritual / Interfaith',
    'Prefer not to say',
]

ML_RELIGION_MAP = {
    'ഹൈന്ദവം (Hindu)': 'Hindu',
    'ക്രിസ്ത്യൻ (Christian)': 'Christian',
    'ഇസ്ലാം (Muslim)': 'Muslim',
    'സിഖ് (Sikh)': 'Sikh',
    'ജൈൻ (Jain)': 'Jain',
    'ബുദ്ധമതം (Buddhist)': 'Buddhist',
    'ആത്മീയം / മതമില്ല (Spiritual / Interfaith)': 'Spiritual / Interfaith',
    'പറയാൻ താല്പര്യമില്ല': 'Prefer not to say',
}

PREFER_CASTE_CHIPS = [
    'Yes, caste matters to me',
    'No, open to all castes',
]

ML_PREFER_CASTE_OPTIONS = [
    'അതെ, ജാതി പരിഗണിക്കണം (Yes)',
    'വേണ്ട, ജാതി പ്രശ്നമല്ല (No)',
]


def _caste_chips_for(religion):
    rel = (religion or '').strip().lower()
    if 'hindu' in rel:
        return ['Nair', 'Ezhava', 'Vishwakarma', 'Brahmin', 'Thiyya', 'Menon']
    if 'christian' in rel:
        return ['Syrian Christian', 'Roman Catholic', 'Mar Thoma', 'Jacobite', 'Orthodox', 'CSI']
    if 'muslim' in rel or 'islam' in rel:
        return ['Sunni', 'Shafi', 'Mujahid', 'Hanafi', 'Mappila']
    return ['Nair', 'Ezhava', 'Syrian Christian', 'Roman Catholic', 'Sunni', 'Brahmin']

ML_COMBINED_MAP = {
    **ML_INTEREST_MAP,
    **ML_COLOR_MAP,
    **ML_SKIN_COLOR_MAP,
    **ML_RELIGION_MAP,
    **ML_LOVED_MOST_MAP,
    **ML_FIRST_PLACE_MAP,
    **ML_FAMILY_CLASS_MAP,
    **ML_PARTNER_FAMILY_CLASS_MAP,
    **ML_WEEKEND_MAP,
    **ML_CONFLICT_MAP,
    **ML_SOCIAL_MAP,
    **ML_LOVE_MAP,
    **ML_VALUE_MAP,
    **ML_PARTNER_MAP,
}

CANONICAL_TO_ML = {v: k for k, v in ML_COMBINED_MAP.items()}


def _to_canonical(item):
    return ML_COMBINED_MAP.get(item, item)


def _to_display(item, lang='en'):
    if lang == 'ml':
        return CANONICAL_TO_ML.get(item, item)
    return item


def _step_progress(step_id):
    if step_id not in STEP_ORDER:
        return 0
    idx = STEP_ORDER.index(step_id)
    total = len(STEP_ORDER) - 1
    return min(100, round((idx / total) * 100))


def _prompt_for_step(step_id, data, lang='en'):
    name = data.get('nickname') or data.get('full_name') or ('സുഹൃത്തേ' if lang == 'ml' else 'friend')
    city = data.get('location') or ('നിങ്ങളുടെ നാട്' if lang == 'ml' else 'your city')
    interests = data.get('interest_tags') or []
    top_interest_raw = interests[0] if interests else None
    top_interest = (
        _to_display(top_interest_raw, lang)
        if top_interest_raw
        else ('നല്ല താല്പര്യങ്ങൾ' if lang == 'ml' else 'having real passions')
    )

    if lang == 'ml':
        prompts = {
            'name': {
                'text': (
                    "ഹായ്! ഞാൻ **BrocAi** ആണ് — ഒരു ബോറൻ ബയോഡാറ്റ ഫോം അല്ല, നിങ്ങളുടെ അടുത്തൊരു സുഹൃത്തായി സംസാരിക്കാനാണ് ഞാൻ ഇവിടെ ഉള്ളത് 😄\n\n"
                    "ആദ്യം തന്നെ പറയൂ (ഈ ചോദ്യങ്ങൾ നിങ്ങൾ പ്രൊഫൈൽ തുടങ്ങുമ്പോൾ ഒരിക്കൽ മാത്രമേ ചോദിക്കുകയുള്ളൂ ✨): നിങ്ങളുടെ പേര് എന്താണ്?"
                ),
                'quick_replies': [],
                'input_mode': 'text',
            },
            'gender_seeking': {
                'text': (
                    f"പരിചയപ്പെട്ടതിൽ സന്തോഷം, {name}! ✨ നിങ്ങൾക്ക് ഏറ്റവും ചേരുന്ന പ്രൊഫൈലുകൾ കാണിക്കാൻ: "
                    "നിങ്ങൾ ആരാണ്, ആരെയാണ് ജീവിതപങ്കാളിയായി അന്വേഷിക്കുന്നത്?"
                ),
                'quick_replies': ML_GENDER_OPTIONS,
                'input_mode': 'chips',
            },
            'age_city': {
                'text': (
                    f"ശരി {name}! ഇനി ഒരു ഫ്രണ്ടിനോട് പറയുന്നത് പോലെ പറയൂ — നിങ്ങൾക്ക് എത്ര വയസ്സായി, ഇപ്പോൾ ഏത് നഗരത്തിലാണ് താമസം?"
                ),
                'quick_replies': [],
                'input_mode': 'text',
            },
            'height': {
                'text': (
                    f"നന്നായി {name}! പ്രൊഫൈലിനായി ഒരു ചെറിയ ചോദ്യം: നിങ്ങളുടെ **ഉയരം (Height)** എത്രയാണ് (ഉദാ: 5'7\" അല്ലെങ്കിൽ 170 cm)?"
                ),
                'quick_replies': [],
                'input_mode': 'text',
            },
            'weight': {
                'text': (
                    "ശരി! നിങ്ങളുടെ **ഭാരം (Weight)** എത്രയാണ് (ഉദാ: 65 kg)?"
                ),
                'quick_replies': [],
                'input_mode': 'text',
            },
            'skin_color': {
                'text': (
                    "നിങ്ങളുടെ **നിറം / സ്കിൻ ടോൺ (Skin Color)** എങ്ങനെയാണ്?"
                ),
                'quick_replies': list(ML_SKIN_COLOR_MAP.keys()),
                'input_mode': 'chips',
            },
            'religion': {
                'text': (
                    "നിങ്ങളുടെ **മതം (Religion)** ഏതാണ്? (മാച്ചുകൾ മുൻഗണന ക്രമത്തിൽ കാണിക്കാൻ ഇത് സഹായിക്കും)"
                ),
                'quick_replies': list(ML_RELIGION_MAP.keys()),
                'input_mode': 'chips',
            },
            'prefer_caste': {
                'text': (
                    "ജീവിതപങ്കാളിയെ തിരഞ്ഞെടുക്കുമ്പോൾ നിങ്ങൾക്ക് **ജാതി (Caste Preference)** പരിഗണിക്കണോ?"
                ),
                'quick_replies': ML_PREFER_CASTE_OPTIONS,
                'input_mode': 'chips',
            },
            'caste': {
                'text': (
                    "മനസ്സിലായി! നിങ്ങളുടെ / പങ്കാളിയുടെ **ജാതി (Caste)** ഏതാണ്? താഴെ നിന്ന് തിരഞ്ഞെടുക്കുകയോ ടൈപ്പ് ചെയ്യുകയോ ചെയ്യൂ:"
                ),
                'quick_replies': _caste_chips_for(data.get('religion')),
                'input_mode': 'chips',
            },
            'qualification_work': {
                'text': (
                    f"അടിപൊളി! {city} നല്ല വൈബ് ഉള്ള സ്ഥലമാണല്ലോ. നിങ്ങളുടെ വിദ്യാഭ്യാസ യോഗ്യതയും (Qualification) ഇപ്പോൾ ചെയ്യുന്ന ജോലിയും എന്താണ്?"
                ),
                'quick_replies': [],
                'input_mode': 'text',
            },
            'family_members': {
                'text': (
                    f"ഇനി കുടുംബത്തെക്കുറിച്ച് അറിയട്ടെ, {name} 🏡 അച്ഛനും അമ്മയും സഹോദരങ്ങളും ഉൾപ്പെടെ നിങ്ങളുടെ കുടുംബത്തിൽ ആകെ എത്ര അംഗങ്ങളുണ്ട്?"
                ),
                'quick_replies': [],
                'input_mode': 'text',
            },
            'parents_jobs': {
                'text': (
                    "അച്ഛനും അമ്മയും എന്താണ് ചെയ്യുന്നത് (Parents' Jobs / Occupations)?"
                ),
                'quick_replies': [],
                'input_mode': 'text',
            },
            'family_class': {
                'text': (
                    "ജീവിതരീതിയും സാഹചര്യങ്ങളും നന്നായി ഒത്തുപോകാൻ: നിങ്ങളുടെ കുടുംബ പശ്ചാത്തലം (Family Class) ഏതാണ്?"
                ),
                'quick_replies': list(ML_FAMILY_CLASS_MAP.keys()),
                'input_mode': 'chips',
            },
            'preferred_partner_family_class': {
                'text': (
                    "മനസ്സിലായി! നിങ്ങളുടെ ജീവിതപങ്കാളിയുടെ **കുടുംബ പശ്ചാത്തലം (Preferred Partner Family Class)** ഏതായിരിക്കണം എന്നാണ് ആഗ്രഹം?"
                ),
                'quick_replies': list(ML_PARTNER_FAMILY_CLASS_MAP.keys()),
                'input_mode': 'chips',
            },
            'interests': {
                'text': (
                    "നൈസ്! ഇനി ജോലിയും പഠനവും ഒക്കെ മാറ്റി വെക്കാം — ഒഴിവുസമയങ്ങളിൽ നിങ്ങൾക്ക് ഏറ്റവും സന്തോഷം തരുന്ന താല്പര്യങ്ങൾ എന്തൊക്കെയാണ്?"
                ),
                'quick_replies': list(ML_INTEREST_MAP.keys()),
                'input_mode': 'multi_chips',
            },
            'favorite_movie': {
                'text': (
                    f"സൂപ്പർ, {top_interest} ഒക്കെ അടിപൊളിയാണ്! 🎬 നിങ്ങൾക്ക് ഏറ്റവും ഇഷ്ടപ്പെട്ട സിനിമ ഏതാണ് (Favorite Movie)?"
                ),
                'quick_replies': [],
                'input_mode': 'text',
            },
            'favorite_color': {
                'text': (
                    "നല്ല തിരഞ്ഞെടുപ്പ്! 🎨 നിങ്ങളുടെ ഏറ്റവും ഇഷ്ടപ്പെട്ട നിറം (Favorite Color) ഏതാണ്?"
                ),
                'quick_replies': list(ML_COLOR_MAP.keys()),
                'input_mode': 'chips',
            },
            'weekend_vibe': {
                'text': (
                    "മനോഹരം ✨ ഭാവി പങ്കാളിയോടൊപ്പം ഒരു മനോഹരമായ ഞായറാഴ്ച എങ്ങനെയായിരിക്കണം എന്നാണ് ആഗ്രഹം?"
                ),
                'quick_replies': list(ML_WEEKEND_MAP.keys()),
                'input_mode': 'chips',
            },
            'loved_most': {
                'text': (
                    f"ഇനി മനസ്സിൽ നിന്നൊരു ചോദ്യം, {name} 💛: നിങ്ങളുടെ ജീവിതത്തിൽ നിങ്ങൾ ഏറ്റവും കൂടുതൽ സ്നേഹിക്കുന്നത് ആരെയാണ്?"
                ),
                'quick_replies': list(ML_LOVED_MOST_MAP.keys()),
                'input_mode': 'chips',
            },
            'first_partner_place': {
                'text': (
                    "ഒരു രസകരമായ സങ്കല്പം ✈️ നിങ്ങളും ഭാവി പങ്കാളിയും ഒന്നായാൽ, **ആദ്യമായി ഒരുമിച്ച് പോകാൻ** ആഗ്രഹിക്കുന്ന സ്ഥലം എവിടെയാണ്?"
                ),
                'quick_replies': list(ML_FIRST_PLACE_MAP.keys()),
                'input_mode': 'chips',
            },
            'mind_conflict': {
                'text': (
                    "ഇനി മനസ്സുമായി ബന്ധപ്പെട്ട ചോദ്യങ്ങൾ 🧠\n"
                    "ചോദ്യം 1: ഒരു തിരക്കുള്ള ദിവസത്തിന് ശേഷം പങ്കാളിയുമായി ചെറിയൊരു അഭിപ്രായവ്യത്യാസം ഉണ്ടായാൽ നിങ്ങൾ എങ്ങനെയാണ് അത് കൈകാര്യം ചെയ്യുക?"
                ),
                'quick_replies': list(ML_CONFLICT_MAP.keys()),
                'input_mode': 'chips',
            },
            'mind_social': {
                'text': (
                    "ആ ചിന്താഗതി വളരെ നല്ലതാണ്! ചോദ്യം 2: നിങ്ങളുടെ മനസ്സിന് ഏറ്റവും റിലാക്സും എനർജിയും കിട്ടുന്നത് എങ്ങനെയാണ്?"
                ),
                'quick_replies': list(ML_SOCIAL_MAP.keys()),
                'input_mode': 'chips',
            },
            'mind_love_language': {
                'text': (
                    "മനസ്സിലായി! ചോദ്യം 3: ഒരു ബന്ധത്തിൽ നിങ്ങൾക്ക് ഏറ്റവും കൂടുതൽ സ്നേഹവും കരുതലും തോന്നുന്നത് എപ്പോഴാണ്?"
                ),
                'quick_replies': list(ML_LOVE_MAP.keys()),
                'input_mode': 'chips',
            },
            'mind_values': {
                'text': (
                    "ചോദ്യം 4: ജീവിതത്തിൽ പങ്കാളിയുമായി ഒത്തുപോകാൻ ഏറ്റവും അത്യാവശ്യമെന്ന് തോന്നുന്ന 2-3 മൂല്യങ്ങൾ (Core Values) തിരഞ്ഞെടുക്കൂ:"
                ),
                'quick_replies': list(ML_VALUE_MAP.keys()),
                'input_mode': 'multi_chips',
            },
            'mind_green_flag': {
                'text': (
                    f"അവസാനത്തെ മനസ്സ് ചോദ്യം, {name}: ഒരാളുടെ ചിന്താഗതിയിലോ സ്വഭാവത്തിലോ നിങ്ങൾക്ക് പെട്ടെന്ന് വിശ്വാസം തോന്നുന്ന ഒരു 'ഗ്രീൻ ഫ്ലാഗ്' എന്താണ്?"
                ),
                'quick_replies': [],
                'input_mode': 'text',
            },
            'partner_key_quality': {
                'text': (
                    "ഇനി ജീവിതപങ്കാളിയെക്കുറിച്ച്: നിങ്ങളുടെ ജീവിതപങ്കാളിക്ക് തീർച്ചയായും ഉണ്ടായിരിക്കണം എന്ന് നിങ്ങൾ കരുതുന്ന ഏറ്റവും പ്രധാന ഗുണം (Quality) എന്താണ്?"
                ),
                'quick_replies': list(ML_PARTNER_MAP.keys()),
                'input_mode': 'chips',
            },
            'partner_top3_qualities': {
                'text': (
                    "അവസാന ഘട്ടം ❤️ നിങ്ങളുടെ ജീവിതപങ്കാളിക്ക് നിർബന്ധമായും വേണ്ട **ഏറ്റവും പ്രധാനപ്പെട്ട 3 ഗുണങ്ങൾ** തിരഞ്ഞെടുക്കൂ (വേണമെങ്കിൽ പ്രായപരിധിയും ചേർക്കാം, ഉദാ: 24-30):"
                ),
                'quick_replies': list(ML_PARTNER_MAP.keys()),
                'input_mode': 'multi_chips',
            },
        }
        return prompts[step_id]

    prompts = {
        'name': {
            'text': (
                "Hey! I'm **BrocAi** — not a stiff bio-data form, I promise 😄 "
                "Think of me as your smart best friend helping you find a life partner whose mind and vibe genuinely click with yours.\n\n"
                "I'll ask these personal questions **just once** right now as you enter: first up, what should I call you?"
            ),
            'quick_replies': [],
            'input_mode': 'text',
        },
        'gender_seeking': {
            'text': (
                f"So good to meet you, {name}! ✨ Quick clarity so I introduce you to the right matches: "
                "how do you identify, and who are you hoping to meet?"
            ),
            'quick_replies': [
                'I’m a Man looking for a Woman',
                'I’m a Woman looking for a Man',
                'I’m a Man open to Everyone',
                'I’m a Woman open to Everyone',
                'Non-binary open to Everyone',
            ],
            'input_mode': 'chips',
        },
        'age_city': {
            'text': (
                f"Got it, {name}! Now tell me like you're texting a friend — how old are you, and which city do you call home right now?"
            ),
            'quick_replies': [],
            'input_mode': 'text',
        },
        'height': {
            'text': (
                f"Nice, {name}! A quick detail for your profile: what's your **height** (for example, `5'8\"` or `172 cm`)?"
            ),
            'quick_replies': [],
            'input_mode': 'text',
        },
        'weight': {
            'text': (
                "Gotcha! And what's your **weight** (for example, `66 kg`)?"
            ),
            'quick_replies': [],
            'input_mode': 'text',
        },
        'skin_color': {
            'text': (
                "And how would you describe your **skin color / complexion**?"
            ),
            'quick_replies': SKIN_COLOR_CHIPS,
            'input_mode': 'chips',
        },
        'religion': {
            'text': (
                "Now a thoughtful cultural question: what is your **religion**?"
            ),
            'quick_replies': RELIGION_CHIPS,
            'input_mode': 'chips',
        },
        'prefer_caste': {
            'text': (
                "Would you prefer matching within a specific **caste**, or are you open to all castes?"
            ),
            'quick_replies': PREFER_CASTE_CHIPS,
            'input_mode': 'chips',
        },
        'caste': {
            'text': (
                "Got it! Which **caste** do you belong to / prefer for your partner? Pick below or type yours:"
            ),
            'quick_replies': _caste_chips_for(data.get('religion')),
            'input_mode': 'chips',
        },
        'qualification_work': {
            'text': (
                f"Nice! {city} has great energy. What's your educational qualification and what kind of work or craft keeps you busy on weekdays?"
            ),
            'quick_replies': [],
            'input_mode': 'text',
        },
        'family_members': {
            'text': (
                f"Tell me a little about your roots, {name} 🏡 How many members are in your family (parents, siblings), and who lives at home?"
            ),
            'quick_replies': [],
            'input_mode': 'text',
        },
        'parents_jobs': {
            'text': (
                "And what do your parents do (their jobs or occupations)?"
            ),
            'quick_replies': [],
            'input_mode': 'text',
        },
        'family_class': {
            'text': (
                "To make sure lifestyle expectations match smoothly: how would you describe your family class?"
            ),
            'quick_replies': FAMILY_CLASS_CHIPS,
            'input_mode': 'chips',
        },
        'preferred_partner_family_class': {
            'text': (
                "Got it! And what **family class** do you prefer for your life partner?"
            ),
            'quick_replies': PARTNER_FAMILY_CLASS_CHIPS,
            'input_mode': 'chips',
        },
        'interests': {
            'text': (
                "Love that! Now forget resumes for a second — what do you genuinely geek out over in your free time? "
                "Pick your favorites below or type your own!"
            ),
            'quick_replies': INTEREST_CHIPS,
            'input_mode': 'multi_chips',
        },
        'favorite_movie': {
            'text': (
                f"Ooh, {top_interest} is a great vibe! 🎬 Quick fun one: what's your **favorite movie** (or a film that always stays in your heart)?"
            ),
            'quick_replies': [],
            'input_mode': 'text',
        },
        'favorite_color': {
            'text': (
                "Love that movie taste! 🎨 What's your **favorite color** — the shade you naturally gravitate toward?"
            ),
            'quick_replies': COLOR_CHIPS,
            'input_mode': 'chips',
        },
        'weekend_vibe': {
            'text': (
                "Picture a lazy Sunday with your future partner — which rhythm feels most like you?"
            ),
            'quick_replies': WEEKEND_CHIPS,
            'input_mode': 'chips',
        },
        'loved_most': {
            'text': (
                f"From the heart, {name} 💛: **whom do you love the most in your life**, and who means the world to you?"
            ),
            'quick_replies': LOVED_MOST_CHIPS,
            'input_mode': 'chips',
        },
        'first_partner_place': {
            'text': (
                "Imagine you and your match just clicked ✈️ **If you two become partners, where would you love to go together first?**"
            ),
            'quick_replies': FIRST_PLACE_CHIPS,
            'input_mode': 'chips',
        },
        'mind_conflict': {
            'text': (
                "Now let's dive into the mind questions 🧠\n"
                "Mind question 1: When you and your partner disagree after a long day, how do you naturally handle it?"
            ),
            'quick_replies': CONFLICT_CHIPS,
            'input_mode': 'chips',
        },
        'mind_social': {
            'text': (
                "I respect that emotional awareness. Mind question 2: How does your social battery recharge best?"
            ),
            'quick_replies': SOCIAL_CHIPS,
            'input_mode': 'chips',
        },
        'mind_love_language': {
            'text': (
                "Noted! Mind question 3: In a close relationship, what makes you feel most deeply seen and loved?"
            ),
            'quick_replies': LOVE_CHIPS,
            'input_mode': 'chips',
        },
        'mind_values': {
            'text': (
                "Mind question 4: Pick 2 or 3 core values that feel non-negotiable for building a peaceful, exciting life together:"
            ),
            'quick_replies': VALUE_CHIPS,
            'input_mode': 'multi_chips',
        },
        'mind_green_flag': {
            'text': (
                f"One last mind question, {name}: what's one small habit or mindset green flag in someone that instantly makes you trust them?"
            ),
            'quick_replies': [],
            'input_mode': 'text',
        },
        'partner_key_quality': {
            'text': (
                "Thinking about your future marriage: **which quality should your life partner definitely have**, in your opinion?"
            ),
            'quick_replies': PARTNER_QUALITY_CHIPS,
            'input_mode': 'chips',
        },
        'partner_top3_qualities': {
            'text': (
                "Last step ❤️ Pick or name the **3 most important qualities your life partner MUST need** "
                "(and feel free to type your preferred age window like 24-30):"
            ),
            'quick_replies': PARTNER_QUALITY_CHIPS,
            'input_mode': 'multi_chips',
        },
    }
    return prompts[step_id]


def _derive_mind_archetype(data):
    social = (data.get('social_battery') or '').lower()
    love = (data.get('love_language') or '').lower()
    values = ' '.join(data.get('core_values') or []).lower()

    if 'curiosity' in values and 'introvert' in social:
        return 'The Curious Minimalist'
    if 'humor' in love or 'playfulness' in values:
        return 'The Playful Connector'
    if 'deep conversations' in love:
        return 'The Warm Visionary'
    if 'acts of care' in love or 'family' in values:
        return 'The Calm Anchor'
    if 'ambition' in values:
        return 'The Grounded Builder'
    return 'The Grounded Explorer'


def _parse_age_city(text):
    age = None
    match = re.search(r'\b(1[89]|[2-6][0-9])\b', text)
    if match:
        age = int(match.group(1))
    cleaned = re.sub(r'\b(1[89]|[2-6][0-9])\b', '', text)
    cleaned = re.sub(
        r"\b(i'?m|i am|years old|yrs|yo|from|in|live in|living in|based in|currently|and|,|-|\.)\b",
        ' ',
        cleaned,
        flags=re.IGNORECASE,
    )
    city = ' '.join(cleaned.split()).strip(' ,.-')
    city = re.sub(r'(വയസ്സ്|വയസ്|yrs|years)', '', city, flags=re.IGNORECASE).strip(' ,.-')
    if city and city.isascii():
        city = city.title()
    return age, city


def _parse_qualification_work(text):
    parts = [p.strip() for p in re.split(r'[,;\n/|-]|\band\b', text, maxsplit=1) if p.strip()]
    if len(parts) >= 2:
        return parts[0], parts[1]
    return text.strip(), text.strip()


def _parse_gender_seeking(text):
    low = text.lower()
    gender = ''
    seeking = 'Everyone'

    if 'നോൺ-ബൈനറി' in text:
        gender = 'Non-binary'
    elif 'ഞാൻ ഒരു പുരുഷനാണ്' in text or 'ഞാൻ പുരുഷനാണ്' in text or 'ആൺ' in text or 'പുരുഷൻ' in text:
        if not ('പുരുഷനെ' in text and 'സ്ത്രീ' in text and text.find('സ്ത്രീ') < text.find('പുരുഷനെ')):
            gender = 'Male'
    if not gender and ('ഞാൻ ഒരു സ്ത്രീയാണ്' in text or 'ഞാൻ സ്ത്രീയാണ്' in text or 'പെൺ' in text or 'സ്ത്രീ' in text):
        gender = 'Female'

    if 'സ്ത്രീയെ അന്വേഷിക്കുന്നു' in text or 'പെണ്ണിനെ' in text:
        seeking = 'Female'
    elif 'പുരുഷനെ അന്വേഷിക്കുന്നു' in text or 'ആണിനെ' in text:
        seeking = 'Male'
    elif 'എല്ലാവരുമായും ഓപ്പൺ' in text:
        seeking = 'Everyone'

    if gender:
        return gender, seeking

    if 'non-binary' in low or 'nonbinary' in low:
        gender = 'Non-binary'
    elif re.search(r"\b(woman|female|girl|she|her)\b", low):
        man_pos = low.find('man') if 'woman' not in low[:low.find('man') + 1] else -1
        if "i'm a man" in low or "i am a man" in low or "i’m a man" in low or low.startswith('man') or low.startswith('male'):
            gender = 'Male'
        elif "i'm a woman" in low or "i am a woman" in low or "i’m a woman" in low or low.startswith('woman') or low.startswith('female'):
            gender = 'Female'
        elif man_pos != -1:
            gender = 'Male'
        else:
            gender = 'Female'
    elif re.search(r"\b(man|male|guy|boy)\b", low):
        gender = 'Male'

    if 'looking for a woman' in low or 'seeking woman' in low or 'for women' in low or 'for female' in low:
        seeking = 'Female'
    elif 'looking for a man' in low or 'seeking man' in low or 'for men' in low or 'for male' in low:
        seeking = 'Male'
    elif 'everyone' in low or 'anyone' in low or 'any' in low:
        seeking = 'Everyone'
    elif gender == 'Male':
        seeking = 'Female'
    elif gender == 'Female':
        seeking = 'Male'

    return gender or 'Other', seeking


def _sync_profile(user, data, completed=False):
    if not user:
        return None
    from matrimonial.models import UserProfile

    profile, _ = UserProfile.objects.get_or_create(user=user)
    simple_fields = [
        'full_name',
        'nickname',
        'gender',
        'seeking_gender',
        'religion',
        'caste',
        'age',
        'height',
        'weight',
        'skin_color',
        'location',
        'education',
        'occupation',
        'weekend_vibe',
        'family_members_count',
        'parents_jobs',
        'family_class',
        'preferred_partner_family_class',
        'favorite_movie',
        'favorite_color',
        'loved_most',
        'first_partner_place',
        'communication_style',
        'social_battery',
        'love_language',
        'core_values',
        'green_flag_note',
        'partner_key_quality',
        'partner_top3_qualities',
        'preferred_partner_qualities',
        'preferred_partner_notes',
        'preferred_age_min',
        'preferred_age_max',
        'mind_archetype',
    ]
    for field in simple_fields:
        val = data.get(field)
        if val not in (None, '', []):
            setattr(profile, field, val)

    if 'prefer_caste' in data:
        profile.prefer_caste = bool(data['prefer_caste'])
        if not profile.prefer_caste:
            profile.caste = ''

    if data.get('full_name') and not data.get('nickname'):
        profile.nickname = data['full_name'].split(' ')[0]

    if data.get('interest_tags'):
        profile.interest_tags = data['interest_tags']
        profile.interests = ', '.join(data['interest_tags'])
    elif data.get('interests'):
        profile.interests = data['interests']

    if completed:
        profile.onboarding_completed = True
        if not profile.mind_archetype:
            profile.mind_archetype = _derive_mind_archetype(data)
        if not profile.tagline:
            top = ', '.join((profile.interest_tags or [])[:2]) or 'meaningful conversations'
            profile.tagline = f"{profile.mind_archetype} who lights up over {top.lower()}."
        if not profile.bio:
            profile.bio = (
                f"Based in {profile.location or 'India'}, working in {profile.occupation or 'my craft'}. "
                f"Loves {profile.favorite_movie or 'good cinema'} and dreams of visiting {profile.first_partner_place or 'somewhere peaceful'} together."
            )
    profile.save()
    return profile


def start_or_resume_session(session):
    """Ensure the session has an initial BrocAi greeting if empty."""
    if session.messages.count() == 0:
        step = session.current_step or 'name'
        if step == 'completed':
            step = 'name'
            session.current_step = step
            session.save()
        prompt = _prompt_for_step(step, session.extracted_data or {}, lang=session.language or 'en')
        session.messages.create(
            sender='brocai',
            content=prompt['text'],
            step_id=step,
            quick_replies=prompt['quick_replies'],
            input_mode=prompt['input_mode'],
        )
    return session


def switch_session_language(session, target_lang):
    """Switch session language between English ('en') and Malayalam ('ml') cleanly."""
    lang = 'ml' if target_lang == 'ml' else 'en'
    session.language = lang
    session.save()

    step = session.current_step or 'name'
    data = session.extracted_data or {}

    if session.is_completed or step == 'completed':
        note = (
            "ഇനി മുതൽ മലയാളത്തിൽ കാണാം! നിങ്ങളുടെ പ്രൊഫൈലും ഉത്തരങ്ങളും സുരക്ഷിതമായി സേവ് ചെയ്തിട്ടുണ്ട് ✨"
            if lang == 'ml'
            else "Switched to English! Your completed Mind Profile and ranked matches are ready ✨"
        )
        session.messages.create(
            sender='brocai',
            content=note,
            step_id='completed',
            quick_replies=[],
            input_mode='completed',
        )
        return session

    prompt = _prompt_for_step(step, data, lang=lang)
    has_user_reply = session.messages.filter(sender='user').exists()

    if not has_user_reply:
        session.messages.all().delete()
        session.messages.create(
            sender='brocai',
            content=prompt['text'],
            step_id=step,
            quick_replies=prompt['quick_replies'],
            input_mode=prompt['input_mode'],
        )
    else:
        prefix = (
            "സെറ്റ്! ഇനി നമുക്ക് മലയാളത്തിൽ തുടരാം 😊\n\n"
            if lang == 'ml'
            else "Got it! Switching our chat to English 😊\n\n"
        )
        session.messages.create(
            sender='brocai',
            content=prefix + prompt['text'],
            step_id=step,
            quick_replies=prompt['quick_replies'],
            input_mode=prompt['input_mode'],
        )
    return session


def process_user_reply(session, raw_answer, selected_chips=None):
    """Process a user's message, extract structured insights, and return BrocAi's next friend message."""
    from .models import ChatMessage

    lang = session.language or 'en'
    text = (raw_answer or '').strip()
    chips = selected_chips or []
    if chips and not text:
        text = ', '.join(chips)
    elif chips and text:
        missing = [c for c in chips if c.lower() not in text.lower()]
        if missing:
            text = f"{', '.join(missing)}, {text}"

    step = session.current_step or 'name'
    data = dict(session.extracted_data or {})

    ChatMessage.objects.create(
        session=session,
        sender='user',
        content=text,
        step_id=step,
    )

    validation_error = None
    next_step = step

    if step == 'name':
        cleaned = re.sub(
            r"^(hi|hey|hello|i'm|i am|my name is|call me|എന്റെ പേര്|ഞാൻ)\s+",
            '',
            text,
            flags=re.IGNORECASE,
        ).strip(' .!')
        if len(cleaned) < 2:
            validation_error = (
                "ഹഹ, ഞാൻ വിളിക്കാൻ പറ്റിയ ഒരു ചെറിയ പേരെങ്കിലും പറയൂ!"
                if lang == 'ml'
                else "Haha, give me at least a real nickname so I know what to call you!"
            )
        else:
            formatted = cleaned.title() if cleaned.isascii() else cleaned
            data['full_name'] = formatted
            data['nickname'] = formatted.split(' ')[0]
            next_step = 'gender_seeking'

    elif step == 'gender_seeking':
        gender, seeking = _parse_gender_seeking(text)
        data['gender'] = gender
        data['seeking_gender'] = seeking
        next_step = 'age_city'

    elif step == 'age_city':
        age, city = _parse_age_city(text)
        if not age and not data.get('age'):
            validation_error = (
                "ഒരു ചെറിയ കാര്യം — നിങ്ങളുടെ പ്രായവും കൂടി പറയൂ (ഉദാ: '27, കൊച്ചി')!"
                if lang == 'ml'
                else "Wait — I caught the vibe, just drop your age (e.g. '27, Bengaluru') so I can match your age window properly!"
            )
        elif not city and not data.get('location'):
            data['age'] = age
            validation_error = (
                f"{age} വയസ്സ് എന്ന് മനസ്സിലായി! ഇപ്പോൾ ഏത് നഗരത്തിലാണ് താമസിക്കുന്നത്?"
                if lang == 'ml'
                else f"Got {age}! And which city are you currently based in?"
            )
        else:
            if age:
                data['age'] = age
            if city:
                data['location'] = city
            next_step = 'height'

    elif step == 'height':
        if len(text) < 2:
            validation_error = (
                "നിങ്ങളുടെ ഉയരം (ഉദാ: 5'7\" അല്ലെങ്കിൽ 170 cm) പറയൂ!"
                if lang == 'ml'
                else "Please enter your height (e.g. 5'7\" or 170 cm)!"
            )
        else:
            data['height'] = text
            next_step = 'weight'

    elif step == 'weight':
        if len(text) < 2:
            validation_error = (
                "നിങ്ങളുടെ ഭാരം (ഉദാ: 65 kg) പറയൂ!"
                if lang == 'ml'
                else "Please enter your weight (e.g. 65 kg)!"
            )
        else:
            data['weight'] = text
            next_step = 'skin_color'

    elif step == 'skin_color':
        data['skin_color'] = _to_canonical(text)
        next_step = 'religion'

    elif step == 'religion':
        data['religion'] = _to_canonical(text)
        next_step = 'prefer_caste'

    elif step == 'prefer_caste':
        low_pc = text.lower()
        wants_no = any(
            k in low_pc
            for k in ('no,', 'open to all', 'doesn', 'not ', 'വേണ്ട', 'പ്രശ്നമല്ല')
        ) or low_pc.strip() == 'no'
        if wants_no:
            data['prefer_caste'] = False
            data['caste'] = ''
            next_step = 'qualification_work'
        else:
            data['prefer_caste'] = True
            next_step = 'caste'

    elif step == 'caste':
        if len(text) < 2:
            validation_error = (
                "നിങ്ങളുടെ / പങ്കാളിയുടെ ജാതി തിരഞ്ഞെടുക്കുകയോ ടൈപ്പ് ചെയ്യുകയോ ചെയ്യൂ!"
                if lang == 'ml'
                else "Please select or enter the caste you prefer!"
            )
        else:
            data['caste'] = text.title() if text.isascii() else text
            next_step = 'qualification_work'

    elif step == 'qualification_work':
        if len(text) < 2:
            validation_error = (
                "പഠനത്തെക്കുറിച്ചോ ജോലിയെക്കുറിച്ചോ രണ്ടു വാക്കെങ്കിലും പറയൂ!"
                if lang == 'ml'
                else "Tell me a tiny bit about your education or what you do — even a few words works!"
            )
        else:
            edu, work = _parse_qualification_work(text)
            data['education'] = edu
            data['occupation'] = work
            next_step = 'family_members'

    elif step == 'family_members':
        if len(text) < 1:
            validation_error = (
                "കുടുംബത്തിൽ എത്ര അംഗങ്ങളുണ്ടെന്ന് പറയൂ!"
                if lang == 'ml'
                else "Share how many members are in your family!"
            )
        else:
            data['family_members_count'] = text
            next_step = 'parents_jobs'

    elif step == 'parents_jobs':
        if len(text) < 2:
            validation_error = (
                "അച്ഛന്റെയും അമ്മയുടെയും ജോലിയെക്കുറിച്ച് രണ്ടു വാക്ക് പറയൂ!"
                if lang == 'ml'
                else "Tell me briefly what your parents do!"
            )
        else:
            data['parents_jobs'] = text
            next_step = 'family_class'

    elif step == 'family_class':
        canonical_cls = _to_canonical(text)
        low_cls = canonical_cls.lower()
        if 'upper' in low_cls:
            data['family_class'] = 'Upper Class'
        elif 'lower' in low_cls:
            data['family_class'] = 'Lower Class'
        else:
            data['family_class'] = 'Middle Class'
        next_step = 'preferred_partner_family_class'

    elif step == 'preferred_partner_family_class':
        canonical_pcls = _to_canonical(text)
        low_pcls = canonical_pcls.lower()
        if 'any' in low_pcls or 'matter' in low_pcls or 'കുഴപ്പമില്ല' in text:
            data['preferred_partner_family_class'] = 'Any Family Class'
        elif 'upper' in low_pcls:
            data['preferred_partner_family_class'] = 'Upper Class'
        elif 'lower' in low_pcls:
            data['preferred_partner_family_class'] = 'Lower Class'
        else:
            data['preferred_partner_family_class'] = 'Middle Class'
        next_step = 'interests'

    elif step == 'interests':
        items = [x.strip() for x in re.split(r',|;|\band\b', text) if x.strip()]
        merged_raw = list(dict.fromkeys(chips + [i for i in items if i not in chips])) if chips else items
        canonical = list(dict.fromkeys(_to_canonical(x) for x in merged_raw))
        if not canonical:
            validation_error = (
                "ഒന്നോ രണ്ടോ ഇഷ്ടങ്ങളെങ്കിലും തിരഞ്ഞെടുക്കൂ!"
                if lang == 'ml'
                else "Pick at least one or two interests you love — it helps me find your wavelength!"
            )
        else:
            data['interest_tags'] = canonical[:8]
            data['interests'] = ', '.join(data['interest_tags'])
            next_step = 'favorite_movie'

    elif step == 'favorite_movie':
        if len(text) < 2:
            validation_error = (
                "നിങ്ങൾക്ക് ഇഷ്ടപ്പെട്ട ഒരു സിനിമയുടെ പേര് പറയൂ!"
                if lang == 'ml'
                else "Drop the name of any movie you really love!"
            )
        else:
            data['favorite_movie'] = text.title() if text.isascii() else text
            next_step = 'favorite_color'

    elif step == 'favorite_color':
        data['favorite_color'] = _to_canonical(text)
        next_step = 'weekend_vibe'

    elif step == 'weekend_vibe':
        data['weekend_vibe'] = _to_canonical(text)
        next_step = 'loved_most'

    elif step == 'loved_most':
        if len(text) < 2:
            validation_error = (
                "ജീവിതത്തിൽ നിങ്ങൾ ഏറ്റവും സ്നേഹിക്കുന്ന വ്യക്തി ആരാണെന്ന് പറയൂ!"
                if lang == 'ml'
                else "Share who means the most to you in your life!"
            )
        else:
            data['loved_most'] = _to_canonical(text)
            next_step = 'first_partner_place'

    elif step == 'first_partner_place':
        if len(text) < 2:
            validation_error = (
                "ആദ്യമായി ഒരുമിച്ച് പോകാൻ ഇഷ്ടമുള്ള ഒരു സ്ഥലം പറയൂ!"
                if lang == 'ml'
                else "Tell me any place you'd love to visit together first!"
            )
        else:
            data['first_partner_place'] = _to_canonical(text)
            next_step = 'mind_conflict'

    elif step == 'mind_conflict':
        data['communication_style'] = _to_canonical(text)
        next_step = 'mind_social'

    elif step == 'mind_social':
        canonical_soc = _to_canonical(text)
        low = canonical_soc.lower()
        if 'introvert' in low or 'ഇൻട്രോവേർട്ട്' in text:
            data['social_battery'] = 'Introvert'
        elif 'extrovert' in low or 'എക്സ്‌ട്രോവേർട്ട്' in text:
            data['social_battery'] = 'Extrovert'
        else:
            data['social_battery'] = 'Ambivert'
        next_step = 'mind_love_language'

    elif step == 'mind_love_language':
        data['love_language'] = _to_canonical(text)
        next_step = 'mind_values'

    elif step == 'mind_values':
        raw_vals = chips if chips else [v.strip() for v in re.split(r',|;', text) if v.strip()]
        vals = list(dict.fromkeys(_to_canonical(v) for v in raw_vals))
        data['core_values'] = vals[:5] if vals else ['Empathy & Kindness']
        next_step = 'mind_green_flag'

    elif step == 'mind_green_flag':
        if len(text) < 3:
            validation_error = (
                "മടിക്കാതെ പറയൂ — നിങ്ങൾക്ക് പെട്ടെന്ന് വിശ്വാസം തോന്നുന്ന ഒരു ചെറിയ നല്ല ഗുണം എന്താണ്?"
                if lang == 'ml'
                else "Ooh don't hold back — share even one tiny mindset habit that wins your trust!"
            )
        else:
            data['green_flag_note'] = text
            next_step = 'partner_key_quality'

    elif step == 'partner_key_quality':
        if len(text) < 2:
            validation_error = (
                "പങ്കാളിക്ക് ഉണ്ടായിരിക്കേണ്ട ഏറ്റവും പ്രധാന ഗുണം പറയൂ!"
                if lang == 'ml'
                else "Tell me the main quality you think your life partner should have!"
            )
        else:
            data['partner_key_quality'] = _to_canonical(text)
            next_step = 'partner_top3_qualities'

    elif step == 'partner_top3_qualities':
        age_range = re.search(r'\b(1[89]|[2-5][0-9])\s*(?:-|to|–)\s*(1[89]|[2-6][0-9])\b', text)
        if age_range:
            a1, a2 = int(age_range.group(1)), int(age_range.group(2))
            data['preferred_age_min'] = min(a1, a2)
            data['preferred_age_max'] = max(a1, a2)
        else:
            base_age = data.get('age') or 27
            data['preferred_age_min'] = max(21, base_age - 4)
            data['preferred_age_max'] = min(60, base_age + 5)

        raw_q = chips if chips else [
            q.strip() for q in re.split(r',|;', re.sub(r'\d+\s*(?:-|to|–)\s*\d+', '', text)) if q.strip()
        ]
        qualities = list(dict.fromkeys(_to_canonical(q) for q in raw_q if q.strip()))
        if len(qualities) < 3 and not age_range:
            # Ensure at least 3 qualities when user explicitly picks fewer
            if len(qualities) < 1:
                validation_error = (
                    "നിങ്ങളുടെ പങ്കാളിക്ക് വേണ്ട 3 പ്രധാന ഗുണങ്ങൾ തിരഞ്ഞെടുക്കൂ!"
                    if lang == 'ml'
                    else "Please pick or type 3 important qualities your life partner must need!"
                )
        if not validation_error:
            top3 = qualities[:3] if len(qualities) >= 3 else list(
                dict.fromkeys(qualities + [data.get('partner_key_quality', 'Kindness'), 'Honesty', 'Emotional Maturity'])
            )[:3]
            merged_pref = list(dict.fromkeys(([data.get('partner_key_quality')] if data.get('partner_key_quality') else []) + top3 + qualities))
            data['partner_top3_qualities'] = top3
            data['preferred_partner_qualities'] = merged_pref[:6]
            data['preferred_partner_notes'] = text
            data['mind_archetype'] = _derive_mind_archetype(data)
            next_step = 'completed'

    else:
        next_step = 'completed'

    if validation_error:
        session.extracted_data = data
        session.save()
        _sync_profile(session.user, data, completed=False)
        prompt = _prompt_for_step(step, data, lang=lang)
        return ChatMessage.objects.create(
            session=session,
            sender='brocai',
            content=validation_error,
            step_id=step,
            quick_replies=prompt['quick_replies'],
            input_mode=prompt['input_mode'],
        )

    session.extracted_data = data
    session.current_step = next_step

    if next_step == 'completed':
        session.completion_percent = 100
        session.is_completed = True
        session.save()
        _sync_profile(session.user, data, completed=True)
        archetype = data.get('mind_archetype') or 'The Warm Visionary'
        name = data.get('nickname') or ('സുഹൃത്തേ' if lang == 'ml' else 'friend')

        if lang == 'ml':
            ml_interests = [_to_display(i, 'ml') for i in (data.get('interest_tags') or [])[:3]]
            ml_top3 = [_to_display(q, 'ml') for q in (data.get('partner_top3_qualities') or [])]
            ml_place = _to_display(data.get('first_partner_place', ''), 'ml')
            summary_text = (
                f"അടിപൊളി {name}! നിങ്ങളുടെ സ്വകാര്യ ചോദ്യങ്ങളെല്ലാം ഒറ്റത്തവണയായി പൂർണ്ണമായി സേവ് ചെയ്തിട്ടുണ്ട് 🔒✨\n\n"
                f"നിങ്ങളുടെ BrocAi Mind Archetype: **{archetype}**\n"
                f"ഇഷ്ട സിനിമ: **{data.get('favorite_movie', '')}** | ഇഷ്ട നിറം: **{_to_display(data.get('favorite_color', ''), 'ml')}**\n"
                f"ആദ്യമായി ഒരുമിച്ച് പോകേണ്ട സ്ഥലം: **{ml_place}**\n"
                f"ഇഷ്ടങ്ങൾ: **{', '.join(ml_interests)}**\n"
                f"പങ്കാളിക്ക് വേണ്ട 3 പ്രധാന ഗുണങ്ങൾ: **{', '.join(ml_top3)}**.\n\n"
                "ഇനി താഴെ നിന്നും പ്രൊഫൈൽ ഫോട്ടോ ചേർത്ത് നിങ്ങളുടെ മാച്ചുകൾ കാണാം!"
            )
        else:
            summary_text = (
                f"Okay {name}, your one-time BrocAi onboarding is officially complete & saved 🔒✨\n\n"
                f"Your Mind Archetype: **{archetype}**\n"
                f"Favorite Movie: **{data.get('favorite_movie', '')}** · Favorite Color: **{data.get('favorite_color', '')}**\n"
                f"First Partner Trip: **{data.get('first_partner_place', '')}**\n"
                f"Top 3 Must-Have Partner Qualities: **{', '.join(data.get('partner_top3_qualities') or [])}**.\n\n"
                "You can add your profile picture right below and meet your mind-matched profiles!"
            )

        return ChatMessage.objects.create(
            session=session,
            sender='brocai',
            content=summary_text,
            step_id='completed',
            quick_replies=[],
            input_mode='completed',
        )

    session.completion_percent = _step_progress(next_step)
    session.save()
    _sync_profile(session.user, data, completed=False)
    prompt = _prompt_for_step(next_step, data, lang=lang)
    return ChatMessage.objects.create(
        session=session,
        sender='brocai',
        content=prompt['text'],
        step_id=next_step,
        quick_replies=prompt['quick_replies'],
        input_mode=prompt['input_mode'],
    )
