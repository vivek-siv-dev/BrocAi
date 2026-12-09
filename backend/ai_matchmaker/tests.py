import io
import tempfile
from datetime import timedelta
from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient
from matrimonial.models import ConnectionRequest


class BrocAiEndToEndTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_full_friend_onboarding_lock_and_matching_flow(self):
        # 1. Register a user
        reg = self.client.post(
            '/api/auth/register/',
            {'email': 'kiran@brocai.app', 'password': 'password123', 'name': 'Kiran Verma'},
            format='json',
        )
        self.assertEqual(reg.status_code, 201)
        token = reg.data['token']
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token}')

        # 2. Start BrocAi chat (name is pre-filled from registration, so step starts at gender_seeking)
        start = self.client.get('/api/ai/start/')
        self.assertEqual(start.status_code, 200)
        self.assertEqual(start.data['current_step'], 'gender_seeking')

        steps = [
            {'answer': 'I’m a Man looking for a Woman'},
            {'answer': '28, Bengaluru'},
            {'answer': "5'10\""},
            {'answer': '72 kg'},
            {'answer': 'Wheatish'},
            {'answer': 'Hindu'},
            {'answer': 'Yes, caste matters to me'},
            {'answer': 'Nair'},
            {'answer': 'B.Tech CS, Software Architect'},
            {'answer': '4 members (Parents and 1 sister)'},
            {'answer': 'Father: Engineer, Mother: Teacher'},
            {'answer': 'Middle Class'},
            {'answer': 'Upper Class'},
            {'selected_chips': ['Coffee & Cafes', 'Books & Philosophy', 'Mountain Travel']},
            {'answer': 'Interstellar'},
            {'answer': 'Royal Plum'},
            {'answer': 'Slow coffee & deep conversation'},
            {'answer': 'My Parents'},
            {'answer': 'Misty Hills (Munnar / Wayanad)'},
            {'answer': 'Talk it out calmly right away'},
            {'answer': 'Ambivert — love people, need quiet recharge'},
            {'answer': 'Deep conversations'},
            {'selected_chips': ['Empathy & Kindness', 'Intellectual Curiosity']},
            {'answer': 'Listening carefully and being warm to strangers'},
            {'answer': 'Emotional Maturity'},
            {'answer': '24-30', 'selected_chips': ['Kindness', 'Honesty', 'Sense of Humor']},
        ]

        res = None
        for payload in steps:
            res = self.client.post('/api/ai/start/', payload, format='json')
            self.assertEqual(res.status_code, 200)

        self.assertTrue(res.data['is_completed'])
        self.assertEqual(res.data['completion_percent'], 100)
        self.assertTrue(res.data['profile']['onboarding_completed'])
        self.assertEqual(res.data['profile']['height'], "5'10\"")
        self.assertEqual(res.data['profile']['weight'], '72 kg')
        self.assertEqual(res.data['profile']['skin_color'], 'Wheatish')
        self.assertEqual(res.data['profile']['religion'], 'Hindu')
        self.assertTrue(res.data['profile']['prefer_caste'])
        self.assertEqual(res.data['profile']['caste'], 'Nair')
        self.assertEqual(res.data['profile']['family_members_count'], '4 members (Parents and 1 sister)')
        self.assertEqual(res.data['profile']['parents_jobs'], 'Father: Engineer, Mother: Teacher')
        self.assertEqual(res.data['profile']['family_class'], 'Middle Class')
        self.assertEqual(res.data['profile']['preferred_partner_family_class'], 'Upper Class')
        self.assertEqual(res.data['profile']['favorite_movie'], 'Interstellar')
        self.assertEqual(res.data['profile']['favorite_color'], 'Royal Plum')
        self.assertEqual(res.data['profile']['loved_most'], 'My Parents')
        self.assertEqual(res.data['profile']['first_partner_place'], 'Misty Hills (Munnar / Wayanad)')
        self.assertEqual(res.data['profile']['partner_key_quality'], 'Emotional Maturity')
        self.assertEqual(len(res.data['profile']['partner_top3_qualities']), 3)

        # Verify one-time lock: cannot re-answer or reset once profile is completed
        blocked_reply = self.client.post('/api/ai/start/', {'answer': 'New answer'}, format='json')
        self.assertEqual(blocked_reply.status_code, 400)
        blocked_reset = self.client.post('/api/ai/reset/')
        self.assertEqual(blocked_reset.status_code, 403)

        # 3. Fetch ranked matches — strictly opposite/selected gender ('Female') & includes family_class breakdown
        matches_res = self.client.get('/api/matrimonial/matches/')
        self.assertEqual(matches_res.status_code, 200)
        matches = matches_res.data['matches']
        self.assertGreaterEqual(len(matches), 5)
        rank_keys = [(m['priority_tier'], m['compatibility_score']) for m in matches]
        self.assertEqual(rank_keys, sorted(rank_keys, reverse=True))
        # Users preferring Nair caste see Nair Hindu matches ranked first
        self.assertEqual(matches[0]['profile']['caste'], 'Nair')
        self.assertEqual(matches[0]['profile']['religion'], 'Hindu')
        for m in matches:
            self.assertEqual(m['profile']['gender'], 'Female')
            self.assertIn('family_class', m['breakdown'])

        top = matches[0]
        self.assertIn('brocai_note', top)

        # 4. Shortlist & connect with top match (1-day chat limit + Prime upgrade)
        target_id = top['profile']['id']
        sl = self.client.post(f'/api/matrimonial/shortlist/{target_id}/')
        self.assertEqual(sl.status_code, 200)
        self.assertTrue(sl.data['shortlisted'])

        liked_res = self.client.get('/api/matrimonial/liked/')
        self.assertEqual(liked_res.status_code, 200)
        self.assertEqual(len(liked_res.data['liked_profiles']), 1)
        self.assertEqual(liked_res.data['liked_profiles'][0]['profile']['id'], target_id)

        conn = self.client.post(
            '/api/matrimonial/connections/',
            {'target_id': target_id, 'message': 'Hey! Loved your bookshop & coffee vibe.'},
            format='json',
        )
        self.assertEqual(conn.status_code, 201)
        conn_id = conn.data['connection']['id']
        self.assertFalse(conn.data['connection']['is_chat_expired'])

        msg = self.client.post(
            f'/api/matrimonial/connections/{conn_id}/message/',
            {'content': 'Coffee this weekend sounds great!'},
            format='json',
        )
        self.assertEqual(msg.status_code, 200)
        self.assertGreaterEqual(len(msg.data['connection']['messages']), 3)

        # Simulate 25 hours passing -> 1-day free chat expires and requires Prime membership
        ConnectionRequest.objects.filter(id=conn_id).update(created_at=timezone.now() - timedelta(hours=25))
        expired_msg = self.client.post(
            f'/api/matrimonial/connections/{conn_id}/message/',
            {'content': 'Still there?'},
            format='json',
        )
        self.assertEqual(expired_msg.status_code, 402)
        self.assertTrue(expired_msg.data['requires_prime'])

        # Activate Prime membership -> unlimited chat unlocked
        prime = self.client.post('/api/matrimonial/prime/upgrade/')
        self.assertEqual(prime.status_code, 200)
        self.assertTrue(prime.data['profile']['is_prime'])

        unlocked_msg = self.client.post(
            f'/api/matrimonial/connections/{conn_id}/message/',
            {'content': 'Now chatting as a Prime member!'},
            format='json',
        )
        self.assertEqual(unlocked_msg.status_code, 200)

    def test_guest_session_and_reset_before_completion(self):
        guest = self.client.post('/api/auth/guest/')
        self.assertEqual(guest.status_code, 201)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {guest.data['token']}")

        start = self.client.get('/api/ai/start/')
        self.assertEqual(start.status_code, 200)
        self.assertEqual(start.data['current_step'], 'name')

        reply = self.client.post('/api/ai/start/', {'answer': 'My name is Maya'}, format='json')
        self.assertEqual(reply.status_code, 200)
        self.assertEqual(reply.data['extracted_data']['nickname'], 'Maya')

        # Reset works while still incomplete
        reset = self.client.post('/api/ai/reset/')
        self.assertEqual(reset.status_code, 200)
        self.assertEqual(reset.data['current_step'], 'name')

    def test_malayalam_chat_language_switch_and_matching(self):
        guest = self.client.post('/api/auth/guest/')
        self.assertEqual(guest.status_code, 201)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {guest.data['token']}")

        start = self.client.get('/api/ai/start/')
        self.assertEqual(start.status_code, 200)
        self.assertEqual(start.data['language'], 'en')

        # Switch to Malayalam before replying
        ml = self.client.post('/api/ai/language/', {'language': 'ml'}, format='json')
        self.assertEqual(ml.status_code, 200)
        self.assertEqual(ml.data['language'], 'ml')
        self.assertIn('BrocAi', ml.data['messages'][-1]['content'])
        self.assertIn('പേര്', ml.data['messages'][-1]['content'])

        # Answer in Malayalam up to favorite_movie
        self.client.post('/api/ai/start/', {'answer': 'നിഖിൽ'}, format='json')
        self.client.post(
            '/api/ai/start/',
            {'selected_chips': ['ഞാൻ ഒരു പുരുഷനാണ്, സ്ത്രീയെ അന്വേഷിക്കുന്നു']},
            format='json',
        )
        self.client.post('/api/ai/start/', {'answer': '28, കൊച്ചി'}, format='json')
        self.client.post('/api/ai/start/', {'answer': "5'9\""}, format='json')
        self.client.post('/api/ai/start/', {'answer': '70 kg'}, format='json')
        self.client.post('/api/ai/start/', {'selected_chips': ['ഗോതമ്പ് നിറം (Wheatish)']}, format='json')
        self.client.post('/api/ai/start/', {'selected_chips': ['ഹൈന്ദവം (Hindu)']}, format='json')
        self.client.post('/api/ai/start/', {'selected_chips': ['അതെ, ജാതി പരിഗണിക്കണം (Yes)']}, format='json')
        self.client.post('/api/ai/start/', {'selected_chips': ['Nair']}, format='json')
        self.client.post('/api/ai/start/', {'answer': 'B.Tech, Product Designer'}, format='json')
        self.client.post('/api/ai/start/', {'answer': '4 അംഗങ്ങൾ'}, format='json')
        self.client.post('/api/ai/start/', {'answer': 'അച്ഛൻ ബിസിനസ്സ്, അമ്മ ടീച്ചർ'}, format='json')
        self.client.post(
            '/api/ai/start/',
            {'selected_chips': ['മിഡിൽ ക്ലാസ് (Middle Class)']},
            format='json',
        )
        self.client.post(
            '/api/ai/start/',
            {'selected_chips': ['മിഡിൽ ക്ലാസ് (Middle Class)']},
            format='json',
        )

        r5 = self.client.post(
            '/api/ai/start/',
            {'selected_chips': ['കോഫിയും കഫേകളും', 'മലയാത്രയും ട്രാവലും'], 'language': 'ml'},
            format='json',
        )
        self.assertEqual(r5.status_code, 200)
        self.assertEqual(r5.data['current_step'], 'favorite_movie')
        self.assertIn('കോഫിയും കഫേകളും', r5.data['messages'][-1]['content'])
        self.assertIn('സിനിമ', r5.data['messages'][-1]['content'])

    @override_settings(MEDIA_ROOT=tempfile.mkdtemp())
    def test_profile_picture_upload_and_delete(self):
        guest = self.client.post('/api/auth/guest/')
        self.assertEqual(guest.status_code, 201)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {guest.data['token']}")

        buf = io.BytesIO()
        Image.new('RGB', (40, 40), color=(53, 32, 82)).save(buf, format='PNG')
        buf.seek(0)
        img_file = SimpleUploadedFile('avatar.png', buf.read(), content_type='image/png')

        upload = self.client.post('/api/auth/me/avatar/', {'profile_picture': img_file}, format='multipart')
        self.assertEqual(upload.status_code, 200)
        self.assertIsNotNone(upload.data['profile']['profile_picture_url'])
        self.assertIn('/media/profile_pictures/', upload.data['profile']['profile_picture_url'])

        deleted = self.client.delete('/api/auth/me/avatar/')
        self.assertEqual(deleted.status_code, 200)
        self.assertIsNone(deleted.data['profile']['profile_picture_url'])

    def test_delete_account_feedback_social_import_and_admin_panel(self):
        # Register a regular user, import social bio, then delete with marriage reason
        reg = self.client.post(
            '/api/auth/register/',
            {'email': 'meera_new@brocai.app', 'password': 'password123', 'name': 'Meera New'},
            format='json',
        )
        self.assertEqual(reg.status_code, 201)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {reg.data['token']}")

        soc = self.client.post(
            '/api/auth/me/social-import/',
            {
                'instagram': '@meera.travels',
                'social_bio': 'Coffee lover, mountain travel, and indie music!',
            },
            format='json',
        )
        self.assertEqual(soc.status_code, 200)
        self.assertIn('Coffee & Cafes', soc.data['extracted_interests'])

        # Delete account with 'matched_and_marrying' reason
        del_res = self.client.post(
            '/api/auth/me/delete/',
            {
                'reason_code': 'matched_and_marrying',
                'details': 'Met Aarav on BrocAi and getting married next month!',
            },
            format='json',
        )
        self.assertEqual(del_res.status_code, 200)
        self.assertTrue(del_res.data['deleted'])
        self.client.credentials()

        # Regular user cannot call admin overview; admin user can
        admin_login = self.client.post(
            '/api/auth/login/',
            {'email': 'admin@brocai.app', 'password': 'admin123'},
            format='json',
        )
        self.assertEqual(admin_login.status_code, 200)
        self.assertTrue(admin_login.data['user']['is_staff'])
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {admin_login.data['token']}")

        overview = self.client.get('/api/matrimonial/admin/overview/')
        self.assertEqual(overview.status_code, 200)
        self.assertEqual(overview.data['stats']['marriages_reported'], 1)
        fb_id = overview.data['deletion_feedbacks'][0]['id']

        rev = self.client.patch(
            f'/api/matrimonial/admin/feedback/{fb_id}/',
            {'is_reviewed': True, 'admin_note': 'Sent congratulations!'},
            format='json',
        )
        self.assertEqual(rev.status_code, 200)
        self.assertTrue(rev.data['feedback']['is_reviewed'])

        upd = self.client.patch(
            '/api/matrimonial/admin/site-content/',
            {'hero_title': 'Find Your True Mind Match Today'},
            format='json',
        )
        self.assertEqual(upd.status_code, 200)

        pub = self.client.get('/api/matrimonial/site-content/')
        self.assertEqual(pub.status_code, 200)
        self.assertEqual(pub.data['content']['hero_title'], 'Find Your True Mind Match Today')

    def test_religion_and_conditional_caste_branching_and_sorting(self):
        # User who selects "No, open to all castes" skips the caste question and sorts by religion first
        reg = self.client.post(
            '/api/auth/register/',
            {'email': 'abel@brocai.app', 'password': 'password123', 'name': 'Abel Mathew'},
            format='json',
        )
        self.assertEqual(reg.status_code, 201)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {reg.data['token']}")
        self.client.get('/api/ai/start/')

        for payload in [
            {'answer': 'I’m a Man looking for a Woman'},
            {'answer': '29, Kochi'},
            {'answer': "5'9\""},
            {'answer': '71 kg'},
            {'answer': 'Wheatish'},
            {'answer': 'Christian'},
        ]:
            res = self.client.post('/api/ai/start/', payload, format='json')
            self.assertEqual(res.status_code, 200)

        self.assertEqual(res.data['current_step'], 'prefer_caste')
        # Answer No -> must jump directly to qualification_work (skipping caste)
        no_res = self.client.post('/api/ai/start/', {'answer': 'No, open to all castes'}, format='json')
        self.assertEqual(no_res.status_code, 200)
        self.assertEqual(no_res.data['current_step'], 'qualification_work')
        self.assertFalse(no_res.data['profile']['prefer_caste'])
        self.assertEqual(no_res.data['profile']['caste'], '')

        # Complete onboarding
        for payload in [
            {'answer': 'MBA, Finance Lead'},
            {'answer': '4 members'},
            {'answer': 'Father: Business, Mother: Teacher'},
            {'answer': 'Middle Class'},
            {'answer': 'Middle Class'},
            {'selected_chips': ['Coffee & Cafes', 'Books & Philosophy']},
            {'answer': 'Before Sunrise'},
            {'answer': 'Ocean Blue'},
            {'answer': 'Slow coffee & deep conversation'},
            {'answer': 'My Parents'},
            {'answer': 'Cozy Rainy-Day Cafe'},
            {'answer': 'Talk it out calmly right away'},
            {'answer': 'Ambivert — love people, need quiet recharge'},
            {'answer': 'Deep conversations'},
            {'selected_chips': ['Empathy & Kindness', 'Honesty & Transparency']},
            {'answer': 'Listening gently'},
            {'answer': 'Honesty'},
            {'answer': '24-31', 'selected_chips': ['Honesty', 'Kindness', 'Family Values']},
        ]:
            done = self.client.post('/api/ai/start/', payload, format='json')
            self.assertEqual(done.status_code, 200)

        self.assertTrue(done.data['is_completed'])
        matches = self.client.get('/api/matrimonial/matches/').data['matches']
        self.assertGreaterEqual(len(matches), 5)
        # First match prioritizes same religion (Christian) for non-caste preference
        self.assertEqual(matches[0]['profile']['religion'], 'Christian')
        self.assertEqual(matches[0]['priority_badge'], 'Religion Priority')

    def test_restricted_profile_edit_allows_only_basic_fields(self):
        reg = self.client.post(
            '/api/auth/register/',
            {'email': 'ria@brocai.app', 'password': 'password123', 'name': 'Ria Joseph'},
            format='json',
        )
        self.assertEqual(reg.status_code, 201)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {reg.data['token']}")

        # Allowed: full_name, age, education, occupation
        ok_res = self.client.patch(
            '/api/auth/me/',
            {
                'full_name': 'Ria Ann Joseph',
                'age': 27,
                'education': 'MBA Finance',
                'occupation': 'Investment Analyst',
            },
            format='json',
        )
        self.assertEqual(ok_res.status_code, 200)
        self.assertEqual(ok_res.data['profile']['full_name'], 'Ria Ann Joseph')
        self.assertEqual(ok_res.data['profile']['nickname'], 'Ria')
        self.assertEqual(ok_res.data['profile']['age'], 27)
        self.assertEqual(ok_res.data['profile']['education'], 'MBA Finance')
        self.assertEqual(ok_res.data['profile']['occupation'], 'Investment Analyst')

        # Disallowed: trying to alter bio, religion, caste, or family_class via PATCH /auth/me/
        bad_res = self.client.patch(
            '/api/auth/me/',
            {'religion': 'Hindu', 'family_class': 'Upper Class'},
            format='json',
        )
        self.assertEqual(bad_res.status_code, 400)
