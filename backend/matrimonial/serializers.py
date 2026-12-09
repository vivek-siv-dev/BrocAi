from datetime import timedelta
from django.utils import timezone
from rest_framework import serializers
from .models import (
    UserProfile,
    Shortlist,
    ConnectionRequest,
    DirectMessage,
    AccountDeletionFeedback,
    SiteContent,
)


class UserProfileSerializer(serializers.ModelSerializer):
    display_name = serializers.SerializerMethodField()
    profile_picture_url = serializers.SerializerMethodField()

    class Meta:
        model = UserProfile
        fields = [
            'id',
            'full_name',
            'nickname',
            'display_name',
            'age',
            'height',
            'weight',
            'skin_color',
            'gender',
            'seeking_gender',
            'religion',
            'prefer_caste',
            'caste',
            'location',
            'relocation_openness',
            'education',
            'occupation',
            'tagline',
            'bio',
            'avatar_color',
            'avatar_emoji',
            'profile_picture_url',
            'interests',
            'interest_tags',
            'weekend_vibe',
            'mind_archetype',
            'communication_style',
            'social_battery',
            'life_pace',
            'love_language',
            'core_values',
            'green_flag_note',
            'favorite_movie',
            'favorite_color',
            'loved_most',
            'first_partner_place',
            'family_members_count',
            'parents_jobs',
            'family_class',
            'preferred_partner_family_class',
            'is_prime',
            'social_links',
            'partner_key_quality',
            'partner_top3_qualities',
            'preferred_partner_qualities',
            'preferred_partner_notes',
            'preferred_age_min',
            'preferred_age_max',
            'onboarding_completed',
            'is_sample_profile',
            'created_at',
        ]
        read_only_fields = ['id', 'is_sample_profile', 'created_at']

    def get_display_name(self, obj):
        return obj.display_name()

    def get_profile_picture_url(self, obj):
        if not obj.profile_picture:
            return None
        request = self.context.get('request')
        url = obj.profile_picture.url
        return request.build_absolute_uri(url) if request else url


class DirectMessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.SerializerMethodField()
    is_mine = serializers.SerializerMethodField()

    class Meta:
        model = DirectMessage
        fields = ['id', 'sender', 'sender_name', 'is_mine', 'content', 'created_at']

    def get_sender_name(self, obj):
        return obj.sender.display_name()

    def get_is_mine(self, obj):
        request_profile = self.context.get('request_profile')
        return bool(request_profile and obj.sender_id == request_profile.id)


class ConnectionRequestSerializer(serializers.ModelSerializer):
    target_profile = serializers.SerializerMethodField()
    messages = DirectMessageSerializer(many=True, read_only=True)
    chat_expires_at = serializers.SerializerMethodField()
    remaining_seconds = serializers.SerializerMethodField()
    is_chat_expired = serializers.SerializerMethodField()
    requires_prime = serializers.SerializerMethodField()

    class Meta:
        model = ConnectionRequest
        fields = [
            'id',
            'status',
            'icebreaker_message',
            'target_profile',
            'messages',
            'chat_expires_at',
            'remaining_seconds',
            'is_chat_expired',
            'requires_prime',
            'created_at',
        ]

    def get_target_profile(self, obj):
        request_profile = self.context.get('request_profile')
        other = obj.receiver if request_profile and obj.sender_id == request_profile.id else obj.sender
        return UserProfileSerializer(other, context=self.context).data

    def get_chat_expires_at(self, obj):
        return obj.created_at + timedelta(hours=24)

    def get_remaining_seconds(self, obj):
        request_profile = self.context.get('request_profile')
        if request_profile and request_profile.is_prime:
            return None
        expires = obj.created_at + timedelta(hours=24)
        diff = int((expires - timezone.now()).total_seconds())
        return max(0, diff)

    def get_is_chat_expired(self, obj):
        request_profile = self.context.get('request_profile')
        if request_profile and request_profile.is_prime:
            return False
        return timezone.now() > (obj.created_at + timedelta(hours=24))

    def get_requires_prime(self, obj):
        return self.get_is_chat_expired(obj)


class AccountDeletionFeedbackSerializer(serializers.ModelSerializer):
    class Meta:
        model = AccountDeletionFeedback
        fields = [
            'id',
            'username',
            'email',
            'full_name',
            'gender',
            'location',
            'mind_archetype',
            'reason_code',
            'reason_label',
            'details',
            'is_reviewed',
            'admin_note',
            'created_at',
        ]


class SiteContentSerializer(serializers.ModelSerializer):
    class Meta:
        model = SiteContent
        fields = [
            'id',
            'brand_tagline',
            'hero_title',
            'hero_subtitle',
            'cta_primary_text',
            'announcement_banner',
            'step1_title',
            'step1_desc',
            'step2_title',
            'step2_desc',
            'step3_title',
            'step3_desc',
            'footer_text',
            'updated_at',
        ]
