#!/usr/bin/env bash
# fiqhboard.com — restore a backup of the accounts (the state before it is backed up first).
#     bash ~/domains/fiqhboard.com/public_html/app/deploy/accounts_restore.sh accounts-YYYYMMDD-HHMMSS.zip
set -euo pipefail
. "$(dirname "$0")/_site.sh"
[ $# -ge 1 ] || { echo "usage: bash $0 accounts-YYYYMMDD-HHMMSS.zip"; ls -1t "$DATA/accounts/backups" 2>/dev/null | head; exit 2; }
"$PHP" "$SITE/app/accounts.php" --restore "$1"
