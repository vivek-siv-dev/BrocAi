import uuid
from datetime import timedelta
import ipaddress
import re
import socket
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from django.contrib.auth import authenticate, get_user_model
from django.utils import timezone
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, authentication_classes, parser_classes, permission_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response

from ai_matchmaker.matcher import compute_matches_for_profile, INTEREST_SYNONYMS
from .models import (
    UserProfile,
    Shortlist,
    ConnectionRequest,
    DirectMessage,
    AccountDeletionFeedback,
    SiteContent,
)
from .seed_data import ensure_sample_profiles
from .serializers import (
    UserProfileSerializer,
    ConnectionRequestSerializer,
    DirectMessageSerializer,
    AccountDeletionFeedbackSerializer,
    SiteContentSerializer,
)

User = get_user_model()


def _ensure_default_admin():
    """Ensure a staff admin account exists for testing and managing the Admin Panel."""
    if not User.objects.filter(is_staff=True).exists():
        admin_user = User.objects.create_superuser(
            username='admin@brocai.app',
            email='admin@brocai.app',
            password='admin123',
            first_name='BrocAi Admin',
        )
        UserProfile.objects.get_or_create(
            user=admin_user,
            defaults={'full_name': 'BrocAi Admin', 'nickname': 'Admin', 'is_prime': True},
        )


def _user_payload(user):
    return {
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'is_staff': user.is_staff,
    }


def _get_site_content():
    obj = SiteContent.objects.first()
    if not obj:
        obj = SiteContent.objects.create()
    return obj
def _get_or_create_profile(user):
    profile, _ = UserProfile.objects.get_or_create(
        user=user,
        defaults={
            'full_name': user.get_full_name() or user.username,
            'nickname': user.first_name or user.username,
        },
    )
    return profile


