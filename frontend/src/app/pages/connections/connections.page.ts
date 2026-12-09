import { CommonModule } from '@angular/common';
import { ChangeDetectorRef, Component, OnInit, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { IonContent } from '@ionic/angular';
import { AppHeaderComponent } from '../../components/app-header/app-header.component';
import { BrocAiApiService, ConnectionItem } from '../../services/brocai-api.service';

@Component({
  selector: 'app-connections',
  templateUrl: './connections.page.html',
  styleUrls: ['./connections.page.scss'],
  imports: [CommonModule, FormsModule, RouterLink, IonContent, AppHeaderComponent],
})
export class ConnectionsPage implements OnInit {
  private readonly api = inject(BrocAiApiService);
  private readonly router = inject(Router);
  private readonly cdr = inject(ChangeDetectorRef);

  connections: ConnectionItem[] = [];
  activeConn: ConnectionItem | null = null;
  draft = '';
  loading = true;
  sending = false;
  upgradingPrime = false;
  errorMsg = '';

  ngOnInit(): void {
    if (!this.api.hasToken()) {
      this.router.navigateByUrl('/register');
      return;
    }
    this.loadConnections();
  }

  get isPrime(): boolean {
    return Boolean(this.api.currentProfile?.is_prime);
  }

  formatRemaining(seconds?: number | null): string {
    if (seconds === null || seconds === undefined) return 'Unlimited (Prime)';
    if (seconds <= 0) return '1-Day Free Chat Ended';
    const hrs = Math.floor(seconds / 3600);
    const mins = Math.floor((seconds % 3600) / 60);
    return `${hrs}h ${mins}m left in 1-day free chat`;
  }

  loadConnections(): void {
    this.loading = true;
    this.cdr.detectChanges();
    this.api.getConnections().subscribe({
      next: (res) => {
        this.connections = res.connections || [];
        if (this.connections.length) {
          const prevId = this.activeConn?.id;
          this.activeConn =
            this.connections.find((c) => c.id === prevId) || this.connections[0];
        }
        this.loading = false;
        this.cdr.detectChanges();
      },
      error: () => {
        this.loading = false;
        this.cdr.detectChanges();
      },
    });
  }

  selectConnection(conn: ConnectionItem): void {
    this.activeConn = conn;
    this.errorMsg = '';
    this.cdr.detectChanges();
  }

  sendMessage(): void {
    const content = this.draft.trim();
    if (!content || !this.activeConn || this.sending) return;
    this.errorMsg = '';
    this.sending = true;
    this.draft = '';
    this.cdr.detectChanges();
    this.api.sendDirectMessage(this.activeConn.id, content).subscribe({
      next: (res) => {
        this.sending = false;
        const updated = res.connection;
        this.connections = this.connections.map((c) => (c.id === updated.id ? updated : c));
        this.activeConn = updated;
        this.cdr.detectChanges();
      },
      error: (err) => {
        this.sending = false;
        if (err?.error?.requires_prime && this.activeConn) {
          this.activeConn = { ...this.activeConn, is_chat_expired: true, requires_prime: true };
        }
        this.errorMsg = err?.error?.error || 'Could not send message.';
        this.cdr.detectChanges();
      },
    });
  }

  activatePrime(): void {
    this.upgradingPrime = true;
    this.errorMsg = '';
    this.cdr.detectChanges();
    this.api.upgradePrime().subscribe({
      next: () => {
        this.upgradingPrime = false;
        this.loadConnections();
      },
      error: () => {
        this.upgradingPrime = false;
        this.cdr.detectChanges();
      },
    });
  }
}
