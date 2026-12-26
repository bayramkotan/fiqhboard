<?php
// fiqhboard.com — the one entry of the pages that are not files: the accounts, the shared translations, the admin
// panel and the translations' API (.htaccess sends every path with no file here). The site's own pages stay static.
declare(strict_types=1);

// php -S (local runs and the tests): files as they are; app/ stays closed, as .htaccess keeps it on the server
if (PHP_SAPI === 'cli-server') {
    $path = parse_url($_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH);
    $file = __DIR__ . $path;
    if ($path === '/') {
        $file = __DIR__ . '/index.html';
    }
    if (str_starts_with($path, '/app/')) {
        http_response_code(403);
        exit;
    }
    if (is_file($file) && !str_ends_with($file, '.php')) {
        if ($path === '/') {
            readfile($file);
            exit;
        }
        return false;
    }
}

require __DIR__ . '/app/config.php';
require __DIR__ . '/app/layout.php';
require __DIR__ . '/app/accounts.php';
require __DIR__ . '/app/admin.php';
require __DIR__ . '/app/paragraphs.php';

$path = trim(rawurldecode(strtok($_SERVER['REQUEST_URI'] ?? '/', '?')), '/');
$parts = $path === '' ? [] : explode('/', $path);
header('X-Content-Type-Options: nosniff');

try {
    if (($parts[0] ?? '') === 'api') {
        tr_api(array_slice($parts, 1));                    // JSON; ends the request
    }
    $page = acc_route($parts);
    if ($page === null) {
        http_response_code(404);
        $page = ['404', '<div class="acc"><section class="acc-card acc-narrow"><h1>404</h1><p><a href="/">fiqhboard.com</a></p></section></div>', ''];
    } else {
        header('Cache-Control: private, no-store');
        header('X-Frame-Options: DENY');
        header('X-Robots-Tag: noindex');
    }
    [$title, $body, $active] = $page;
    echo layout($title, $body, $active);
} catch (Throwable $e) {
    error_log('fiqhboard.com: ' . $e->getMessage() . ' @ ' . $e->getFile() . ':' . $e->getLine());
    http_response_code(500);
    echo layout('500', '<div class="acc"><section class="acc-card acc-narrow"><h1>500</h1><p class="acc-note bad">'
        . h(lang() === 'tr' ? 'Bir şey ters gitti; birazdan yeniden deneyin.' : (lang() === 'ar' ? 'حدث خطأ؛ أعد المحاولة بعد قليل.' : 'Something went wrong; try again in a moment.'))
        . '</p></section></div>');
}
