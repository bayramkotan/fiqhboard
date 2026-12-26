#!/usr/bin/env bash
# fiqhboard.com — an account of the team: opened as admin (or super admin with --super), or an existing account raised;
# the name and e-mail come as arguments or are asked, the password is asked (not shown, not kept in the history). For
# an existing account an empty password keeps its own. After signing in, set up the two-step sign-in.
#     bash ~/domains/fiqhboard.com/public_html/app/deploy/admin_account.sh bayram you@example.com --super
set -euo pipefail
. "$(dirname "$0")/_site.sh"
NAME="${1:-}"; EMAIL="${2:-}"; shift $(( $# < 2 ? $# : 2 )) || true
[ -n "$NAME" ] || read -r -p "Username (3-24 small letters, digits, . _ -): " NAME
[ -n "$EMAIL" ] || read -r -p "E-mail of @$NAME: " EMAIL
read -r -s -p "Password for @$NAME (at least 10 characters; Enter keeps an existing account's): " one; echo
if [ -n "$one" ]; then
  read -r -s -p "Again: " two; echo
  [ "$one" = "$two" ] || { echo "The two do not match; nothing written."; exit 1; }
fi
printf '%s' "$one" | "$PHP" "$SITE/app/accounts.php" --admin "$NAME" "$EMAIL" "$@"
echo "The panel: https://fiqhboard.com/admin"
