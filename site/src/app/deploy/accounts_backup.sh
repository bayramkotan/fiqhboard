#!/usr/bin/env bash
# fiqhboard.com — a backup of the accounts (users.db and the uploads) into fiqhboard-db/accounts/backups; the last 30
# kept; accounts in the bin for more than 30 days leave it. For every day, hPanel → Cron Jobs:
#     bash $HOME/domains/fiqhboard.com/public_html/app/deploy/accounts_backup.sh >/dev/null 2>&1
set -euo pipefail
. "$(dirname "$0")/_site.sh"
"$PHP" "$SITE/app/accounts.php" --backup auto
