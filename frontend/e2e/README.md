# Dashboard API key contract check

Run this check in GitHub Actions under the project runtime rules.
The dashboard job builds the app and runs four Chromium cases with one worker.
It uses synthetic credentials and intercepts the HTTP boundary.
The fixture writer uses the actual backend response models.
No live service or account participates in the check.

The cases cover new-key display and clipboard copying, reload privacy, scope defaults, and revocation.
Playwright owns the preview server and sends SIGTERM during cleanup.
The JSON report and fixture remain available as job artifacts.
