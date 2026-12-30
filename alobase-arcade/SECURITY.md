# Security

These are static, offline-capable pages. What was checked before publishing (30 Dec 2026):

| Area | State |
|---|---|
| Secrets, keys, e-mail addresses, phone numbers in the code | None found |
| Third-party requests | None. Fonts are embedded; Google Fonts was removed |
| Content-Security-Policy | On every page. Scripts are pinned by SHA-256, everything else is denied by default |
| `eval`, `new Function`, `document.write`, inline event attributes | Not used |
| Player names | Escaped or written as text. Tested with an HTML injection string |
| Saved progress (`localStorage`) | Treated as untrusted: rebuilt or rejected field by field. Tested with malformed data |
| Personal data | Nothing leaves the device. The word game stores the player name you type, in that browser only |

Limits: this is a basic review with automated tests, not an external audit. GitHub Pages cannot send response headers, so clickjacking protection (`frame-ancestors`) is not available there.

Found something? Please open a private security advisory on this repository.
