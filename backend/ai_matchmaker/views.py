import uuid
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from matrimonial.models import UserProfile
from matrimonial.seed_data import ensure_sample_profiles
from matrimonial.serializers import UserProfileSerializer
from .chat_engine import (
    start_or_resume_session,
    process_user_reply,
    switch_session_language,
)
from .models import ChatSession


def _serialize_session(session, request=None):
    messages = [
        {
            'id': m.id,
            'sender': m.sender,
            'content': m.content,
            'step_id': m.step_id,
            'quick_replies': m.quick_replies,
            'input_mode': m.input_mode,
            'created_at': m.created_at,
        }
        for m in session.messages.all()
    ]
    profile = getattr(session.user, 'profile', None) if session.user else None
    return {
        'session_token': session.session_token,
        'language': session.language or 'en',
        'current_step': session.current_step,
        'completion_percent': session.completion_percent,
        'is_completed': session.is_completed,
        'extracted_data': session.extracted_data,
        'messages': messages,
        'profile': UserProfileSerializer(profile, context={'request': request}).data if profile else None,
    }


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def start_interview(request):
    """Stateful BrocAi conversational friend onboarding endpoint."""
    ensure_sample_profiles()
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    requested_lang = request.query_params.get('lang') or request.data.get('language')
    lang = 'ml' if requested_lang == 'ml' else 'en'

    session, created = ChatSession.objects.get_or_create(
        user=request.user,
        defaults={'session_token': uuid.uuid4().hex, 'language': lang},
    )

    if created and profile.full_name:
        session.extracted_data = {
            'full_name': profile.full_name,
            'nickname': profile.nickname or profile.full_name.split(' ')[0],
        }
        session.current_step = 'gender_seeking'
        session.completion_percent = 8
        session.save()

    start_or_resume_session(session)

    if request.method == 'GET':
        if requested_lang in ('en', 'ml') and session.language != requested_lang:
            switch_session_language(session, requested_lang)
        return Response(_serialize_session(session, request))

    if requested_lang in ('en', 'ml') and session.language != requested_lang:
        session.language = requested_lang
        session.save()

    if session.is_completed or profile.onboarding_completed:
        return Response(
            {'error': 'Your personal questions are already completed. BrocAi only asks them once when you create your profile.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    answer = request.data.get('answer', '')
    selected_chips = request.data.get('selected_chips') or []
    if not str(answer).strip() and not selected_chips:
        return Response(
            {'error': 'Say something or pick an option so BrocAi can reply!'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    process_user_reply(session, answer, selected_chips=selected_chips)
    session.refresh_from_db()
    return Response(_serialize_session(session, request))


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def set_language(request):
    """Switch BrocAi chat language between English ('en') and Malayalam ('ml')."""
    lang = request.data.get('language', 'en')
    if lang not in ('en', 'ml'):
        return Response(
            {'error': "Supported languages are 'en' (English) and 'ml' (Malayalam)."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    session, _ = ChatSession.objects.get_or_create(
        user=request.user,
        defaults={'session_token': uuid.uuid4().hex, 'language': lang},
    )
    start_or_resume_session(session)
    switch_session_language(session, lang)
    session.refresh_from_db()
    return Response(_serialize_session(session, request))


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def reset_interview(request):
    """Allow restarting only BEFORE the profile onboarding has been completed."""
    profile = getattr(request.user, 'profile', None)
    requested_lang = request.data.get('language')
    session = ChatSession.objects.filter(user=request.user).first()
    if (session and session.is_completed) or (profile and profile.onboarding_completed):
        return Response(
            {'error': 'Personal questions can only be answered once when joining BrocAi.'},
            status=status.HTTP_403_FORBIDDEN,
        )
    if session:
        session.messages.all().delete()
        session.current_step = 'name'
        session.extracted_data = {}
        session.completion_percent = 0
        session.is_completed = False
        if requested_lang in ('en', 'ml'):
            session.language = requested_lang
        session.save()
    else:
        session = ChatSession.objects.create(
            user=request.user,
            session_token=uuid.uuid4().hex,
            language='ml' if requested_lang == 'ml' else 'en',
        )
    start_or_resume_session(session)
    return Response(_serialize_session(session))
