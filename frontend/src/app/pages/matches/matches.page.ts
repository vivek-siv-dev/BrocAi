import { CommonModule } from '@angular/common';
import { ChangeDetectorRef, Component, OnInit, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { IonContent } from '@ionic/angular';
import { AppHeaderComponent } from '../../components/app-header/app-header.component';
import {
  BrocAiApiService,
  MatchItem,
  UserProfile,
} from '../../services/brocai-api.service';

@Component({
  selector: 'app-matches',
  templateUrl: './matches.page.html',
  styleUrls: ['./matches.page.scss'],
  imports: [CommonModule, FormsModule, RouterLink, IonContent, AppHeaderComponent],
})
export class MatchesPage implements OnInit {
  private readonly api = inject(BrocAiApiService);
  private readonly router = inject(Router);
  private readonly cdr = inject(ChangeDetectorRef);

  myProfile: UserProfile | null = null;
  matches: MatchItem[] = [];
  loading = true;
  filterTab: 'all' | 'top' | 'shortlisted' | 'connected' = 'all';
  sortBy: 'overall' | 'interests' | 'mindset' | 'family_class' = 'overall';
  searchQuery = '';

  selectedMatch: MatchItem | null = null;
  icebreakerDraft = '';
  connecting = false;

  ngOnInit(): void {
    if (!this.api.hasToken()) {
      this.router.navigateByUrl('/register');
      return;
    }
    this.loadMatches();
  }

  loadMatches(): void {
    this.loading = true;
    this.cdr.detectChanges();
    this.api.getMatches().subscribe({
      next: (res) => {
        this.myProfile = res.my_profile;
        this.matches = res.matches || [];
        this.loading = false;
        this.cdr.detectChanges();
      },
      error: () => {
        this.loading = false;
        this.cdr.detectChanges();
      },
    });
  }

  get topScore(): number {
    return this.matches.length ? this.matches[0].compatibility_score : 0;
  }

  get shortlistedCount(): number {
    return this.matches.filter((m) => m.is_shortlisted).length;
  }

  get filteredMatches(): MatchItem[] {
    const q = this.searchQuery.trim().toLowerCase();
    const list = this.matches.filter((m) => {
      if (this.filterTab === 'top' && m.compatibility_score < 85) return false;
      if (this.filterTab === 'shortlisted' && !m.is_shortlisted) return false;
      if (this.filterTab === 'connected' && !m.connection_id) return false;
      if (!q) return true;
      const hay = [
        m.profile.full_name,
        m.profile.location,
        m.profile.occupation,
        m.profile.religion,
        m.profile.caste,
        m.profile.mind_archetype,
        m.profile.family_class,
        m.profile.interests,
      ]
        .join(' ')
        .toLowerCase();
      return hay.includes(q);
    });

    return [...list].sort((a, b) => {
      if (this.sortBy === 'interests') return b.breakdown.interests - a.breakdown.interests;
      if (this.sortBy === 'mindset') return b.breakdown.mindset - a.breakdown.mindset;
      if (this.sortBy === 'family_class') return b.breakdown.family_class - a.breakdown.family_class;
      const tierDiff = (b.priority_tier || 0) - (a.priority_tier || 0);
      return tierDiff !== 0 ? tierDiff : b.compatibility_score - a.compatibility_score;
    });
  }

  ringStrokeDashoffset(score: number): number {
    const circumference = 2 * Math.PI * 24;
    return circumference - (score / 100) * circumference;
  }

  toggleShortlist(match: MatchItem, event?: Event): void {
    event?.stopPropagation();
    this.api.toggleShortlist(match.profile.id).subscribe({
      next: (res) => {
        match.is_shortlisted = res.shortlisted;
        this.cdr.detectChanges();
      },
    });
  }

  openDetail(match: MatchItem): void {
    this.selectedMatch = match;
    this.icebreakerDraft =
      match.icebreakers?.[0] ||
      `Hey ${match.profile.display_name}, BrocAi thought our minds would click!`;
  }

  closeDetail(): void {
    this.selectedMatch = null;
  }

  pickIcebreaker(text: string): void {
    this.icebreakerDraft = text;
  }

  connectNow(match: MatchItem): void {
    if (match.connection_id) {
      this.closeDetail();
      this.router.navigateByUrl('/connections');
      return;
    }
    this.connecting = true;
    const msg =
      this.icebreakerDraft.trim() ||
      match.icebreakers?.[0] ||
      `Hey ${match.profile.display_name}, loved your BrocAi mind profile!`;
    this.api.connectWithMatch(match.profile.id, msg).subscribe({
      next: (res) => {
        this.connecting = false;
        match.connection_id = res.connection.id;
        this.closeDetail();
        this.cdr.detectChanges();
        this.router.navigateByUrl('/connections');
      },
      error: () => {
        this.connecting = false;
        this.cdr.detectChanges();
      },
    });
  }
}
