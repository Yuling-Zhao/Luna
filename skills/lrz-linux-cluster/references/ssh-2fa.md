# SSH And 2FA

Sources:

- https://doku.lrz.de/access-and-login-to-the-linux-cluster-10745974.html
- https://doku.lrz.de/linux-cluster-10745672.html

Use local corpus search for exact 2FA setup steps, SSH fingerprint details, token-specific instructions, or policy-sensitive login behavior.

Key points:

- 2FA is mandatory for Linux Cluster access.
- Configure 2FA before attempting normal cluster login.
- Supported login factors include TOTP, YubiKey, TAN list, and PUSH, with different support levels.
- LRZ recommends multiple tokens so the user is not locked out if a phone or app is lost.
- TOTP users enter the one-time password from the authenticator app when prompted.
- PUSH users press Enter at the 2FA prompt and approve the mobile notification.
- YubiKey users touch the hardware token when prompted.
- Users with multiple LRZ user IDs must configure 2FA separately for each account.
