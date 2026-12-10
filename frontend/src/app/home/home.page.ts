import { CommonModule } from '@angular/common';
import { ChangeDetectorRef, Component, OnInit, inject } from '@angular/core';
import { Router, RouterLink } from '@angular/router';
import { IonContent } from '@ionic/angular';
import { BrocAiApiService, SiteContent, UserProfile } from '../services/brocai-api.service';
import { ThemeService } from '../services/theme.service';

@Component({
  selector: 'app-home',
  templateUrl: 'home.page.html',
  styleUrls: ['home.page.scss'],
  imports: [CommonModule, IonContent, RouterLink],
})
export class HomePage implements OnInit {
  private readonly api = inject(BrocAiApiService);
  private readonly themeService = inject(ThemeService);
  private readonly router = inject(Router);
  private readonly cdr = inject(ChangeDetectorRef);

  previewProfiles: UserProfile[] = [];
  siteContent: SiteContent | null = null;
  startingDemo = false;
  heroLang: 'en' | 'ml' = 'en';
  scrolled = false;

  get isLoggedIn(): boolean {
    return this.api.hasToken();
  }

  get isDark(): boolean {
    return this.themeService.isDark;
  }

  get isMl(): boolean {
    return this.heroLang === 'ml';
  }

  onContentScroll(ev: CustomEvent<{ scrollTop: number }>): void {
    const next = (ev?.detail?.scrollTop ?? 0) > 24;
    if (next !== this.scrolled) {
      this.scrolled = next;
      this.cdr.detectChanges();
    }
  }

  toggleTheme(): void {
    this.themeService.toggle();
    this.cdr.detectChanges();
  }

  ngOnInit(): void {
    this.heroLang = this.api.getPreferredLanguage();
    this.api.getSiteContent().subscribe({
      next: (res) => {
        this.siteContent = res.content;
        this.cdr.detectChanges();
      },
      error: () => {
        this.siteContent = null;
      },
    });
    this.api.getPreviewProfiles().subscribe({
      next: (res) => {
        this.previewProfiles = res.profiles || [];
        this.cdr.detectChanges();
      },
      error: () => {
        this.previewProfiles = [];
        this.cdr.detectChanges();
      },
    });
  }

  setHeroLang(lang: 'en' | 'ml'): void {
    this.heroLang = lang;
    this.api.setPreferredLanguage(lang);
    this.cdr.detectChanges();
  }

  startInstantFriendChat(lang?: 'en' | 'ml'): void {
    if (lang) {
      this.api.setPreferredLanguage(lang);
    }
    if (this.api.hasToken()) {
      const dest = this.api.currentProfile?.onboarding_completed ? '/matches' : '/chat';
      this.router.navigateByUrl(dest);
      return;
    }
    this.startingDemo = true;
    this.cdr.detectChanges();
    this.api.startGuestSession().subscribe({
      next: () => {
        this.startingDemo = false;
        this.cdr.detectChanges();
        this.router.navigateByUrl('/chat');
      },
      error: () => {
        this.startingDemo = false;
        this.cdr.detectChanges();
        this.router.navigateByUrl('/register');
      },
    });
  }
}
