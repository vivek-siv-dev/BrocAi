import { CommonModule } from '@angular/common';
import { ChangeDetectorRef, Component, OnInit, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { IonContent } from '@ionic/angular';
import { AppHeaderComponent } from '../../components/app-header/app-header.component';
import { BrocAiApiService, MatchItem, UserProfile } from '../../services/brocai-api.service';

@Component({
  selector: 'app-profile',
  templateUrl: './profile.page.html',
  styleUrls: ['./profile.page.scss'],
  imports: [CommonModule, FormsModule, RouterLink, IonContent, AppHeaderComponent],
})
export class ProfilePage implements OnInit {
  private readonly api = inject(BrocAiApiService);
  private readonly router = inject(Router);
  private readonly cdr = inject(ChangeDetectorRef);

  profile: UserProfile | null = null;
  likedProfiles: MatchItem[] = [];
  connectingId: number | null = null;
  loading = true;
  loadError = '';
  showEditModal = false;
  editName = '';
  editAge: number | null = null;
  editQualification = '';
  editJob = '';
  editError = '';
  saving = false;
  savedBanner = false;
  uploadingPhoto = false;
  upgradingPrime = false;
  photoError = '';

  // Social bio & links
  instagramHandle = '';
  linkedinUrl = '';
  websiteUrl = '';
  socialBioDraft = '';
  importingSocial = false;
  socialMessage = '';

  // Delete account modal
  showDeleteModal = false;
  deleteReasonCode = 'matched_and_marrying';
  deleteDetails = '';
  deletingAccount = false;
  deleteError = '';

  ngOnInit(): void {
    if (!this.api.hasToken()) {
      this.router.navigateByUrl('/register');
      return;
    }
    if (this.api.currentProfile) {
      this.profile = this.api.currentProfile;
      this.syncDrafts(this.profile);
    }
    this.api.fetchMe().subscribe({
      next: (res) => {
        this.profile = res.profile;
        this.syncDrafts(res.profile);
        this.loading = false;
        this.cdr.detectChanges();
      },
      error: (err) => {
        this.loading = false;
        if (err?.status === 401) {
          this.api.logout();
          this.router.navigateByUrl('/register');
          return;
        }
        this.loadError = 'Could not load your profile. Please refresh or sign in again.';
        this.cdr.detectChanges();
      },
    });
    this.loadLikedProfiles();
  }

  loadLikedProfiles(): void {
    this.api.getLikedProfiles().subscribe({
      next: (res) => {
        this.likedProfiles = res.liked_profiles || [];
        this.cdr.detectChanges();
      },
    });
  }

  unlikeProfile(item: MatchItem): void {
    this.api.toggleShortlist(item.profile.id).subscribe({
      next: () => {
        this.likedProfiles = this.likedProfiles.filter((x) => x.profile.id !== item.profile.id);
        this.cdr.detectChanges();
      },
    });
  }

  connectWithLiked(item: MatchItem): void {
    if (item.connection_id) {
      this.router.navigateByUrl('/connections');
      return;
    }
    this.connectingId = item.profile.id;
    this.cdr.detectChanges();
    const intro =
      item.icebreakers?.[0] ||
      `Hey ${item.profile.display_name}, I liked your BrocAi profile and would love to connect!`;
    this.api.connectWithMatch(item.profile.id, intro).subscribe({
      next: () => {
        this.connectingId = null;
        this.cdr.detectChanges();
        this.router.navigateByUrl('/connections');
      },
      error: () => {
        this.connectingId = null;
        this.cdr.detectChanges();
      },
    });
  }

  openEditModal(): void {
    if (this.profile) {
      this.syncDrafts(this.profile);
    }
    this.editError = '';
    this.savedBanner = false;
    this.showEditModal = true;
    this.cdr.detectChanges();
  }

  closeEditModal(): void {
    this.showEditModal = false;
    this.editError = '';
    this.cdr.detectChanges();
  }

  saveBasicProfile(): void {
    if (!this.profile) return;
    const fullName = this.editName.trim();
    const education = this.editQualification.trim();
    const occupation = this.editJob.trim();
    const ageNum = Number(this.editAge);

    if (fullName.length < 2) {
      this.editError = 'Please enter a valid name (at least 2 characters).';
      this.cdr.detectChanges();
      return;
    }
    if (!Number.isInteger(ageNum) || ageNum < 18 || ageNum > 80) {
      this.editError = 'Please enter a valid age between 18 and 80.';
      this.cdr.detectChanges();
      return;
    }
    if (education.length < 2) {
      this.editError = 'Please enter your qualification.';
      this.cdr.detectChanges();
      return;
    }
    if (occupation.length < 2) {
      this.editError = 'Please enter your job or occupation.';
      this.cdr.detectChanges();
      return;
    }

    this.editError = '';
    this.saving = true;
    this.savedBanner = false;
    this.cdr.detectChanges();

    this.api
      .updateProfile({
        full_name: fullName,
        age: ageNum,
        education,
        occupation,
      })
      .subscribe({
        next: (res) => {
          this.profile = res.profile;
          this.syncDrafts(res.profile);
          this.saving = false;
          this.savedBanner = true;
          this.showEditModal = false;
          this.cdr.detectChanges();
        },
        error: (err) => {
          this.saving = false;
          this.editError = err?.error?.error || 'Could not update profile right now.';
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
        this.profile = res.profile;
        this.uploadingPhoto = false;
        this.cdr.detectChanges();
      },
      error: (err) => {
        this.uploadingPhoto = false;
        this.photoError = err?.error?.error || 'Could not upload photo. Please use JPG, PNG, or WEBP under 5 MB.';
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
        this.profile = res.profile;
        this.uploadingPhoto = false;
        this.cdr.detectChanges();
      },
      error: () => {
        this.uploadingPhoto = false;
        this.cdr.detectChanges();
      },
    });
  }

  private syncDrafts(p: UserProfile): void {
    this.editName = p.full_name || '';
    this.editAge = p.age ?? null;
    this.editQualification = p.education || '';
    this.editJob = p.occupation || '';
    this.instagramHandle = p.social_links?.instagram || '';
    this.linkedinUrl = p.social_links?.linkedin || '';
    this.websiteUrl = p.social_links?.website || '';
  }

  importSocial(): void {
    this.importingSocial = true;
    this.socialMessage = '';
    this.cdr.detectChanges();
    this.api
      .importSocialBio({
        instagram: this.instagramHandle,
        linkedin: this.linkedinUrl,
        website: this.websiteUrl,
        social_bio: this.socialBioDraft,
      })
      .subscribe({
        next: (res) => {
          this.profile = res.profile;
          this.syncDrafts(res.profile);
          this.importingSocial = false;
          this.socialMessage = res.note;
          this.cdr.detectChanges();
        },
        error: () => {
          this.importingSocial = false;
          this.socialMessage = 'Could not save social links right now.';
          this.cdr.detectChanges();
        },
      });
  }

  openDeleteModal(): void {
    this.showDeleteModal = true;
    this.deleteError = '';
    this.cdr.detectChanges();
  }

  closeDeleteModal(): void {
    this.showDeleteModal = false;
    this.deleteError = '';
    this.cdr.detectChanges();
  }

  confirmDeleteAccount(): void {
    this.deleteError = '';
    if (this.deleteReasonCode === 'other' && !this.deleteDetails.trim()) {
      this.deleteError = 'Please share a brief reason before deleting your account.';
      this.cdr.detectChanges();
      return;
    }
    this.deletingAccount = true;
    this.cdr.detectChanges();
    this.api.deleteMyAccount(this.deleteReasonCode, this.deleteDetails.trim()).subscribe({
      next: () => {
        this.deletingAccount = false;
        this.showDeleteModal = false;
        this.cdr.detectChanges();
        this.router.navigateByUrl('/home');
      },
      error: (err) => {
        this.deletingAccount = false;
        this.deleteError = err?.error?.error || 'Could not delete account right now.';
        this.cdr.detectChanges();
      },
    });
  }

  activatePrime(): void {
    this.upgradingPrime = true;
    this.cdr.detectChanges();
    this.api.upgradePrime().subscribe({
      next: (res) => {
        this.profile = res.profile;
        this.upgradingPrime = false;
        this.cdr.detectChanges();
      },
      error: () => {
        this.upgradingPrime = false;
        this.cdr.detectChanges();
      },
    });
  }
}
