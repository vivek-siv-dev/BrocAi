import { CommonModule } from '@angular/common';
import { ChangeDetectorRef, Component, OnInit, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { IonContent } from '@ionic/angular';
import { BrocAiApiService } from '../../services/brocai-api.service';
import { ThemeService } from '../../services/theme.service';

@Component({
  selector: 'app-register',
  templateUrl: './register.page.html',
  styleUrls: ['./register.page.scss'],
  imports: [CommonModule, FormsModule, RouterLink, IonContent],
})
export class RegisterPage implements OnInit {
  private readonly api = inject(BrocAiApiService);
  private readonly router = inject(Router);
  private readonly route = inject(ActivatedRoute);
  private readonly themeService = inject(ThemeService);
  private readonly cdr = inject(ChangeDetectorRef);

  mode: 'register' | 'login' = 'register';
  chatLanguage: 'en' | 'ml' = 'en';
  name = '';
  email = '';
  password = '';
  showPassword = false;
  loading = false;
  guestLoading = false;
  errorMsg = '';

  get isDark(): boolean {
    return this.themeService.isDark;
  }

  toggleTheme(): void {
    this.themeService.toggle();
    this.cdr.detectChanges();
  }

  ngOnInit(): void {
    this.chatLanguage = this.api.getPreferredLanguage();
    this.route.queryParams.subscribe((params) => {
      if (params['mode'] === 'login') {
        this.mode = 'login';
      }
    });
  }

  selectChatLanguage(lang: 'en' | 'ml'): void {
    this.chatLanguage = lang;
    this.api.setPreferredLanguage(lang);
  }

  switchMode(nextMode: 'register' | 'login'): void {
    this.mode = nextMode;
    this.errorMsg = '';
  }

  submit(): void {
    this.errorMsg = '';
    if (this.mode === 'register' && !this.name.trim()) {
      this.errorMsg = 'Please enter your first name so BrocAi knows how to greet you.';
      return;
    }
    if (!this.email.trim() || !this.password) {
      this.errorMsg = 'Please enter your email and password.';
      return;
    }

    this.loading = true;
    const req$ =
      this.mode === 'register'
        ? this.api.register(this.name.trim(), this.email.trim(), this.password)
        : this.api.login(this.email.trim(), this.password);

    req$.subscribe({
      next: (res) => {
        this.loading = false;
        this.cdr.detectChanges();
        if (this.mode === 'login' && res.profile?.onboarding_completed) {
          this.router.navigateByUrl('/matches');
        } else {
          this.router.navigateByUrl('/chat');
        }
      },
      error: (err) => {
        this.loading = false;
        this.errorMsg =
          err?.error?.error || 'Could not sign in right now. Please check your details and try again.';
        this.cdr.detectChanges();
      },
    });
  }

  continueAsGuest(): void {
    this.errorMsg = '';
    this.guestLoading = true;
    this.cdr.detectChanges();
    this.api.startGuestSession().subscribe({
      next: () => {
        this.guestLoading = false;
        this.cdr.detectChanges();
        this.router.navigateByUrl('/chat');
      },
      error: () => {
        this.guestLoading = false;
        this.errorMsg = 'Backend server unreachable. Make sure the BrocAi server is running.';
        this.cdr.detectChanges();
      },
    });
  }
}