@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
def register_user(request):
    ensure_sample_profiles()
    _ensure_default_admin()
    email = (request.data.get('email') or '').strip().lower()
    username = (request.data.get('username') or email or '').strip()
    password = request.data.get('password') or ''
    name = (request.data.get('name') or '').strip()

    if not username or not password:
        return Response({'error': 'Email/username and password are required.'}, status=status.HTTP_400_BAD_REQUEST)
    if len(password) < 6:
        return Response({'error': 'Password must be at least 6 characters.'}, status=status.HTTP_400_BAD_REQUEST)
    if User.objects.filter(username__iexact=username).exists():
        return Response({'error': 'An account with this email or username already exists.'}, status=status.HTTP_400_BAD_REQUEST)

    user = User.objects.create_user(
        username=username,
        email=email or username,
        password=password,
        first_name=name.split(' ')[0] if name else '',
    )
    profile = UserProfile.objects.create(
        user=user,
        full_name=name,
        nickname=name.split(' ')[0] if name else '',
    )
    token, _ = Token.objects.get_or_create(user=user)
    return Response(
        {
            'token': token.key,
            'user': _user_payload(user),
            'profile': UserProfileSerializer(profile, context={'request': request}).data,
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
def login_user(request):
    ensure_sample_profiles()
    _ensure_default_admin()
    username = (request.data.get('username') or request.data.get('email') or '').strip()
    password = request.data.get('password') or ''
    user = authenticate(username=username, password=password)
    if not user and '@' in username:
        matched = User.objects.filter(email__iexact=username).first()
        if matched:
            user = authenticate(username=matched.username, password=password)

    if not user:
        return Response({'error': 'Invalid credentials. Please check your email and password.'}, status=status.HTTP_401_UNAUTHORIZED)

    profile = _get_or_create_profile(user)
    token, _ = Token.objects.get_or_create(user=user)
    return Response({
        'token': token.key,
        'user': _user_payload(user),
        'profile': UserProfileSerializer(profile, context={'request': request}).data,
    })


@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
def guest_session(request):
    """Create a fresh guest user session so visitors can chat with BrocAi immediately."""
    ensure_sample_profiles()
    _ensure_default_admin()
    guest_id = uuid.uuid4().hex[:8]
    username = f'friend_{guest_id}'
    user = User.objects.create_user(username=username, password=uuid.uuid4().hex)
    profile = UserProfile.objects.create(user=user, full_name='', nickname='')
    token, _ = Token.objects.get_or_create(user=user)
    return Response(
        {
            'token': token.key,
            'is_guest': True,
            'user': _user_payload(user),
            'profile': UserProfileSerializer(profile, context={'request': request}).data,
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(['GET', 'PATCH'])
@permission_classes([IsAuthenticated])
def me_profile(request):
    ensure_sample_profiles()
    profile = _get_or_create_profile(request.user)
    if request.method == 'GET':
        return Response({
            'user': _user_payload(request.user),
            'profile': UserProfileSerializer(profile, context={'request': request}).data,
        })

    allowed_fields = {'full_name', 'age', 'education', 'occupation'}
    disallowed = [key for key in request.data.keys() if key not in allowed_fields]
    if disallowed:
        return Response(
            {'error': 'Only name, age, qualification, and job can be edited on your profile.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    payload = {}
    if 'full_name' in request.data:
        name = str(request.data.get('full_name') or '').strip()
        if len(name) < 2:
            return Response({'error': 'Please enter a valid name (at least 2 characters).'}, status=status.HTTP_400_BAD_REQUEST)
        payload['full_name'] = name
        payload['nickname'] = name.split(' ')[0]

    if 'age' in request.data:
        try:
            age_val = int(request.data.get('age'))
        except (TypeError, ValueError):
            return Response({'error': 'Please enter a valid age between 18 and 80.'}, status=status.HTTP_400_BAD_REQUEST)
        if age_val < 18 or age_val > 80:
            return Response({'error': 'Age must be between 18 and 80.'}, status=status.HTTP_400_BAD_REQUEST)
        payload['age'] = age_val

    if 'education' in request.data:
        edu = str(request.data.get('education') or '').strip()
        if len(edu) < 2:
            return Response({'error': 'Please enter your qualification.'}, status=status.HTTP_400_BAD_REQUEST)
        payload['education'] = edu

    if 'occupation' in request.data:
        job = str(request.data.get('occupation') or '').strip()
        if len(job) < 2:
            return Response({'error': 'Please enter your job or occupation.'}, status=status.HTTP_400_BAD_REQUEST)
        payload['occupation'] = job

    serializer = UserProfileSerializer(profile, data=payload, partial=True, context={'request': request})
    if serializer.is_valid():
        serializer.save()
        if 'nickname' in payload and request.user:
            request.user.first_name = payload['nickname']
            request.user.save(update_fields=['first_name'])
        return Response({'profile': serializer.data})
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST', 'DELETE'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def me_avatar(request):
    """Upload or remove the authenticated user's profile picture."""
    profile = _get_or_create_profile(request.user)

    if request.method == 'DELETE':
        if profile.profile_picture:
            profile.profile_picture.delete(save=False)
            profile.profile_picture = None
            profile.save()
        return Response({'profile': UserProfileSerializer(profile, context={'request': request}).data})

    image = request.FILES.get('profile_picture') or request.FILES.get('file')
    if not image:
        return Response({'error': 'Please choose an image file to upload.'}, status=status.HTTP_400_BAD_REQUEST)

    allowed_types = {'image/jpeg', 'image/png', 'image/webp', 'image/gif', 'image/jpg'}
    content_type = (getattr(image, 'content_type', '') or '').lower()
    if content_type and content_type not in allowed_types:
        return Response({'error': 'Only JPG, PNG, WEBP, or GIF images are supported.'}, status=status.HTTP_400_BAD_REQUEST)
    if image.size > 5 * 1024 * 1024:
        return Response({'error': 'Image must be 5 MB or smaller.'}, status=status.HTTP_400_BAD_REQUEST)

    if profile.profile_picture:
        profile.profile_picture.delete(save=False)
    profile.profile_picture = image
    profile.save()
    return Response({'profile': UserProfileSerializer(profile, context={'request': request}).data})


@api_view(['GET'])
@permission_classes([AllowAny])
def sample_preview_profiles(request):
    """Public curated sample profiles for the landing page preview."""
    ensure_sample_profiles()
    samples = UserProfile.objects.filter(is_sample_profile=True)[:6]
    return Response({'profiles': UserProfileSerializer(samples, many=True, context={'request': request}).data})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def matches_list(request):
    ensure_sample_profiles()
    profile = _get_or_create_profile(request.user)
    ranked = compute_matches_for_profile(profile)

    serialized = []
    for item in ranked:
        serialized.append({
            'profile': UserProfileSerializer(item['profile'], context={'request': request}).data,
            'compatibility_score': item['compatibility_score'],
            'priority_tier': item['priority_tier'],
            'priority_badge': item['priority_badge'],
            'breakdown': item['breakdown'],
            'shared_interests': item['shared_interests'],
            'shared_values': item['shared_values'],
            'brocai_note': item['brocai_note'],
            'icebreakers': item['icebreakers'],
            'is_shortlisted': item['is_shortlisted'],
            'connection_id': item['connection_id'],
        })
    return Response({
        'my_profile': UserProfileSerializer(profile, context={'request': request}).data,
        'matches': serialized,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def liked_profiles_list(request):
    """Return all profiles liked by the current user with compatibility insights for easy selection."""
    ensure_sample_profiles()
    profile = _get_or_create_profile(request.user)
    ranked = compute_matches_for_profile(profile)
    liked_items = [item for item in ranked if item['is_shortlisted']]

    serialized = [
        {
            'profile': UserProfileSerializer(item['profile'], context={'request': request}).data,
            'compatibility_score': item['compatibility_score'],
            'priority_tier': item['priority_tier'],
            'priority_badge': item['priority_badge'],
            'breakdown': item['breakdown'],
            'shared_interests': item['shared_interests'],
            'shared_values': item['shared_values'],
            'brocai_note': item['brocai_note'],
            'icebreakers': item['icebreakers'],
            'is_shortlisted': True,
            'connection_id': item['connection_id'],
        }
        for item in liked_items
    ]
    return Response({'liked_profiles': serialized})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_shortlist(request, target_id):
    profile = _get_or_create_profile(request.user)
    target = UserProfile.objects.filter(id=target_id).first()
    if not target:
        return Response({'error': 'Profile not found.'}, status=status.HTTP_404_NOT_FOUND)

    existing = Shortlist.objects.filter(user_profile=profile, target_profile=target).first()
    if existing:
        existing.delete()
        return Response({'shortlisted': False, 'target_id': target_id})

    Shortlist.objects.create(user_profile=profile, target_profile=target)
    return Response({'shortlisted': True, 'target_id': target_id})


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def connections_view(request):
    profile = _get_or_create_profile(request.user)
    if request.method == 'GET':
        conns = ConnectionRequest.objects.filter(sender=profile) | ConnectionRequest.objects.filter(receiver=profile)
        conns = conns.order_by('-created_at').distinct()
        serializer = ConnectionRequestSerializer(conns, many=True, context={'request_profile': profile, 'request': request})
        return Response({'connections': serializer.data})

    target_id = request.data.get('target_id')
    icebreaker = (request.data.get('message') or '').strip()
    target = UserProfile.objects.filter(id=target_id).first()
    if not target:
        return Response({'error': 'Target profile not found.'}, status=status.HTTP_404_NOT_FOUND)

    conn = (
        ConnectionRequest.objects.filter(sender=profile, receiver=target).first()
        or ConnectionRequest.objects.filter(sender=target, receiver=profile).first()
    )
    if not conn:
        conn = ConnectionRequest.objects.create(
            sender=profile,
            receiver=target,
            status='accepted',
            icebreaker_message=icebreaker or f'Hey {target.display_name()}, BrocAi thought our minds would click!',
        )
        DirectMessage.objects.create(
            connection=conn,
            sender=profile,
            content=conn.icebreaker_message,
        )
        # Warm simulated reply from sample profiles so the user experiences live dialogue!
        if target.is_sample_profile:
            DirectMessage.objects.create(
                connection=conn,
                sender=target,
                content=f'Hey {profile.display_name()}! Lovely to connect — BrocAi actually mentioned your vibe too. Tell me, what has been the highlight of your week?',
            )

    serializer = ConnectionRequestSerializer(conn, context={'request_profile': profile, 'request': request})
    return Response({'connection': serializer.data}, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_direct_message(request, connection_id):
    profile = _get_or_create_profile(request.user)
    conn = ConnectionRequest.objects.filter(id=connection_id).first()
    if not conn or (conn.sender_id != profile.id and conn.receiver_id != profile.id):
        return Response({'error': 'Connection not found.'}, status=status.HTTP_404_NOT_FOUND)

    content = (request.data.get('content') or '').strip()
    if not content:
        return Response({'error': 'Message cannot be empty.'}, status=status.HTTP_400_BAD_REQUEST)

    # Enforce 1-day (24-hour) free chat window unless user has BrocAi Prime Membership
    if not profile.is_prime and timezone.now() > (conn.created_at + timedelta(hours=24)):
        return Response(
            {
                'error': 'Your 1-day free chat with this member has ended. Upgrade to BrocAi Prime Membership to keep connecting!',
                'requires_prime': True,
            },
            status=status.HTTP_402_PAYMENT_REQUIRED,
        )

    msg = DirectMessage.objects.create(connection=conn, sender=profile, content=content)
    other = conn.receiver if conn.sender_id == profile.id else conn.sender
    if other.is_sample_profile and conn.messages.count() <= 4:
        DirectMessage.objects.create(
            connection=conn,
            sender=other,
            content=f'That resonates so much, {profile.display_name()}! I really appreciate how thoughtfully you put that. Would love to keep getting to know each other over coffee or a longer chat.',
        )

    conn.refresh_from_db()
    return Response({
        'message': DirectMessageSerializer(msg, context={'request_profile': profile}).data,
        'connection': ConnectionRequestSerializer(conn, context={'request_profile': profile, 'request': request}).data,
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def upgrade_prime(request):
    """Activate BrocAi Prime Membership for unlimited member chatting."""
    profile = _get_or_create_profile(request.user)
    profile.is_prime = True
    profile.prime_activated_at = timezone.now()
    profile.save()
    return Response({
        'message': 'Welcome to BrocAi Prime Membership! Unlimited member chats are now unlocked.',
        'profile': UserProfileSerializer(profile, context={'request': request}).data,
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def delete_my_account(request):
    """Save deletion reason feedback for admin review and permanently delete user account."""
    profile = _get_or_create_profile(request.user)
    reason_code = request.data.get('reason_code') or 'other'
    valid_codes = dict(AccountDeletionFeedback.REASON_CHOICES)
    if reason_code not in valid_codes:
        reason_code = 'other'

    details = (request.data.get('details') or '').strip()
    if reason_code == 'other' and not details:
        return Response(
            {'error': 'Please share a brief reason when selecting "Other reasons".'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    AccountDeletionFeedback.objects.create(
        username=request.user.username,
        email=request.user.email,
        full_name=profile.full_name or profile.display_name(),
        gender=profile.gender,
        location=profile.location,
        mind_archetype=profile.mind_archetype,
        reason_code=reason_code,
        reason_label=valid_codes[reason_code],
        details=details,
    )

    user = request.user
    user.delete()
    return Response({
        'deleted': True,
        'message': 'Your account has been deleted and your feedback was saved for our team. Wishing you all the happiness ahead!',
    })


def _is_safe_public_url(raw_url):
    parsed = urlparse(raw_url)
    if parsed.scheme != 'https' or not parsed.hostname:
        return False
    host = parsed.hostname.lower()
    if host in ('localhost', '127.0.0.1', '::1'):
        return False
    try:
        ip = ipaddress.ip_address(socket.gethostbyname(host))
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
            return False
    except OSError:
        return False
    return True


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def import_social_bio(request):
    """Save social handles and extract interests/bio from pasted bio text or reachable public website metadata."""
    profile = _get_or_create_profile(request.user)
    links = dict(profile.social_links or {})
    for key in ('instagram', 'linkedin', 'website'):
        if key in request.data:
            links[key] = str(request.data.get(key) or '').strip()

    pasted_bio = (request.data.get('social_bio') or '').strip()
    website_url = links.get('website', '')
    fetched_note = ''

    if not pasted_bio and website_url:
        if _is_safe_public_url(website_url):
            try:
                req = Request(website_url, headers={'User-Agent': 'BrocAiBot/1.0'})
                with urlopen(req, timeout=4) as resp:
                    html = resp.read(65536).decode('utf-8', errors='ignore')
                meta_match = re.search(
                    r'<meta[^>]+(?:name=["\']description["\']|property=["\']og:description["\'])[^>]+content=["\']([^"\']+)["\']',
                    html,
                    flags=re.IGNORECASE,
                )
                title_match = re.search(r'<title[^>]*>([^<]+)</title>', html, flags=re.IGNORECASE)
                extracted_parts = []
                if title_match:
                    extracted_parts.append(title_match.group(1).strip())
                if meta_match:
                    extracted_parts.append(meta_match.group(1).strip())
                pasted_bio = ' — '.join(extracted_parts)
                fetched_note = 'Imported public website summary.' if pasted_bio else 'No public description meta tag found on website.'
            except Exception:
                fetched_note = 'Social links saved! Direct external fetch was unavailable—paste your bio text anytime to extract interests.'
        else:
            fetched_note = 'Social links saved! Only public HTTPS personal websites can be queried directly.'

    extracted_tags = []
    if pasted_bio:
        tokens = set(re.findall(r'[a-z]+', pasted_bio.lower()))
        cluster_labels = {
            'coffee': 'Coffee & Cafes',
            'travel': 'Mountain Travel',
            'music': 'Indie Music',
            'books': 'Books & Philosophy',
            'cinema': 'Cinema & Art',
            'cooking': 'Cooking',
            'fitness': 'Fitness & Yoga',
            'tech': 'Tech & Startups',
            'pets': 'Pets',
            'games': 'Board Games',
            'volunteering': 'Volunteering',
        }
        for cluster, words in INTEREST_SYNONYMS.items():
            if tokens & words and cluster in cluster_labels:
                extracted_tags.append(cluster_labels[cluster])

        merged_tags = list(dict.fromkeys((profile.interest_tags or []) + extracted_tags))[:10]
        if merged_tags:
            profile.interest_tags = merged_tags
            profile.interests = ', '.join(merged_tags)
        if not profile.bio:
            profile.bio = pasted_bio[:400]

    profile.social_links = links
    profile.save()
    return Response({
        'profile': UserProfileSerializer(profile, context={'request': request}).data,
        'extracted_interests': extracted_tags,
        'note': fetched_note or 'Social handles and bio insights saved to your profile!',
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def public_site_content(request):
    """Public live website copy & announcements configurable from Admin Panel."""
    return Response({'content': SiteContentSerializer(_get_site_content()).data})


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_overview(request):
    """Admin dashboard metrics, profiles, deletion feedback, connections, and site content."""
    ensure_sample_profiles()
    profiles = UserProfile.objects.all().order_by('-created_at')
    feedbacks = AccountDeletionFeedback.objects.all()
    connections = ConnectionRequest.objects.select_related('sender', 'receiver').order_by('-created_at')[:25]

    stats = {
        'total_profiles': profiles.count(),
        'registered_users': profiles.filter(is_sample_profile=False).count(),
        'sample_profiles': profiles.filter(is_sample_profile=True).count(),
        'completed_profiles': profiles.filter(onboarding_completed=True).count(),
        'prime_members': profiles.filter(is_prime=True).count(),
        'total_connections': ConnectionRequest.objects.count(),
        'total_messages': DirectMessage.objects.count(),
        'deletion_feedback_count': feedbacks.count(),
        'marriages_reported': feedbacks.filter(reason_code='matched_and_marrying').count(),
    }

    recent_activity = [
        {
            'id': c.id,
            'sender_name': c.sender.display_name(),
            'receiver_name': c.receiver.display_name(),
            'message_count': c.messages.count(),
            'created_at': c.created_at,
        }
        for c in connections
    ]

    return Response({
        'stats': stats,
        'profiles': UserProfileSerializer(profiles, many=True, context={'request': request}).data,
        'deletion_feedbacks': AccountDeletionFeedbackSerializer(feedbacks, many=True).data,
        'recent_activity': recent_activity,
        'site_content': SiteContentSerializer(_get_site_content()).data,
    })


@api_view(['PATCH', 'DELETE'])
@permission_classes([IsAdminUser])
def admin_manage_profile(request, profile_id):
    profile = UserProfile.objects.filter(id=profile_id).first()
    if not profile:
        return Response({'error': 'Profile not found.'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'DELETE':
        if profile.user and profile.user_id == request.user.id:
            return Response({'error': 'Cannot delete your own active admin account from here.'}, status=status.HTTP_400_BAD_REQUEST)
        user = profile.user
        profile.delete()
        if user:
            user.delete()
        return Response({'deleted': True, 'id': profile_id})

    serializer = UserProfileSerializer(profile, data=request.data, partial=True, context={'request': request})
    if serializer.is_valid():
        serializer.save()
        return Response({'profile': serializer.data})
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['PATCH'])
@permission_classes([IsAdminUser])
def admin_review_feedback(request, feedback_id):
    fb = AccountDeletionFeedback.objects.filter(id=feedback_id).first()
    if not fb:
        return Response({'error': 'Feedback record not found.'}, status=status.HTTP_404_NOT_FOUND)
    serializer = AccountDeletionFeedbackSerializer(fb, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response({'feedback': serializer.data})
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['PATCH'])
@permission_classes([IsAdminUser])
def admin_update_site_content(request):
    content = _get_site_content()
    serializer = SiteContentSerializer(content, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response({'site_content': serializer.data})
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
