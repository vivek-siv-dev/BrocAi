from django.conf import settings
from django.db import models


class UserProfile(models.Model):
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Non-binary', 'Non-binary'),
        ('Other', 'Other'),
    ]

    SEEKING_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Everyone', 'Everyone'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='profile',
    )
    full_name = models.CharField(max_length=120, blank=True, default='')
    nickname = models.CharField(max_length=80, blank=True, default='')
    age = models.PositiveIntegerField(null=True, blank=True)
    height = models.CharField(max_length=50, blank=True, default='')
    weight = models.CharField(max_length=50, blank=True, default='')
    skin_color = models.CharField(max_length=60, blank=True, default='')
    gender = models.CharField(max_length=20, choices=GENDER_CHOICES, blank=True, default='')
    seeking_gender = models.CharField(max_length=20, choices=SEEKING_CHOICES, default='Everyone')
    religion = models.CharField(max_length=80, blank=True, default='')
    prefer_caste = models.BooleanField(default=False)
    caste = models.CharField(max_length=100, blank=True, default='')
    location = models.CharField(max_length=120, blank=True, default='')
    relocation_openness = models.CharField(max_length=80, blank=True, default='Open to the right city')
    education = models.CharField(max_length=150, blank=True, default='')
    occupation = models.CharField(max_length=120, blank=True, default='')
    tagline = models.CharField(max_length=180, blank=True, default='')
    bio = models.TextField(blank=True, default='')
    avatar_color = models.CharField(max_length=20, blank=True, default='#352052')
    avatar_emoji = models.CharField(max_length=16, blank=True, default='✨')
    profile_picture = models.ImageField(upload_to='profile_pictures/', null=True, blank=True)

    # Interests & lifestyle
    interests = models.TextField(blank=True, default='')
    interest_tags = models.JSONField(default=list, blank=True)
    weekend_vibe = models.CharField(max_length=200, blank=True, default='')

    # Mind & emotional intelligence profile
    mind_archetype = models.CharField(max_length=100, blank=True, default='')
    communication_style = models.CharField(max_length=150, blank=True, default='')
    social_battery = models.CharField(max_length=80, blank=True, default='')
    life_pace = models.CharField(max_length=100, blank=True, default='')
    love_language = models.CharField(max_length=120, blank=True, default='')
    core_values = models.JSONField(default=list, blank=True)
    green_flag_note = models.TextField(blank=True, default='')

    # Personal favorites & heart connection
    favorite_movie = models.CharField(max_length=160, blank=True, default='')
    favorite_color = models.CharField(max_length=80, blank=True, default='')
    loved_most = models.CharField(max_length=180, blank=True, default='')
    first_partner_place = models.CharField(max_length=180, blank=True, default='')

    # Family details & class
    FAMILY_CLASS_CHOICES = [
        ('Upper Class', 'Upper Class'),
        ('Middle Class', 'Middle Class'),
        ('Lower Class', 'Lower Class'),
    ]
    family_members_count = models.CharField(max_length=120, blank=True, default='')
    parents_jobs = models.CharField(max_length=200, blank=True, default='')
    family_class = models.CharField(max_length=30, choices=FAMILY_CLASS_CHOICES, blank=True, default='')
    preferred_partner_family_class = models.CharField(max_length=40, blank=True, default='')

    # Membership
    is_prime = models.BooleanField(default=False)
    prime_activated_at = models.DateTimeField(null=True, blank=True)

    # Social handles / imported bio
    social_links = models.JSONField(default=dict, blank=True)

    # Partner preferences
    partner_key_quality = models.CharField(max_length=160, blank=True, default='')
    partner_top3_qualities = models.JSONField(default=list, blank=True)
    preferred_partner_qualities = models.JSONField(default=list, blank=True)
    preferred_partner_notes = models.TextField(blank=True, default='')
    preferred_age_min = models.PositiveIntegerField(default=21)
    preferred_age_max = models.PositiveIntegerField(default=36)

    onboarding_completed = models.BooleanField(default=False)
    is_sample_profile = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def display_name(self):
        return self.nickname or self.full_name or (self.user.username if self.user else 'Friend')

    def __str__(self):
        return self.full_name or self.display_name()


