import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { BehaviorSubject, Observable, tap } from 'rxjs';
import { environment } from '../../environments/environment';

export interface UserProfile {
  id: number;
  full_name: string;
  nickname: string;
  display_name: string;
  age: number | null;
  height?: string;
  weight?: string;
  skin_color?: string;
  gender: string;
  seeking_gender: string;
  religion?: string;
  prefer_caste?: boolean;
  caste?: string;
  location: string;
  relocation_openness: string;
  education: string;
  occupation: string;
  tagline: string;
  bio: string;
  avatar_color: string;
  avatar_emoji: string;
  profile_picture_url?: string | null;
  interests: string;
  interest_tags: string[];
  weekend_vibe: string;
  mind_archetype: string;
  communication_style: string;
  social_battery: string;
  life_pace: string;
  love_language: string;
  core_values: string[];
  green_flag_note: string;
  favorite_movie?: string;
  favorite_color?: string;
  loved_most?: string;
  first_partner_place?: string;
  family_members_count?: string;
  parents_jobs?: string;
  family_class?: string;
  preferred_partner_family_class?: string;
  is_prime?: boolean;
  social_links?: { instagram?: string; linkedin?: string; website?: string };
  partner_key_quality?: string;
  partner_top3_qualities?: string[];
  preferred_partner_qualities: string[];
  preferred_partner_notes: string;
  preferred_age_min: number;
  preferred_age_max: number;
  onboarding_completed: boolean;
  is_sample_profile: boolean;
}

export interface ChatMessage {
  id: number;
  sender: 'brocai' | 'user';
  content: string;
  step_id: string;
  quick_replies: string[];
  input_mode: 'text' | 'chips' | 'multi_chips' | 'completed';
  created_at: string;
}

export interface ChatSessionState {
  session_token: string;
  language: 'en' | 'ml';
  current_step: string;
  completion_percent: number;
  is_completed: boolean;
  extracted_data: Record<string, unknown>;
  messages: ChatMessage[];
  profile: UserProfile | null;
}

export interface MatchBreakdown {
  interests: number;
  mindset: number;
  family_class: number;
  partner_fit: number;
  lifestyle: number;
}

export interface MatchItem {
  profile: UserProfile;
  compatibility_score: number;
  priority_tier?: number;
  priority_badge?: string;
  breakdown: MatchBreakdown;
  shared_interests: string[];
  shared_values: string[];
  brocai_note: string;
  icebreakers: string[];
  is_shortlisted: boolean;
  connection_id: number | null;
}

export interface DirectMessageItem {
  id: number;
  sender: number;
  sender_name: string;
  is_mine: boolean;
  content: string;
  created_at: string;
}

export interface ConnectionItem {
  id: number;
  status: string;
  icebreaker_message: string;
  target_profile: UserProfile;
  messages: DirectMessageItem[];
  chat_expires_at?: string;
  remaining_seconds?: number | null;
  is_chat_expired?: boolean;
  requires_prime?: boolean;
  created_at: string;
}

export interface SiteContent {
  id?: number;
  brand_tagline: string;
  hero_title: string;
  hero_subtitle: string;
  cta_primary_text: string;
  announcement_banner: string;
  step1_title: string;
  step1_desc: string;
  step2_title: string;
  step2_desc: string;
  step3_title: string;
  step3_desc: string;
  footer_text: string;
  updated_at?: string;
}

export interface DeletionFeedbackItem {
  id: number;
  username: string;
  email: string;
  full_name: string;
  gender: string;
  location: string;
  mind_archetype: string;
  reason_code: string;
  reason_label: string;
  details: string;
  is_reviewed: boolean;
  admin_note: string;
  created_at: string;
}

export interface AdminOverview {
  stats: {
    total_profiles: number;
    registered_users: number;
    sample_profiles: number;
    completed_profiles: number;
    prime_members: number;
    total_connections: number;
    total_messages: number;
    deletion_feedback_count: number;
    marriages_reported: number;
  };
  profiles: UserProfile[];
  deletion_feedbacks: DeletionFeedbackItem[];
  recent_activity: Array<{
    id: number;
    sender_name: string;
    receiver_name: string;
    message_count: number;
    created_at: string;
  }>;
  site_content: SiteContent;
}

interface AuthResponse {
  token: string;
  is_guest?: boolean;
  user: { id: number; username: string; email: string; is_staff?: boolean };
  profile: UserProfile;
}

const TOKEN_STORAGE_KEY = 'brocai_auth_token';
const LANG_STORAGE_KEY = 'brocai_chat_lang';
const STAFF_STORAGE_KEY = 'brocai_is_staff';

@Injectable({ providedIn: 'root' })
export class BrocAiApiService {
  private readonly http = inject(HttpClient);
  private readonly baseUrl = environment.apiUrl;

  private readonly profileSubject = new BehaviorSubject<UserProfile | null>(null);
  readonly profile$ = this.profileSubject.asObservable();

  hasToken(): boolean {
    return Boolean(localStorage.getItem(TOKEN_STORAGE_KEY));
  }

