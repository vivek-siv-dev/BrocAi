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
      <div class="header-inner">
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

        <nav class="nav-links" *ngIf="loggedIn">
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
            aria-label="Toggle color theme"
          >
            {{ isDark ? '☀️' : '🌙' }}
          </button>

          <ng-container *ngIf="loggedIn; else guestActions">
            <a routerLink="/profile" class="mobile-profile-btn">👤 Profile</a>
            <a routerLink="/profile" class="user-chip" *ngIf="profileName" title="Open My Profile">
              <img
                *ngIf="profilePictureUrl; else headerEmoji"
                [src]="profilePictureUrl"
                alt="User avatar"
                class="header-avatar-img"
              />
              <ng-template #headerEmoji>
                <span class="avatar-dot">{{ profileEmoji }}</span>
              </ng-template>
              <span>{{ profileName }}</span>
            </a>
            <button type="button" class="signout-btn" (click)="onLogout()">Sign Out</button>
          </ng-container>
          <ng-template #guestActions>
            <a routerLink="/register" [queryParams]="{ mode: 'login' }" class="ghost-link">Sign In</a>
            <a routerLink="/register" class="brocai-btn-primary nav-cta">Chat with BrocAi</a>
          </ng-template>
        </div>
      </div>
    </header>

    <!-- Platform-Independent Floating Mobile Dock -->
    <nav class="mobile-dock" *ngIf="loggedIn" aria-label="Primary navigation">
      <a routerLink="/chat" routerLinkActive="active" class="dock-item">
        <span class="dock-icon">💬</span>
        <span>Chat</span>
      </a>
      <a routerLink="/matches" routerLinkActive="active" class="dock-item">
        <span class="dock-icon">✨</span>
        <span>Matches</span>
      </a>
      <a routerLink="/connections" routerLinkActive="active" class="dock-item">
        <span class="dock-icon">💌</span>
        <span>Inbox</span>
      </a>
      <a routerLink="/profile" routerLinkActive="active" class="dock-item">
        <span class="dock-icon">🧠</span>
        <span>Profile</span>
      </a>
    </nav>
  `,
  styles: [
    `
      .app-header {
        position: sticky;
        top: 0;
        z-index: 40;
        background: var(--bg-glass);
        backdrop-filter: blur(18px) saturate(140%);
        -webkit-backdrop-filter: blur(18px) saturate(140%);
        border-bottom: 1px solid var(--border-hairline);
      }
      .header-inner {
        max-width: 1280px;
        margin: 0 auto;
        padding: 12px 24px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 16px;
      }
      .brand {
        display: inline-flex;
        align-items: center;
        gap: 11px;
        text-decoration: none;
      }
      .brand-mark-img {
        width: 44px;
        height: 44px;
        border-radius: 12px;
        object-fit: cover;
        border: 1px solid rgba(242, 210, 191, 0.32);
        box-shadow: 0 8px 18px rgba(109, 46, 104, 0.34);
        flex-shrink: 0;
      }
      .brand-text {
        display: flex;
        flex-direction: column;
        line-height: 1.05;
      }
      .brand-name {
        font-size: 22px;
        font-weight: 800;
        color: var(--text-primary);
        letter-spacing: -0.02em;
      }
      .brand-name span {
        color: var(--brocai-rose);
      }
      .brand-sub {
        font-size: 8.5px;
        font-weight: 700;
        letter-spacing: 0.2em;
        color: var(--text-secondary);
        margin-top: 2px;
      }
      .nav-links {
        display: flex;
        align-items: center;
        gap: 6px;
        background: var(--bg-elevated);
        padding: 5px;
        border-radius: 999px;
        border: 1px solid var(--border-hairline);
        box-shadow: var(--shadow-card);
      }
      .nav-pill {
        display: inline-flex;
        align-items: center;
        gap: 7px;
        padding: 8px 16px;
        border-radius: 999px;
        font-size: 13.5px;
        font-weight: 600;
        color: var(--text-secondary);
        text-decoration: none;
        transition: all 0.2s cubic-bezier(0.22, 1, 0.36, 1);
      }
      .nav-pill:hover {
        color: var(--text-primary);
        background: var(--bg-pill);
      }
      .nav-pill.active {
        background: linear-gradient(135deg, #3e1b4f 0%, #6d2e68 62%, #a9526c 100%);
        color: #ffffff;
        box-shadow: 0 8px 18px rgba(109, 46, 104, 0.32);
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
        gap: 10px;
      }
      .theme-toggle-btn {
        width: 36px;
        height: 36px;
        border-radius: 50%;
        border: 1px solid var(--border-hairline);
        background: var(--bg-elevated);
        color: var(--text-primary);
        font-size: 16px;
        display: grid;
        place-items: center;
        cursor: pointer;
        transition: transform 0.18s ease, border-color 0.18s ease;
      }
      .theme-toggle-btn:hover {
        transform: rotate(15deg) scale(1.06);
        border-color: var(--brocai-champagne);
      }
      .user-chip {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 5px 14px 5px 6px;
        border-radius: 999px;
        background: var(--bg-elevated);
        border: 1px solid var(--border-hairline);
        color: var(--text-primary);
        font-size: 13px;
        font-weight: 700;
        text-decoration: none;
        transition: transform 0.15s ease;
      }
      .user-chip:hover {
        transform: translateY(-1px);
      }
      .header-avatar-img {
        width: 26px;
        height: 26px;
        border-radius: 50%;
        object-fit: cover;
      }
      .avatar-dot {
        width: 26px;
        height: 26px;
        border-radius: 50%;
        background: var(--bg-pill);
        display: grid;
        place-items: center;
        font-size: 13px;
      }
      .signout-btn {
        background: transparent;
        border: 1px solid var(--border-strong);
        color: var(--text-plum);
        border-radius: 999px;
        padding: 7px 14px;
        font-size: 12.5px;
        font-weight: 600;
        cursor: pointer;
        transition: background 0.15s ease;
      }
      .signout-btn:hover {
        background: var(--bg-elevated);
      }
      .ghost-link {
        color: var(--text-plum);
        font-weight: 600;
        font-size: 14px;
        text-decoration: none;
        padding: 8px 14px;
      }
      .nav-cta {
        padding: 10px 18px;
        font-size: 13.5px;
        text-decoration: none;
      }
      .mobile-dock {
        display: none;
      }
      .mobile-profile-btn {
        display: none;
        text-decoration: none;
        background: var(--bg-pill);
        color: var(--text-plum);
        border: 1px solid var(--border-hairline);
        border-radius: 999px;
        padding: 7px 13px;
        font-size: 12.5px;
        font-weight: 700;
      }
      @media (max-width: 860px) {
        .header-inner {
          padding: 10px 16px;
        }
        .nav-links,
        .user-chip {
          display: none;
        }
        .mobile-profile-btn {
          display: inline-flex;
          align-items: center;
          gap: 5px;
        }
        .mobile-dock {
          position: fixed;
          left: 14px;
          right: 14px;
          bottom: calc(12px + env(safe-area-inset-bottom, 0px));
          z-index: 60;
          display: grid;
          grid-template-columns: repeat(4, 1fr);
          gap: 4px;
          padding: 6px;
          border-radius: 22px;
          background: rgba(18, 8, 28, 0.92);
          backdrop-filter: blur(22px) saturate(160%);
          -webkit-backdrop-filter: blur(22px) saturate(160%);
          border: 1px solid rgba(242, 210, 191, 0.22);
          box-shadow: 0 20px 46px rgba(6, 2, 12, 0.55);
        }
        .dock-item {
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          gap: 2px;
          padding: 8px 4px;
          border-radius: 16px;
          color: #cbbfe0;
          text-decoration: none;
          font-size: 11px;
          font-weight: 600;
          transition: all 0.18s ease;
        }
        .dock-icon {
          font-size: 16px;
          line-height: 1.1;
        }
        .dock-item.active {
          background: linear-gradient(135deg, rgba(242, 210, 191, 0.26), rgba(169, 44, 92, 0.36));
          color: #ffffff;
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

  get profileEmoji(): string {
    return this.api.currentProfile?.avatar_emoji || '✨';
  }

  get profilePictureUrl(): string | null {
    return this.api.currentProfile?.profile_picture_url || null;
  }

  onLogout(): void {
    this.api.logout();
    this.router.navigateByUrl('/home');
  }
}
