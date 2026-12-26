#!/usr/bin/env bash
# fiqhboard.com — after every deploy: the accounts' folder outside the web root, the database made or brought up to
# date, and, only the first time, the e-mail (mail_setup.sh) and the first super admin (admin_account.sh --super).
set -euo pipefail
. "$(dirname "$0")/_site.sh"
mkdir -p "$DATA/accounts"
chmod 700 "$DATA" "$DATA/accounts"
"$PHP" "$SITE/app/accounts.php" --has-super >/dev/null 2>&1 && HAS=1 || HAS=0
[ -f "$DATA/accounts/mail.json" ] || [ -f "$DATA/accounts/mail.skip" ] || {
  bash "$(dirname "$0")/mail_setup.sh"; [ -f "$DATA/accounts/mail.json" ] || touch "$DATA/accounts/mail.skip"; }
[ "$HAS" = 1 ] || bash "$(dirname "$0")/admin_account.sh" "${1:-}" "${2:-}" --super
chmod 600 "$DATA/accounts/users.db" 2>/dev/null || true
echo "fiqhboard.com accounts: $DATA/accounts ready."