  get isAdmin(): boolean {
    return localStorage.getItem(STAFF_STORAGE_KEY) === 'true';
  }

  get currentProfile(): UserProfile | null {
    return this.profileSubject.value;
  }

  private authHeaders(): HttpHeaders {
    const token = localStorage.getItem(TOKEN_STORAGE_KEY);
    return token ? new HttpHeaders({ Authorization: `Token ${token}` }) : new HttpHeaders();
  }

  private storeSession(res: AuthResponse): void {
    localStorage.setItem(TOKEN_STORAGE_KEY, res.token);
    localStorage.setItem(STAFF_STORAGE_KEY, res.user?.is_staff ? 'true' : 'false');
    this.profileSubject.next(res.profile);
  }

  register(name: string, email: string, password: string): Observable<AuthResponse> {
    return this.http
      .post<AuthResponse>(`${this.baseUrl}/auth/register/`, { name, email, password })
      .pipe(tap((res) => this.storeSession(res)));
  }

  login(email: string, password: string): Observable<AuthResponse> {
    return this.http
      .post<AuthResponse>(`${this.baseUrl}/auth/login/`, { email, password })
      .pipe(tap((res) => this.storeSession(res)));
  }

  startGuestSession(): Observable<AuthResponse> {
    return this.http
      .post<AuthResponse>(`${this.baseUrl}/auth/guest/`, {})
      .pipe(tap((res) => this.storeSession(res)));
  }

  logout(): void {
    localStorage.removeItem(TOKEN_STORAGE_KEY);
    localStorage.removeItem(STAFF_STORAGE_KEY);
    this.profileSubject.next(null);
  }

  fetchMe(): Observable<{ user: { id: number; username: string; email: string; is_staff?: boolean }; profile: UserProfile }> {
    return this.http
      .get<{ user: { id: number; username: string; email: string; is_staff?: boolean }; profile: UserProfile }>(`${this.baseUrl}/auth/me/`, {
        headers: this.authHeaders(),
      })
      .pipe(
        tap((res) => {
          localStorage.setItem(STAFF_STORAGE_KEY, res.user?.is_staff ? 'true' : 'false');
          this.profileSubject.next(res.profile);
        })
      );
  }

  updateProfile(patch: Partial<UserProfile>): Observable<{ profile: UserProfile }> {
    return this.http
      .patch<{ profile: UserProfile }>(`${this.baseUrl}/auth/me/`, patch, {
        headers: this.authHeaders(),
      })
      .pipe(tap((res) => this.profileSubject.next(res.profile)));
  }

  uploadProfilePicture(file: File): Observable<{ profile: UserProfile }> {
    const formData = new FormData();
    formData.append('profile_picture', file);
    return this.http
      .post<{ profile: UserProfile }>(`${this.baseUrl}/auth/me/avatar/`, formData, {
        headers: this.authHeaders(),
      })
      .pipe(tap((res) => this.profileSubject.next(res.profile)));
  }

  removeProfilePicture(): Observable<{ profile: UserProfile }> {
    return this.http
      .delete<{ profile: UserProfile }>(`${this.baseUrl}/auth/me/avatar/`, {
        headers: this.authHeaders(),
      })
      .pipe(tap((res) => this.profileSubject.next(res.profile)));
  }

  getPreviewProfiles(): Observable<{ profiles: UserProfile[] }> {
    return this.http.get<{ profiles: UserProfile[] }>(`${this.baseUrl}/matrimonial/preview/`);
  }

  getPreferredLanguage(): 'en' | 'ml' {
    return localStorage.getItem(LANG_STORAGE_KEY) === 'ml' ? 'ml' : 'en';
  }

  setPreferredLanguage(lang: 'en' | 'ml'): void {
    localStorage.setItem(LANG_STORAGE_KEY, lang);
  }

  getChatState(): Observable<ChatSessionState> {
    const lang = this.getPreferredLanguage();
    return this.http
      .get<ChatSessionState>(`${this.baseUrl}/ai/start/?lang=${lang}`, {
        headers: this.authHeaders(),
      })
      .pipe(
        tap((state) => {
          if (state.language) {
            this.setPreferredLanguage(state.language);
          }
          if (state.profile) {
            this.profileSubject.next(state.profile);
          }
        })
      );
  }

  setChatLanguage(language: 'en' | 'ml'): Observable<ChatSessionState> {
    this.setPreferredLanguage(language);
    return this.http
      .post<ChatSessionState>(
        `${this.baseUrl}/ai/language/`,
        { language },
        { headers: this.authHeaders() }
      )
      .pipe(
        tap((state) => {
          if (state.profile) {
            this.profileSubject.next(state.profile);
          }
        })
      );
  }

  sendChatReply(answer: string, selectedChips: string[] = []): Observable<ChatSessionState> {
    return this.http
      .post<ChatSessionState>(
        `${this.baseUrl}/ai/start/`,
        { answer, selected_chips: selectedChips, language: this.getPreferredLanguage() },
        { headers: this.authHeaders() }
      )
      .pipe(
        tap((state) => {
          if (state.profile) {
            this.profileSubject.next(state.profile);
          }
        })
      );
  }

