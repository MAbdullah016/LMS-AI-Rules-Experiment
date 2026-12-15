import { ChangeDetectionStrategy, Component } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { PortalHeaderComponent } from '../../chrome/portal-header/portal-header.component';

/** Frame for sign-in and forgot-password: header + a centred card. */
@Component({
  selector: 'lms-auth-shell',
  standalone: true,
  imports: [RouterOutlet, PortalHeaderComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './auth-shell.component.html',
  styleUrl: './auth-shell.component.css',
})
export class AuthShellComponent {}
