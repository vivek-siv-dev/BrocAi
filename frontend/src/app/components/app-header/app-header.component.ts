import { CommonModule } from '@angular/common';
import { ChangeDetectorRef, Component, Input, OnInit, inject } from '@angular/core';
import { Router, RouterLink, RouterLinkActive } from '@angular/router';
import { BrocAiApiService } from '../../services/brocai-api.service';
import { ThemeService } from '../../services/theme.service';

@Component({
  selector: 'app-brocai-header',
  standalone: true,
  imports: [CommonModule, RouterLink, RouterLinkActive],
  template: `
    <header class="app-header">
      <div class="header-shell">
        <a routerLink="/home" class="brand">
          <img
            src="/assets/icon/brocai-official-icon.png"
            alt="BrocAi official icon"
            class="brand-mark-img"
          />
          <div class="brand-text">
            <span class="brand-name">Broc<span>Ai</span></span>
            <span class="brand-sub">MINDFUL MATRIMONY</span>
          </div>
        </a>

        <nav class="nav-links" *ngIf="loggedIn" aria-label="Main navigation">
          <a routerLink="/chat" routerLinkActive="active" class="nav-pill" *ngIf="!onboardingCompleted; else recapLink">
            <span class="dot"></span>
            Friend Chat
          </a>
          <ng-template #recapLink>
            <a routerLink="/chat" routerLinkActive="active" class="nav-pill">
              BrocAi Summary
            </a>
          </ng-template>
          <a routerLink="/matches" routerLinkActive="active" class="nav-pill">
            Mind Matches
          </a>
          <a routerLink="/connections" routerLinkActive="active" class="nav-pill">
            Connections
          </a>
          <a routerLink="/profile" routerLinkActive="active" class="nav-pill">
            Profile
          </a>
          <a *ngIf="isAdmin" routerLink="/admin-panel" routerLinkActive="active" class="nav-pill">
            Admin
          </a>
        </nav>

        <div class="header-actions">
          <button
            type="button"
            class="theme-toggle-btn"
            (click)="toggleTheme()"
            [title]="isDark ? 'Switch to Light Mode' : 'Switch to Dark Mode'"
            [attr.aria-pressed]="isDark"
            aria-label="Toggle color theme"
          >
            <svg *ngIf="isDark" viewBox="0 0 24 24" aria-hidden="true">
              <circle cx="12" cy="12" r="4" />
              <path
                d="M12 2v2m0 16v2M4.93 4.93l1.42 1.42m11.3 11.3 1.42 1.42M2 12h2m16 0h2M4.93 19.07l1.42-1.42m11.3-11.3 1.42-1.42"
              />
            </svg>
            <svg *ngIf="!isDark" viewBox="0 0 24 24" aria-hidden="true">
              <path d="M20.3 15.1A8.5 8.5 0 0 1 8.9 3.7 8.6 8.6 0 1 0 20.3 15.1Z" />
            </svg>
          </button>

          <ng-container *ngIf="loggedIn; else guestActions">
            <a routerLink="/profile" class="user-chip" title="Open My Profile">
              <img
                *ngIf="profilePictureUrl; else headerInitial"
                [src]="profilePictureUrl"
                alt="User avatar"
                class="header-avatar-img"
              />
              <ng-template #headerInitial>
                <span class="avatar-dot">{{ profileInitial }}</span>
              </ng-template>
              <span class="user-chip-name">{{ profileName || 'My Profile' }}</span>
            </a>
            <button type="button" class="signout-btn" (click)="onLogout()">Sign Out</button>
          </ng-container>
          <ng-template #guestActions>
            <a routerLink="/register" [queryParams]="{ mode: 'login' }" class="ghost-link">Sign In</a>
            <a routerLink="/register" class="brocai-btn-primary nav-cta">Get Started</a>
          </ng-template>
        </div>
      </div>
    </header>

    <!-- Platform-Friendly Bottom Navigation Dock on Mobile -->
    <nav class="mobile-dock" [class.with-admin]="isAdmin" *ngIf="loggedIn" aria-label="Mobile navigation">
      <a routerLink="/chat" routerLinkActive="active" class="dock-item">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z" />
        </svg>
        <span>Chat</span>
      </a>
      <a routerLink="/matches" routerLinkActive="active" class="dock-item">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z" />
        </svg>
        <span>Matches</span>
      </a>
      <a routerLink="/connections" routerLinkActive="active" class="dock-item">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z" />
          <polyline points="22,6 12,13 2,6" />
        </svg>
        <span>Inbox</span>
      </a>
      <a routerLink="/profile" routerLinkActive="active" class="dock-item">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2" />
          <circle cx="12" cy="7" r="4" />
        </svg>
        <span>Profile</span>
      </a>
      <a *ngIf="isAdmin" routerLink="/admin-panel" routerLinkActive="active" class="dock-item">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />
        </svg>
        <span>Admin</span>
      </a>
    </nav>
  `,
  styles: [
    `
      .app-header {
        position: sticky;
        top: 0;
        z-index: 40;
        padding: 12px 20px 6px;
        pointer-events: none;
      }
      .header-shell {
        pointer-events: auto;
        max-width: 1240px;
        margin: 0 auto;
        padding: 9px 16px 9px 18px;
        border-radius: 9999px;
        background: var(--bg-glass);
        backdrop-filter: blur(20px) saturate(165%);
        -webkit-backdrop-filter: blur(20px) saturate(165%);
        border: 1px solid var(--border-hairline);
        box-shadow: var(--inner-highlight), var(--shadow-card);
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 14px;
      }
      .brand {
        display: inline-flex;
        align-items: center;
        gap: 10px;
        text-decoration: none;
        flex-shrink: 0;
      }
      .brand-mark-img {
        width: 40px;
        height: 40px;
        border-radius: 12px;
        object-fit: cover;
        border: 1px solid rgba(242, 210, 191, 0.34);
        box-shadow: 0 6px 16px rgba(109, 46, 104, 0.28);
        flex-shrink: 0;
      }
      .brand-text {
        display: flex;
        flex-direction: column;
        line-height: 1.05;
      }
      .brand-name {
        font-size: 20px;
        font-weight: 800;
        color: var(--text-primary);
        letter-spacing: -0.025em;
      }
      .brand-name span {
        color: var(--brocai-rose);
      }
      .brand-sub {
        font-size: 8px;
        font-weight: 700;
        letter-spacing: 0.2em;
        color: var(--text-secondary);
        margin-top: 2px;
      }
      .nav-links {
        display: flex;
        align-items: center;
        gap: 4px;
        background: var(--bg-subtle);
        padding: 4px;
        border-radius: 9999px;
        border: 1px solid var(--border-hairline);
      }
      .nav-pill {
        display: inline-flex;
        align-items: center;
        gap: 7px;
        padding: 8px 16px;
        border-radius: 9999px;
        font-size: 13.5px;
        font-weight: 600;
        color: var(--text-secondary);
        text-decoration: none;
        white-space: nowrap;
        transition: all 0.2s cubic-bezier(0.22, 1, 0.36, 1);
      }
      .nav-pill:hover {
        color: var(--text-primary);
        background: var(--bg-pill);
      }
      .nav-pill.active {
        background: linear-gradient(135deg, #3e1b4f 0%, #6d2e68 62%, #a9526c 100%);
        color: #ffffff;
        box-shadow: 0 6px 16px rgba(109, 46, 104, 0.32);
      }
      .dot {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: #4ecdc4;
        box-shadow: 0 0 8px rgba(78, 205, 196, 0.8);
      }
      .header-actions {
        display: flex;
        align-items: center;
        gap: 8px;
        flex-shrink: 0;
      }
      .theme-toggle-btn {
        width: 38px;
        height: 38px;
        border-radius: 9999px;
        border: 1px solid var(--border-hairline);
        background: var(--bg-elevated);
        color: var(--text-primary);
        display: grid;
        place-items: center;
        cursor: pointer;
        transition: transform 0.2s ease, border-color 0.2s ease;
      }
      .theme-toggle-btn svg {
        width: 17px;
        height: 17px;
        fill: none;
        stroke: currentColor;
        stroke-width: 1.9;
        stroke-linecap: round;
        stroke-linejoin: round;
      }
      .theme-toggle-btn:hover {
        transform: rotate(16deg) scale(1.05);
        border-color: var(--brocai-rose);
      }
      .user-chip {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 4px 13px 4px 5px;
        border-radius: 9999px;
        background: var(--bg-elevated);
        border: 1px solid var(--border-hairline);
        color: var(--text-primary);
        font-size: 13px;
        font-weight: 700;
        text-decoration: none;
        transition: transform 0.15s ease, border-color 0.15s ease;
      }
      .user-chip:hover {
        transform: translateY(-1px);
        border-color: var(--brocai-rose);
      }
      .header-avatar-img {
        width: 28px;
        height: 28px;
        border-radius: 50%;
        object-fit: cover;
      }
      .avatar-dot {
        width: 28px;
        height: 28px;
        border-radius: 50%;
        background: linear-gradient(135deg, #3e1b4f, #a9526c);
        color: #ffffff;
        display: grid;
        place-items: center;
        font-size: 12px;
        font-weight: 800;
      }
      .signout-btn {
        background: transparent;
        border: 1px solid var(--border-strong);
        color: var(--text-plum);
        border-radius: 9999px;
        padding: 8px 14px;
        font-size: 12.5px;
        font-weight: 600;
        cursor: pointer;
        transition: background 0.15s ease, border-color 0.15s ease;
      }
      .signout-btn:hover {
        background: var(--bg-elevated);
        border-color: var(--brocai-rose);
      }
      .ghost-link {
        color: var(--text-plum);
        font-weight: 600;
        font-size: 13.5px;
        text-decoration: none;
        padding: 8px 14px;
        border-radius: 9999px;
        transition: background 0.15s ease;
      }
      .ghost-link:hover {
        background: var(--bg-pill);
      }
      .nav-cta {
        padding: 9px 18px;
        font-size: 13.5px;
      }
      .mobile-dock {
        display: none;
      }
      @media (max-width: 1024px) {
        .app-header {
          padding: 10px 14px 6px;
        }
        .header-shell {
          padding: 7px 10px 7px 12px;
          gap: 8px;
        }
        .brand-mark-img {
          width: 34px;
          height: 34px;
        }
        .brand-name {
          font-size: 17px;
        }
        .brand-sub,
        .user-chip-name {
          display: none;
        }
        .user-chip {
          padding: 2px;
        }
        .theme-toggle-btn {
          width: 34px;
          height: 34px;
        }
        .header-actions {
          gap: 6px;
        }
        .nav-pill {
          padding: 6px 10px;
          font-size: 12px;
        }
        .signout-btn {
          padding: 6px 10px;
          font-size: 11.5px;
          white-space: nowrap;
        }
      }
      @media (max-width: 720px) {
        .app-header {
          padding: 10px 12px 4px;
        }
        .header-shell {
          padding: 8px 12px 8px 14px;
        }
        .nav-links {
          display: none;
        }
        .mobile-dock {
          position: fixed;
          left: 12px;
          right: 12px;
          bottom: calc(10px + env(safe-area-inset-bottom, 0px));
          z-index: 60;
          display: grid;
          grid-template-columns: repeat(4, 1fr);
          gap: 4px;
          padding: 6px;
          border-radius: 24px;
          background: var(--dock-bg);
          backdrop-filter: blur(22px) saturate(170%);
          -webkit-backdrop-filter: blur(22px) saturate(170%);
          border: 1px solid var(--dock-border);
          box-shadow: var(--shadow-elevated);
        }
        .mobile-dock.with-admin {
          grid-template-columns: repeat(5, 1fr);
        }
        .dock-item {
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          gap: 4px;
          padding: 8px 4px;
          border-radius: 18px;
          color: var(--dock-text);
          text-decoration: none;
          font-size: 11px;
          font-weight: 600;
          transition: all 0.18s ease;
        }
        .dock-item svg {
          width: 19px;
          height: 19px;
          fill: none;
          stroke: currentColor;
          stroke-width: 1.9;
          stroke-linecap: round;
          stroke-linejoin: round;
        }
        .dock-item.active {
          background: var(--dock-active-bg);
          color: var(--dock-active-text);
          box-shadow: 0 6px 14px rgba(62, 27, 79, 0.25);
        }
      }
    `,
  ],
})
export class AppHeaderComponent implements OnInit {
  private readonly api = inject(BrocAiApiService);
  private readonly themeService = inject(ThemeService);
  private readonly router = inject(Router);
  private readonly cdr = inject(ChangeDetectorRef);

  @Input() subtitle = '';

  ngOnInit(): void {
    this.api.profile$.subscribe(() => this.cdr.markForCheck());
    this.themeService.theme$.subscribe(() => this.cdr.markForCheck());
  }

  get isDark(): boolean {
    return this.themeService.isDark;
  }

  toggleTheme(): void {
    this.themeService.toggle();
    this.cdr.detectChanges();
  }

  get loggedIn(): boolean {
    return this.api.hasToken();
  }

  get onboardingCompleted(): boolean {
    return Boolean(this.api.currentProfile?.onboarding_completed);
  }

  get isAdmin(): boolean {
    return this.api.isAdmin;
  }

  get profileName(): string {
    return this.api.currentProfile?.display_name || '';
  }

  get profileInitial(): string {
    const name = this.profileName || 'B';
    return name.trim()[0]?.toUpperCase() || 'B';
  }

  get profilePictureUrl(): string | null {
    return this.api.currentProfile?.profile_picture_url || null;
  }

  onLogout(): void {
    this.api.logout();
    this.router.navigateByUrl('/home');
  }
}
