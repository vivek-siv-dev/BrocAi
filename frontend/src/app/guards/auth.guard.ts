import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { BrocAiApiService } from '../services/brocai-api.service';

export const authGuard: CanActivateFn = () => {
  const api = inject(BrocAiApiService);
  const router = inject(Router);
  if (api.hasToken()) {
    return true;
  }
  return router.createUrlTree(['/register']);
};
