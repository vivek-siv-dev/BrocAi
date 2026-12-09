import { CommonModule } from '@angular/common';
import { ChangeDetectorRef, Component, ElementRef, OnInit, ViewChild, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { IonContent } from '@ionic/angular';
import { AppHeaderComponent } from '../../components/app-header/app-header.component';
import {
  BrocAiApiService,
  ChatMessage,
  ChatSessionState,
  UserProfile,
} from '../../services/brocai-api.service';

@Component({
  selector: 'app-chat',
  templateUrl: './chat.page.html',
  styleUrls: ['./chat.page.scss'],
  imports: [CommonModule, FormsModule, RouterLink, IonContent, AppHeaderComponent],
})
export class ChatPage implements OnInit {
  private readonly api = inject(BrocAiApiService);
  private readonly router = inject(Router);
  private readonly cdr = inject(ChangeDetectorRef);

  @ViewChild('chatScroll') chatScrollRef?: ElementRef<HTMLDivElement>;

  session: ChatSessionState | null = null;
  draft = '';
  selectedChips: string[] = [];
  loading = true;
  typing = false;
  uploadingPhoto = false;
  photoError = '';
  errorMsg = '';
  showMobileSnapshot = false;

  ngOnInit(): void {
    if (!this.api.hasToken()) {
      this.createGuestAndLoad();
    } else {
      this.loadSession();
    }
  }

  private createGuestAndLoad(): void {
    this.api.startGuestSession().subscribe({
      next: () => {
        this.loadSession();
      },
      error: () => {
        this.loading = false;
        this.cdr.detectChanges();
        this.router.navigateByUrl('/register');
      },
    });
  }

  get latestBotMessage(): ChatMessage | null {
    if (!this.session?.messages?.length) return null;
    for (let i = this.session.messages.length - 1; i >= 0; i--) {
      if (this.session.messages[i].sender === 'brocai') {
        return this.session.messages[i];
      }
    }
    return null;
  }

  get activeQuickReplies(): string[] {
    return this.latestBotMessage?.quick_replies || [];
  }

  get inputMode(): string {
    return this.latestBotMessage?.input_mode || 'text';
  }

  get currentLanguage(): 'en' | 'ml' {
    return this.session?.language || this.api.getPreferredLanguage();
  }

  get stepGuideLabel(): string {
    const step = this.session?.current_step || 'name';
    const isMl = this.currentLanguage === 'ml';
    const labels: Record<string, [string, string]> = {
      name: ['Step 1 · Say Hello (One-Time Setup)', 'ഘട്ടം 1 · പേര് (ഒറ്റത്തവണ ചോദ്യങ്ങൾ)'],
      gender_seeking: ['Step 2 · Preference', 'ഘട്ടം 2 · പങ്കാളി തിരഞ്ഞെടുപ്പ്'],
      age_city: ['Step 3 · Age & City', 'ഘട്ടം 3 · പ്രായവും നഗരവും'],
      height: ['Step 4 · Height', 'ഘട്ടം 4 · ഉയരം (Height)'],
      weight: ['Step 5 · Weight', 'ഘട്ടം 5 · ഭാരം (Weight)'],
      skin_color: ['Step 6 · Skin Color', 'ഘട്ടം 6 · നിറം (Skin Color)'],
      qualification_work: ['Step 7 · Study & Work', 'ഘട്ടം 7 · പഠനവും ജോലിയും'],
      family_members: ['Step 8 · Family Members 🏡', 'ഘട്ടം 8 · കുടുംബാംഗങ്ങൾ 🏡'],
      parents_jobs: ['Step 9 · Parents’ Jobs', 'ഘട്ടം 9 · മാതാപിതാക്കളുടെ ജോലി'],
      family_class: ['Step 10 · Your Family Class', 'ഘട്ടം 10 · നിങ്ങളുടെ കുടുംബ പശ്ചാത്തലം'],
      preferred_partner_family_class: ['Step 11 · Partner Family Class', 'ഘട്ടം 11 · പങ്കാളിയുടെ കുടുംബ പശ്ചാത്തലം'],
      interests: ['Step 12 · Personal Interests', 'ഘട്ടം 12 · ഇഷ്ടങ്ങൾ'],
      favorite_movie: ['Step 13 · Favorite Movie 🎬', 'ഘട്ടം 13 · ഇഷ്ട സിനിമ 🎬'],
      favorite_color: ['Step 14 · Favorite Color 🎨', 'ഘട്ടം 14 · ഇഷ്ട നിറം 🎨'],
      weekend_vibe: ['Step 15 · Sunday Rhythm', 'ഘട്ടം 15 · വീക്കെൻഡ് വൈബ്'],
      loved_most: ['Step 16 · Whom You Love Most 💛', 'ഘട്ടം 16 · ഏറ്റവും പ്രിയപ്പെട്ടവർ 💛'],
      first_partner_place: ['Step 17 · First Trip Together ✈️', 'ഘട്ടം 17 · ആദ്യ യാത്ര ✈️'],
      mind_conflict: ['Mind Q1 · Conflict Style', 'മനസ്സ് 1 · അഭിപ്രായവ്യത്യാസം'],
      mind_social: ['Mind Q2 · Social Battery', 'മനസ്സ് 2 · എനർജി'],
      mind_love_language: ['Mind Q3 · Love Language', 'മനസ്സ് 3 · സ്നേഹഭാഷ'],
      mind_values: ['Mind Q4 · Core Values', 'മനസ്സ് 4 · മൂല്യങ്ങൾ'],
      mind_green_flag: ['Mind Q5 · Green Flag', 'മനസ്സ് 5 · ഗ്രീൻ ഫ്ലാഗ്'],
      partner_key_quality: ['Partner Q1 · Key Quality', 'പങ്കാളി 1 · പ്രധാന ഗുണം'],
      partner_top3_qualities: ['Final Step · Top 3 Must-Have Qualities ❤️', 'അവസാന ഘട്ടം · പ്രധാന 3 ഗുണങ്ങൾ ❤️'],
      completed: ['Profile Created · Answers Locked 🔒', 'പ്രൊഫൈൽ പൂർണ്ണമായി · സേവ് ചെയ്തു 🔒'],
    };
    const pair = labels[step] || ['BrocAi Chat', 'BrocAi ചാറ്റ്'];
    return isMl ? pair[1] : pair[0];
  }

  toggleMobileSnapshot(): void {
    this.showMobileSnapshot = !this.showMobileSnapshot;
    this.cdr.detectChanges();
  }

  get profile(): UserProfile | null {
    return this.session?.profile || this.api.currentProfile;
  }

  get extracted(): Record<string, any> {
    return (this.session?.extracted_data || {}) as Record<string, any>;
  }

  loadSession(): void {
    this.loading = true;
    this.cdr.detectChanges();
    this.api.getChatState().subscribe({
      next: (state) => {
        this.session = state;
        this.loading = false;
        this.cdr.detectChanges();
        this.scrollToBottom();
      },
      error: (err) => {
        if (err?.status === 401) {
          this.api.logout();
          this.createGuestAndLoad();
          return;
        }
        this.loading = false;
        this.errorMsg = 'Could not load your BrocAi conversation. Please make sure the backend is running.';
        this.cdr.detectChanges();
      },
    });
  }

  formatMessage(text: string): string {
    const escaped = text
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;');
    return escaped
      .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
      .replace(/\n/g, '<br />');
  }

  toggleChip(chip: string): void {
    if (this.inputMode === 'chips') {
      this.sendReply(chip, [chip]);
      return;
    }

    const idx = this.selectedChips.indexOf(chip);
    if (idx >= 0) {
      this.selectedChips.splice(idx, 1);
    } else {
      this.selectedChips.push(chip);
    }
    this.cdr.detectChanges();
  }

  isChipSelected(chip: string): boolean {
    return this.selectedChips.includes(chip);
  }

  sendCurrentInput(): void {
    const text = this.draft.trim();
    if (!text && this.selectedChips.length === 0) return;
    const chips = [...this.selectedChips];
    this.draft = '';
    this.selectedChips = [];
    this.sendReply(text, chips);
  }

  private sendReply(answer: string, chips: string[]): void {
    if (this.typing) return;
    this.errorMsg = '';

    if (this.session) {
      const display = answer || chips.join(', ');
      this.session = {
        ...this.session,
        messages: [
          ...this.session.messages,
          {
            id: Date.now(),
            sender: 'user',
            content: display,
            step_id: this.session.current_step,
            quick_replies: [],
            input_mode: 'text',
            created_at: new Date().toISOString(),
          },
        ],
      };
    }

    this.typing = true;
    this.cdr.detectChanges();
    this.scrollToBottom();

    this.api.sendChatReply(answer, chips).subscribe({
      next: (state) => {
        this.session = state;
        this.typing = false;
        this.cdr.detectChanges();
        this.scrollToBottom();
      },
      error: (err) => {
        this.typing = false;
        this.errorMsg = err?.error?.error || 'Could not send message. Please try again.';
        this.cdr.detectChanges();
      },
    });
  }

  switchLanguage(lang: 'en' | 'ml'): void {
    if (this.typing || this.currentLanguage === lang) return;
    this.typing = true;
    this.selectedChips = [];
    this.cdr.detectChanges();
    this.api.setChatLanguage(lang).subscribe({
      next: (state) => {
        this.session = state;
        this.typing = false;
        this.cdr.detectChanges();
        this.scrollToBottom();
      },
      error: () => {
        this.typing = false;
        this.cdr.detectChanges();
      },
    });
  }

  onPhotoSelected(event: Event): void {
    const input = event.target as HTMLInputElement;
    const file = input.files?.[0];
    input.value = '';
    if (!file) return;

    this.photoError = '';
    this.uploadingPhoto = true;
    this.cdr.detectChanges();

    this.api.uploadProfilePicture(file).subscribe({
      next: (res) => {
        if (this.session) {
          this.session = { ...this.session, profile: res.profile };
        }
        this.uploadingPhoto = false;
        this.cdr.detectChanges();
      },
      error: (err) => {
        this.uploadingPhoto = false;
        this.photoError = err?.error?.error || 'Could not upload photo. Please try JPG or PNG under 5 MB.';
        this.cdr.detectChanges();
      },
    });
  }

  removePhoto(): void {
    this.photoError = '';
    this.uploadingPhoto = true;
    this.cdr.detectChanges();
    this.api.removeProfilePicture().subscribe({
      next: (res) => {
        if (this.session) {
          this.session = { ...this.session, profile: res.profile };
        }
        this.uploadingPhoto = false;
        this.cdr.detectChanges();
      },
      error: () => {
        this.uploadingPhoto = false;
        this.cdr.detectChanges();
      },
    });
  }

  restartChat(): void {
    this.typing = true;
    this.selectedChips = [];
    this.draft = '';
    this.cdr.detectChanges();
    this.api.resetChat().subscribe({
      next: (state) => {
        this.session = state;
        this.typing = false;
        this.cdr.detectChanges();
        this.scrollToBottom();
      },
      error: () => {
        this.typing = false;
        this.cdr.detectChanges();
      },
    });
  }

  private scrollToBottom(): void {
    setTimeout(() => {
      const el = this.chatScrollRef?.nativeElement;
      if (el) {
        el.scrollTop = el.scrollHeight;
      }
    }, 30);
  }
}
