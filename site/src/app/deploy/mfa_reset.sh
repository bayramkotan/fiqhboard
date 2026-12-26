#!/usr/bin/env bash
# fiqhboard.com — the two-step sign-in of an account off (a lost phone); its sessions end.
#     bash ~/domains/fiqhboard.com/public_html/app/deploy/mfa_reset.sh bayram
set -euo pipefail
. "$(dirname "$0")/_site.sh"
[ $# -ge 1 ] || { echo "usage: bash $0 USERNAME"; exit 2; }
"$PHP" "$SITE/app/accounts.php" --reset-mfa "$1"
