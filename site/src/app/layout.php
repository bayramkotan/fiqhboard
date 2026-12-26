<?php
// fiqhboard.com — the page around the account pages: the site's own header (as book.html has it), the three languages
// these pages are written in, the account chip, and a short footer.
declare(strict_types=1);

const LAYOUT_T = [
    'nav_compare' => ['tr' => 'Çevrimiçi karşılaştır', 'en' => 'Compare online', 'ar' => 'قارن على الشبكة'],
    'nav_books' => ['tr' => 'Kitaplar', 'en' => 'Books', 'ar' => 'الكتب'],
    'nav_cli' => ['tr' => 'Komut satırı', 'en' => 'Command line', 'ar' => 'سطر الأوامر'],
    'nav_download' => ['tr' => 'İndir', 'en' => 'Download', 'ar' => 'التنزيل'],
    'tagline' => ['tr' => 'Dört mezhebin görüşleri, kaynaklarıyla.', 'en' => 'The four schools\' positions, with their sources.', 'ar' => 'أقوال المذاهب الأربعة بمصادرها.'],
];

function lt(string $key): string
{
    return LAYOUT_T[$key][lang()] ?? LAYOUT_T[$key]['en'];
}

function layout(string $title, string $body, string $active = ''): string
{
    $lang = lang();
    $dir = lang_dir();
    $v = h(SITE_VERSION);
    $full = h(($title !== '' ? $title . ' — ' : '') . 'fiqhboard');
    $here = strtok($_SERVER['REQUEST_URI'] ?? '/', '?');
    $langs = '';
    foreach (PAGE_LANGS as $code) {
        $q = $_GET;
        $q['lang'] = $code;
        $langs .= '<a href="' . h($here . '?' . http_build_query($q)) . '" hreflang="' . $code . '" lang="' . $code . '"'
                . ($code === $lang ? ' aria-current="true"' : '') . '>' . h(LANGS[$code][0]) . '</a>';
    }
    $nav = '<a href="/compare.html">' . h(lt('nav_compare')) . '</a><a href="/book.html">' . h(lt('nav_books')) . '</a>'
         . '<a href="/cli.html">' . h(lt('nav_cli')) . '</a><a href="/#download">' . h(lt('nav_download')) . '</a>';
    $chip = acc_masthead();
    $year = date('Y');
    $privacy = h(at('join_privacy'));
    $tag = h(lt('tagline'));
    return <<<HTML
<!doctype html>
<html lang="{$lang}" dir="{$dir}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{$full}</title>
<link rel="icon" href="/favicon.ico">
<link rel="stylesheet" href="/fonts.css?v={$v}">
<link rel="stylesheet" href="/style.css?v={$v}">
<link rel="stylesheet" href="/account.css?v={$v}">
<script>try{var m=localStorage.getItem('fiqhboard.theme');if(m)document.documentElement.dataset.theme=m}catch(e){}</script>
</head>
<body class="acc-page">
<header class="top">
  <a class="brand" href="/"><img src="/img/icon.png" alt="" width="30" height="30"><span>fiqhboard</span><span class="arabic wm-ar">فقه</span></a>
  <nav>{$nav}</nav>
  <nav class="acc-langs-top" aria-label="Language">{$langs}</nav>
  {$chip}
</header>
<main id="main">
{$body}
</main>
<footer class="foot-mini"><span>{$tag}</span><a href="/account/privacy">{$privacy}</a><span>© {$year} <a href="https://kotan.tech">Kotan Tech</a></span><span>fiqhboard.com {$v}</span></footer>
</body>
</html>
HTML;
}
