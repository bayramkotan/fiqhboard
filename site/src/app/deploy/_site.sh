# fiqhboard.com — where the site and its data are, for the scripts beside this one: they ship inside the site
# (public_html/app/deploy, closed to the web by app/.htaccess) and are run over SSH.
PHP="${PHP:-php}"
SITE="${FQB_WEB_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"
DATA="${FQB_WEB_DATA:-$(dirname "$SITE")/fiqhboard-db}"
