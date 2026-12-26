#!/usr/bin/env bash
# fiqhboard.com — the e-mail the accounts send (verification, sign-in links, message notices): no-reply@fiqhboard.com
# over Hostinger's SMTP. Make the mailbox first (hPanel → Emails). Its password is asked here (not shown, not kept in
# the shell's history) and written only to fiqhboard-db/accounts/mail.json beside the site, outside the web root,
# readable by this user alone. Enter on an empty password skips it (PHP's mail() is tried until then).
set -euo pipefail
. "$(dirname "$0")/_site.sh"
mkdir -p "$DATA/accounts"
chmod 700 "$DATA" "$DATA/accounts"
FROM="${MAIL_FROM:-no-reply@fiqhboard.com}"
HOST="${MAIL_HOST:-smtp.hostinger.com}"
PORT="${MAIL_PORT:-465}"
read -r -s -p "Password of $FROM (Enter: later): " one; echo
if [ -z "$one" ]; then echo "Skipped; run it again when the mailbox is ready:  bash $0"; exit 0; fi
printf '%s' "$one" | FROM="$FROM" HOST="$HOST" PORT="$PORT" "$PHP" -r '
  $c = ["host" => getenv("HOST"), "port" => (int) getenv("PORT"), "user" => getenv("FROM"), "pass" => stream_get_contents(STDIN),
        "from" => getenv("FROM"), "name" => "fiqhboard"];
  echo json_encode($c, JSON_UNESCAPED_SLASHES | JSON_PRETTY_PRINT), "\n";' > "$DATA/accounts/mail.json"
chmod 600 "$DATA/accounts/mail.json"
echo "Written: $DATA/accounts/mail.json ($FROM via $HOST:$PORT) — test it at https://fiqhboard.com/admin/mail"
