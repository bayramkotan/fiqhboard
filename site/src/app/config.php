<?php
// fiqhboard.com — what the accounts need around them: where their data lives, the site's languages, the few helpers
// isnady.net's lib.php and i18n.php give its accounts. The pages of the site stay static (index.html, compare.html,
// book.html, cli.html); only the accounts, the shared translations and the admin panel run here (site.php).
//
// The data lives OUTSIDE public_html, in fiqhboard-db/ beside it (~/domains/fiqhboard.com/fiqhboard-db on Hostinger):
// the deploy empties public_html and uploads the new site, and never touches the accounts. FQB_WEB_DATA puts it
// anywhere else (the tests and php -S runs).
declare(strict_types=1);

define('FQB_DATA', getenv('FQB_WEB_DATA') ?: dirname(__DIR__, 2) . '/fiqhboard-db');
define('SITE_VERSION', '{{VERSION}}');
define('SITE_ROOT', dirname(__DIR__));

// the site's nineteen languages (i18n-langs.js): name and direction. The account pages speak Turkish, English and
// Arabic, as isnady.net's do; the others read them in English, in their own direction
const LANGS = [
    'en' => ['English', 'ltr'], 'tr' => ['Türkçe', 'ltr'], 'ar' => ['العربية', 'rtl'], 'fr' => ['Français', 'ltr'],
    'de' => ['Deutsch', 'ltr'], 'es' => ['Español', 'ltr'], 'id' => ['Bahasa Indonesia', 'ltr'], 'ms' => ['Bahasa Melayu', 'ltr'],
    'ru' => ['Русский', 'ltr'], 'kk' => ['Қазақша', 'ltr'], 'tt' => ['Татарча', 'ltr'], 'az' => ['Azərbaycan türkcəsi', 'ltr'],
    'uz' => ['Oʻzbekcha', 'ltr'], 'bs' => ['Bosanski', 'ltr'], 'sq' => ['Shqip', 'ltr'], 'fa' => ['فارسی', 'rtl'],
    'ur' => ['اردو', 'rtl'], 'bn' => ['বাংলা', 'ltr'], 'ta' => ['தமிழ்', 'ltr'],
];
const PAGE_LANGS = ['tr', 'en', 'ar'];

/** The reader's language: ?lang=, else the one the static pages chose (the fqb_lang cookie i18n.js writes), else the
 *  browser's, else English. Always one of the three the account pages are written in. */
function lang(): string
{
    static $lang = null;
    if ($lang !== null) {
        return $lang;
    }
    $want = (string) ($_GET['lang'] ?? '');
    if (isset(LANGS[$want])) {
        if (PHP_SAPI !== 'cli' && !headers_sent()) {
            setcookie('fqb_lang', $want, ['expires' => time() + 365 * 86400, 'path' => '/', 'samesite' => 'Lax']);
        }
    } else {
        $want = (string) ($_COOKIE['fqb_lang'] ?? '');
    }
    if (!isset(LANGS[$want])) {
        $want = substr(strtolower((string) ($_SERVER['HTTP_ACCEPT_LANGUAGE'] ?? '')), 0, 2);
    }
    $lang = in_array($want, PAGE_LANGS, true) ? $want : 'en';
    return $lang;
}

function lang_dir(): string
{
    return LANGS[lang()][1];
}

if (!function_exists('h')) {
    function h($s): string
    {
        return htmlspecialchars((string) $s, ENT_QUOTES, 'UTF-8');
    }
}

function n($x): string
{
    return number_format((float) $x, 0, '.', lang() === 'tr' ? '.' : ',');
}

/** The works of the books page (data/books.json, written by tools/build_site.py): id => "Author, Title". */
function site_books(): array
{
    static $books = null;
    if ($books === null) {
        $books = [];
        $raw = @file_get_contents(SITE_ROOT . '/data/books.json');
        $all = $raw ? json_decode($raw, true) : null;
        foreach (($all['works'] ?? []) as $w) {
            $books[(string) $w['id']] = ['latin' => (string) $w['latin'], 'ar' => (string) $w['ar']];
        }
    }
    return $books;
}
