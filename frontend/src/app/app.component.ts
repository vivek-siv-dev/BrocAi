import { Component, OnInit, inject } from '@angular/core';
import { IonApp, IonRouterOutlet } from '@ionic/angular';
import { BrocAiApiService } from './services/brocai-api.service';
import { ThemeService } from './services/theme.service';

@Component({
  selector: 'app-root',
  templateUrl: 'app.component.html',
  imports: [IonApp, IonRouterOutlet],
})
export class AppComponent implements OnInit {
  private readonly api = inject(BrocAiApiService);
  // Inject ThemeService at root so saved/system theme applies immediately on startup
  private readonly theme = inject(ThemeService);

  ngOnInit(): void {
    this.theme.setTheme(this.theme.currentTheme);
    if (this.api.hasToken()) {
      this.api.fetchMe().subscribe({
        error: () => {
          this.api.logout();
        },
      });
    }
  }
}