class Shortlist(models.Model):
    user_profile = models.ForeignKey(
        UserProfile, on_delete=models.CASCADE, related_name='shortlisted_targets'
    )
    target_profile = models.ForeignKey(
        UserProfile, on_delete=models.CASCADE, related_name='shortlisted_by'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user_profile', 'target_profile')

    def __str__(self):
        return f'{self.user_profile} -> {self.target_profile}'


class ConnectionRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
    ]

    sender = models.ForeignKey(
        UserProfile, on_delete=models.CASCADE, related_name='sent_connections'
    )
    receiver = models.ForeignKey(
        UserProfile, on_delete=models.CASCADE, related_name='received_connections'
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='accepted')
    icebreaker_message = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('sender', 'receiver')

    def __str__(self):
        return f'{self.sender} <-> {self.receiver} ({self.status})'


class DirectMessage(models.Model):
    connection = models.ForeignKey(
        ConnectionRequest, on_delete=models.CASCADE, related_name='messages'
    )
    sender = models.ForeignKey(
        UserProfile, on_delete=models.CASCADE, related_name='sent_messages'
    )
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f'{self.sender}: {self.content[:30]}'


class AccountDeletionFeedback(models.Model):
    REASON_CHOICES = [
        ('matched_and_marrying', 'Got a match from BrocAi and proceeding to marry'),
        ('taking_break', 'Taking a break from matrimonial search'),
        ('privacy_concerns', 'Privacy or personal preference'),
        ('other', 'Other reasons'),
    ]

    username = models.CharField(max_length=150, blank=True, default='')
    email = models.CharField(max_length=254, blank=True, default='')
    full_name = models.CharField(max_length=120, blank=True, default='')
    gender = models.CharField(max_length=20, blank=True, default='')
    location = models.CharField(max_length=120, blank=True, default='')
    mind_archetype = models.CharField(max_length=100, blank=True, default='')
    reason_code = models.CharField(max_length=40, choices=REASON_CHOICES, default='other')
    reason_label = models.CharField(max_length=200, blank=True, default='')
    details = models.TextField(blank=True, default='')
    is_reviewed = models.BooleanField(default=False)
    admin_note = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.full_name or self.username} ({self.reason_code})'


class SiteContent(models.Model):
    brand_tagline = models.CharField(
        max_length=160,
        default='NOT A BIO-DATA FORM · A FRIEND WHO GETS YOU',
    )
    hero_title = models.CharField(
        max_length=220,
        default='Chat like friends. Find someone whose mind clicks with yours.',
    )
    hero_subtitle = models.TextField(
        default='Skip boring 30-field forms. Have a warm 2-minute chat with BrocAi in English or മലയാളം—sharing your story, hobbies, mindset, and what you cherish in a partner.',
    )
    cta_primary_text = models.CharField(max_length=80, default='Start Free Friend Chat →')
    announcement_banner = models.CharField(max_length=240, blank=True, default='')
    step1_title = models.CharField(max_length=100, default='Talk to BrocAi Like a Friend')
    step1_desc = models.TextField(
        default='Share your name, age, city, qualification, and hobbies naturally in English or മലയാളം—no dull forms.',
    )
    step2_title = models.CharField(max_length=100, default='Answer Mind Questions')
    step2_desc = models.TextField(
        default='Explore how you handle disagreements, recharge your social battery, and trust a partner.',
    )
    step3_title = models.CharField(max_length=100, default='Meet Your Best Matches')
    step3_desc = models.TextField(
        default='Add your photo, see ranked Interest & Mind scores, and break the ice with BrocAi conversation starters.',
    )
    footer_text = models.CharField(
        max_length=200,
        default='Mindful Matrimony · English & മലയാളം · Web & Mobile',
    )
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return 'BrocAi Site Content'
