import { CommonModule } from '@angular/common';
import { ChangeDetectorRef, Component, OnInit, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { IonContent } from '@ionic/angular';
import { AppHeaderComponent } from '../../components/app-header/app-header.component';
import {
  AdminOverview,
  BrocAiApiService,
  DeletionFeedbackItem,
  SiteContent,
  UserProfile,
} from '../../services/brocai-api.service';

@Component({
  selector: 'app-admin',
  templateUrl: './admin.page.html',
  styleUrls: ['./admin.page.scss'],
  imports: [CommonModule, FormsModule, RouterLink, IonContent, AppHeaderComponent],
})
export class AdminPage implements OnInit {
  private readonly api = inject(BrocAiApiService);
  private readonly cdr = inject(ChangeDetectorRef);

  activeTab: 'overview' | 'feedback' | 'profiles' | 'content' = 'overview';
  overview: AdminOverview | null = null;
  loading = false;
  errorMsg = '';

  // Admin login state when not signed in as staff
  loginEmail = '';
  loginPassword = '';
  loggingIn = false;

  // Profile management
  profileSearch = '';
  editingProfile: UserProfile | null = null;
  savingProfile = false;

  // Live site content editor
  contentDraft: SiteContent | null = null;
  savingContent = false;
  contentSavedMsg = '';

  ngOnInit(): void {
    if (this.api.hasToken() && this.api.isAdmin) {
      this.loadOverview();
    }
  }

  get isAdmin(): boolean {
    return this.api.hasToken() && this.api.isAdmin;
  }

  get filteredProfiles(): UserProfile[] {
    const list = this.overview?.profiles || [];
    const q = this.profileSearch.trim().toLowerCase();
    if (!q) return list;
    return list.filter((p) =>
      [p.full_name, p.location, p.occupation, p.gender, p.family_class]
        .join(' ')
        .toLowerCase()
        .includes(q)
    );
  }

  signInAsAdmin(): void {
    this.errorMsg = '';
    this.loggingIn = true;
    this.cdr.detectChanges();
    this.api.login(this.loginEmail.trim(), this.loginPassword).subscribe({
      next: (res) => {
        this.loggingIn = false;
        if (!res.user?.is_staff) {
          this.errorMsg = 'This account does not have Admin privileges.';
          this.cdr.detectChanges();
          return;
        }
        this.loadOverview();
      },
      error: (err) => {
        this.loggingIn = false;
        this.errorMsg = err?.error?.error || 'Invalid admin credentials.';
        this.cdr.detectChanges();
      },
    });
  }

  loadOverview(): void {
    this.loading = true;
    this.errorMsg = '';
    this.cdr.detectChanges();
    this.api.getAdminOverview().subscribe({
      next: (data) => {
        this.overview = data;
        this.contentDraft = { ...data.site_content };
        this.loading = false;
        this.cdr.detectChanges();
      },
      error: (err) => {
        this.loading = false;
        this.errorMsg = err?.error?.detail || 'Admin access required.';
        this.cdr.detectChanges();
      },
    });
  }

  togglePrime(p: UserProfile): void {
    this.api.adminUpdateProfile(p.id, { is_prime: !p.is_prime }).subscribe({
      next: (res) => {
        if (this.overview) {
          this.overview.profiles = this.overview.profiles.map((item) =>
            item.id === p.id ? res.profile : item
          );
          this.overview.stats.prime_members = this.overview.profiles.filter((x) => x.is_prime).length;
        }
        this.cdr.detectChanges();
      },
    });
  }

  openEditProfile(p: UserProfile): void {
    this.editingProfile = { ...p };
    this.cdr.detectChanges();
  }

  saveEditedProfile(): void {
    if (!this.editingProfile) return;
    this.savingProfile = true;
    this.cdr.detectChanges();
    this.api
      .adminUpdateProfile(this.editingProfile.id, {
        full_name: this.editingProfile.full_name,
        location: this.editingProfile.location,
        occupation: this.editingProfile.occupation,
        family_class: this.editingProfile.family_class,
        tagline: this.editingProfile.tagline,
        bio: this.editingProfile.bio,
        is_prime: this.editingProfile.is_prime,
      })
      .subscribe({
        next: (res) => {
          if (this.overview) {
            this.overview.profiles = this.overview.profiles.map((item) =>
              item.id === res.profile.id ? res.profile : item
            );
          }
          this.editingProfile = null;
          this.savingProfile = false;
          this.cdr.detectChanges();
        },
        error: () => {
          this.savingProfile = false;
          this.cdr.detectChanges();
        },
      });
  }

  deleteProfile(p: UserProfile): void {
    this.api.adminDeleteProfile(p.id).subscribe({
      next: () => {
        if (this.overview) {
          this.overview.profiles = this.overview.profiles.filter((item) => item.id !== p.id);
          this.overview.stats.total_profiles = this.overview.profiles.length;
        }
        this.cdr.detectChanges();
      },
    });
  }

  toggleFeedbackReviewed(fb: DeletionFeedbackItem): void {
    this.api
      .adminReviewFeedback(fb.id, {
        is_reviewed: !fb.is_reviewed,
        admin_note: fb.admin_note,
      })
      .subscribe({
        next: (res) => {
          if (this.overview) {
            this.overview.deletion_feedbacks = this.overview.deletion_feedbacks.map((item) =>
              item.id === fb.id ? res.feedback : item
            );
          }
          this.cdr.detectChanges();
        },
      });
  }

  saveFeedbackNote(fb: DeletionFeedbackItem): void {
    this.api
      .adminReviewFeedback(fb.id, {
        admin_note: fb.admin_note,
        is_reviewed: true,
      })
      .subscribe({
        next: (res) => {
          if (this.overview) {
            this.overview.deletion_feedbacks = this.overview.deletion_feedbacks.map((item) =>
              item.id === fb.id ? res.feedback : item
            );
          }
          this.cdr.detectChanges();
        },
      });
  }

  saveSiteContent(): void {
    if (!this.contentDraft) return;
    this.savingContent = true;
    this.contentSavedMsg = '';
    this.cdr.detectChanges();
    this.api.adminUpdateSiteContent(this.contentDraft).subscribe({
      next: (res) => {
        this.contentDraft = { ...res.site_content };
        this.savingContent = false;
        this.contentSavedMsg = '✓ Live website content updated!';
        this.cdr.detectChanges();
      },
      error: () => {
        this.savingContent = false;
        this.cdr.detectChanges();
      },
    });
  }
}