  resetChat(): Observable<ChatSessionState> {
    return this.http.post<ChatSessionState>(
      `${this.baseUrl}/ai/reset/`,
      { language: this.getPreferredLanguage() },
      { headers: this.authHeaders() }
    );
  }

  getMatches(): Observable<{ my_profile: UserProfile; matches: MatchItem[] }> {
    return this.http
      .get<{ my_profile: UserProfile; matches: MatchItem[] }>(`${this.baseUrl}/matrimonial/matches/`, {
        headers: this.authHeaders(),
      })
      .pipe(tap((res) => this.profileSubject.next(res.my_profile)));
  }

  getLikedProfiles(): Observable<{ liked_profiles: MatchItem[] }> {
    return this.http.get<{ liked_profiles: MatchItem[] }>(`${this.baseUrl}/matrimonial/liked/`, {
      headers: this.authHeaders(),
    });
  }

  toggleShortlist(targetId: number): Observable<{ shortlisted: boolean; target_id: number }> {
    return this.http.post<{ shortlisted: boolean; target_id: number }>(
      `${this.baseUrl}/matrimonial/shortlist/${targetId}/`,
      {},
      { headers: this.authHeaders() }
    );
  }

  getConnections(): Observable<{ connections: ConnectionItem[] }> {
    return this.http.get<{ connections: ConnectionItem[] }>(`${this.baseUrl}/matrimonial/connections/`, {
      headers: this.authHeaders(),
    });
  }

  connectWithMatch(targetId: number, message: string): Observable<{ connection: ConnectionItem }> {
    return this.http.post<{ connection: ConnectionItem }>(
      `${this.baseUrl}/matrimonial/connections/`,
      { target_id: targetId, message },
      { headers: this.authHeaders() }
    );
  }

  sendDirectMessage(
    connectionId: number,
    content: string
  ): Observable<{ message: DirectMessageItem; connection: ConnectionItem }> {
    return this.http.post<{ message: DirectMessageItem; connection: ConnectionItem }>(
      `${this.baseUrl}/matrimonial/connections/${connectionId}/message/`,
      { content },
      { headers: this.authHeaders() }
    );
  }

  upgradePrime(): Observable<{ message: string; profile: UserProfile }> {
    return this.http
      .post<{ message: string; profile: UserProfile }>(
        `${this.baseUrl}/matrimonial/prime/upgrade/`,
        {},
        { headers: this.authHeaders() }
      )
      .pipe(tap((res) => this.profileSubject.next(res.profile)));
  }

  deleteMyAccount(reasonCode: string, details: string): Observable<{ deleted: boolean; message: string }> {
    return this.http
      .post<{ deleted: boolean; message: string }>(
        `${this.baseUrl}/auth/me/delete/`,
        { reason_code: reasonCode, details },
        { headers: this.authHeaders() }
      )
      .pipe(tap(() => this.logout()));
  }

  importSocialBio(payload: {
    instagram?: string;
    linkedin?: string;
    website?: string;
    social_bio?: string;
  }): Observable<{ profile: UserProfile; extracted_interests: string[]; note: string }> {
    return this.http
      .post<{ profile: UserProfile; extracted_interests: string[]; note: string }>(
        `${this.baseUrl}/auth/me/social-import/`,
        payload,
        { headers: this.authHeaders() }
      )
      .pipe(tap((res) => this.profileSubject.next(res.profile)));
  }

  getSiteContent(): Observable<{ content: SiteContent }> {
    return this.http.get<{ content: SiteContent }>(`${this.baseUrl}/matrimonial/site-content/`);
  }

  getAdminOverview(): Observable<AdminOverview> {
    return this.http.get<AdminOverview>(`${this.baseUrl}/matrimonial/admin/overview/`, {
      headers: this.authHeaders(),
    });
  }

  adminUpdateProfile(profileId: number, patch: Partial<UserProfile>): Observable<{ profile: UserProfile }> {
    return this.http.patch<{ profile: UserProfile }>(
      `${this.baseUrl}/matrimonial/admin/profiles/${profileId}/`,
      patch,
      { headers: this.authHeaders() }
    );
  }

  adminDeleteProfile(profileId: number): Observable<{ deleted: boolean }> {
    return this.http.delete<{ deleted: boolean }>(
      `${this.baseUrl}/matrimonial/admin/profiles/${profileId}/`,
      { headers: this.authHeaders() }
    );
  }

  adminReviewFeedback(
    feedbackId: number,
    patch: { is_reviewed?: boolean; admin_note?: string }
  ): Observable<{ feedback: DeletionFeedbackItem }> {
    return this.http.patch<{ feedback: DeletionFeedbackItem }>(
      `${this.baseUrl}/matrimonial/admin/feedback/${feedbackId}/`,
      patch,
      { headers: this.authHeaders() }
    );
  }

  adminUpdateSiteContent(patch: Partial<SiteContent>): Observable<{ site_content: SiteContent }> {
    return this.http.patch<{ site_content: SiteContent }>(
      `${this.baseUrl}/matrimonial/admin/site-content/`,
      patch,
      { headers: this.authHeaders() }
    );
  }
}
