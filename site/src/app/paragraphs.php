<?php
// fiqhboard.com 0.0.19 — the books translated paragraph by paragraph, by anyone with an account (2026-12-26: "herkesin
// siteye girip o kitapları kendi dillerinde eklemeleri, aynı isnady.net'teki gibi").
//
// A translation belongs to one paragraph of one page of a book, as the reader (book.js) and core/books.py cut the text:
// the work, the volume and page its edition prints, the paragraph's place on that page, and the first sixteen
// hexadecimal digits of the SHA-256 of the paragraph's letters (folded as core/normalize.py folds them), so that a
// translation whose Arabic changes in a later OpenITI version can be found and checked again. A translation waits
// until an editor who knows the language approves it; until then only its translator (and the editors) see it.
// Approved, it is shown to everyone under CC BY-SA 4.0 with the name it was sent under, and the apps read it from
// /api/tr/export. One approved translation stands for a paragraph in a language; approving a newer one replaces it.
declare(strict_types=1);

const TR_MAX = 6000;            // characters of one paragraph's translation
const TR_DAY = 400;             // translations one address may send in a day

const PT_T = [
    'p_queue' => ['tr' => 'Paragraf çevirileri', 'en' => 'Paragraph translations', 'ar' => 'ترجمات الفقرات'],
    'p_pending_n' => ['tr' => 'Onay bekleyen paragraflar', 'en' => 'Paragraphs waiting', 'ar' => 'فقرات تنتظر'],
    'p_approved_n' => ['tr' => 'Yayındaki paragraflar', 'en' => 'Paragraphs published', 'ar' => 'فقرات منشورة'],
    'p_todo' => ['tr' => '{n} paragraf bekliyor · {l}', 'en' => '{n} paragraphs waiting · {l}', 'ar' => '{n} فقرة تنتظر · {l}'],
    'p_x_title' => ['tr' => 'Yayındaki çeviriler (JSON)', 'en' => 'Published translations (JSON)', 'ar' => 'الترجمات المنشورة (JSON)'],
    'p_x_note' => ['tr' => 'Bir kitabın bir dildeki yayındaki paragraf çevirileri, uygulamaların okuduğu biçimde (CC BY-SA 4.0).', 'en' => 'A book\'s published paragraph translations in one language, as the apps read them (CC BY-SA 4.0).', 'ar' => 'ترجمات فقرات كتاب منشورة بلغة واحدة، بالصيغة التي تقرؤها التطبيقات (CC BY-SA 4.0).'],
    'p_whole' => ['tr' => 'Bütün bir meal gönderin', 'en' => 'Send a whole translation', 'ar' => 'أرسل ترجمة كاملة'],
    'p_mine' => ['tr' => 'Paragraf çevirilerim', 'en' => 'My paragraph translations', 'ar' => 'ترجماتي للفقرات'],
    'p_none_yet' => ['tr' => 'Henüz paragraf çevirmediniz. Kitaplar sayfasında bir kitap açın, dilinizi seçin ve bir paragrafın altındaki Çevir düğmesine basın.', 'en' => 'You have not translated a paragraph yet. Open a book on the Books page, choose your language and press Translate under a paragraph.', 'ar' => 'لم تترجم فقرة بعد. افتح كتابًا في صفحة الكتب، واختر لغتك، واضغط «ترجم» تحت الفقرة.'],
    'p_open_books' => ['tr' => 'Kitapları aç', 'en' => 'Open the books', 'ar' => 'افتح الكتب'],
    'p_st_pending' => ['tr' => 'İnceleniyor', 'en' => 'Waiting for review', 'ar' => 'قيد المراجعة'],
    'p_st_approved' => ['tr' => 'Yayında', 'en' => 'Published', 'ar' => 'منشورة'],
    'p_st_rejected' => ['tr' => 'Kabul edilmedi', 'en' => 'Not accepted', 'ar' => 'لم تُقبل'],
    'p_st_superseded' => ['tr' => 'Yerine yenisi geçti', 'en' => 'Replaced by a newer one', 'ar' => 'حلّت محلها أحدث'],
    'p_place' => ['tr' => 'Yer', 'en' => 'Place', 'ar' => 'الموضع'],
    'p_withdraw' => ['tr' => 'Geri çek', 'en' => 'Withdraw', 'ar' => 'اسحب'],
    'p_approve' => ['tr' => 'Onayla', 'en' => 'Approve', 'ar' => 'اعتمد'],
    'p_reject' => ['tr' => 'Reddet', 'en' => 'Reject', 'ar' => 'ارفض'],
    'p_note_ph' => ['tr' => 'Not (çevirmen görür)', 'en' => 'Note (the translator sees it)', 'ar' => 'ملاحظة (يراها المترجم)'],
    'p_original' => ['tr' => 'Arapça', 'en' => 'Arabic', 'ar' => 'العربية'],
    'p_translation' => ['tr' => 'Çeviri', 'en' => 'Translation', 'ar' => 'الترجمة'],
    'p_by' => ['tr' => 'Çeviren', 'en' => 'By', 'ar' => 'المترجم'],
    'p_source_pd' => ['tr' => 'Kamu malı: {s}', 'en' => 'Public domain: {s}', 'ar' => 'ملك عام: {s}'],
    'p_my_langs' => ['tr' => 'Dillerim', 'en' => 'My languages', 'ar' => 'لغاتي'],
    'p_all_books' => ['tr' => 'Bütün kitaplar', 'en' => 'All books', 'ar' => 'كل الكتب'],
    'p_all_langs' => ['tr' => 'Bütün diller', 'en' => 'All languages', 'ar' => 'كل اللغات'],
    'p_empty' => ['tr' => 'Bu süzgece uyan çeviri yok.', 'en' => 'No translation fits this filter.', 'ar' => 'لا ترجمة تطابق هذا الاختيار.'],
    'p_own_cannot' => ['tr' => 'Kendi çevirinizi başka bir editör onaylar.', 'en' => 'Another editor approves your own translation.', 'ar' => 'يعتمد ترجمتَك محرّرٌ آخر.'],
    'p_contributors' => ['tr' => 'Mütercimler', 'en' => 'Translators', 'ar' => 'المترجمون'],
    'p_contrib_lead' => ['tr' => 'Kitapları kendi dillerine çevirenler, yayındaki paragraf sayılarıyla. Siz de katılın: hesap açın, bir kitap açın ve bir paragrafın altındaki Çevir düğmesine basın.', 'en' => 'The people translating the books into their languages, with their published paragraphs. Join them: open an account, open a book and press Translate under a paragraph.', 'ar' => 'الذين يترجمون الكتب إلى لغاتهم، مع عدد فقراتهم المنشورة. انضم إليهم: افتح حسابًا، وافتح كتابًا، واضغط «ترجم» تحت الفقرة.'],
    'p_paras' => ['tr' => 'paragraf', 'en' => 'paragraphs', 'ar' => 'فقرة'],
    'p_join_cta' => ['tr' => 'Çevirmeye başla', 'en' => 'Start translating', 'ar' => 'ابدأ الترجمة'],
    'p_by_lang' => ['tr' => 'Dillere göre', 'en' => 'By language', 'ar' => 'حسب اللغة'],
    'p_by_book' => ['tr' => 'Kitaplara göre', 'en' => 'By book', 'ar' => 'حسب الكتاب'],
    'p_total' => ['tr' => '{n} paragraf yayında · {l} dil · {u} mütercim', 'en' => '{n} paragraphs published · {l} languages · {u} translators', 'ar' => '{n} فقرة منشورة · {l} لغة · {u} مترجمًا'],
    'p_nobody' => ['tr' => 'Henüz yayında çeviri yok; ilk siz olun.', 'en' => 'No translation is published yet; be the first.', 'ar' => 'لا ترجمة منشورة بعد؛ كن أول من يترجم.'],
    'p_stats_mine' => ['tr' => '{p} inceleniyor · {a} yayında · {r} kabul edilmedi', 'en' => '{p} waiting · {a} published · {r} not accepted', 'ar' => '{p} قيد المراجعة · {a} منشورة · {r} لم تُقبل'],
    'p_bulk' => ['tr' => 'Seçilenler', 'en' => 'Chosen', 'ar' => 'المختارة'],
    'p_changed' => ['tr' => 'Arapçası değişti', 'en' => 'The Arabic changed', 'ar' => 'تغيّر النص العربي'],
];

/** The table lives in the accounts' database (acc_db() makes it with the others). */
function tr_db_ready(): void
{
    acc_db();
}

/** A deleted account: its translations not yet approved go; the approved stay under the name they carry. */
function tr_forget_user(int $uid): void
{
    tr_db_ready();
    ax("DELETE FROM tr_paras WHERE user_id = ? AND status != 'approved'", [$uid]);
}

/** May this user approve translations? An editor, admin or super admin, with the two-step sign-in on. */
function tr_reviewer(?array $u): bool
{
    return $u !== null && acc_can('translations', $u) && (int) $u['totp_on'] === 1;
}

function tr_credit(array $u): string
{
    return $u['display_name'] !== '' ? $u['display_name'] : '@' . $u['username'];
}

function tr_lang_name(string $code): string
{
    return ACC_LANGS[$code] ?? $code;
}

function tr_book_name(string $work): string
{
    return site_books()[$work]['latin'] ?? $work;
}

function tr_place_link(array $r): string
{
    return '/book.html#' . rawurlencode($r['work']) . '/' . (int) $r['vol'] . '/' . (int) $r['page'];
}

function tr_status_label(string $s): string
{
    return at('p_st_' . (in_array($s, ['pending', 'approved', 'rejected', 'superseded'], true) ? $s : 'pending'));
}

/** Approve or reject one translation: [done, message]. Approving one replaces the paragraph's approved one. */
function tr_review(array $me, int $id, string $decision, string $note): array
{
    tr_db_ready();
    $r = aq1('SELECT * FROM tr_paras WHERE id = ?', [$id]);
    if (!$r || !tr_reviewer($me) || !in_array($decision, ['approve', 'reject'], true)) {
        return [false, at('a_cannot')];
    }
    if ((int) $r['user_id'] === (int) $me['id'] && !in_array($me['role'], ['super', 'admin'], true)) {
        return [false, at('p_own_cannot')];
    }
    $note = mb_substr(trim($note), 0, 1000);
    if ($decision === 'approve') {
        ax("UPDATE tr_paras SET status = 'superseded', updated_at = ? WHERE work = ? AND vol = ? AND page = ? AND para = ? AND language = ?
            AND status = 'approved' AND id != ?", [time(), $r['work'], $r['vol'], $r['page'], $r['para'], $r['language'], $id]);
    }
    ax('UPDATE tr_paras SET status = ?, reviewer_id = ?, reviewer = ?, review_note = ?, reviewed_at = ?, updated_at = ? WHERE id = ?',
       [$decision === 'approve' ? 'approved' : 'rejected', $me['id'], '@' . $me['username'], $note, time(), time(), $id]);
    $who = $r['user_id'] ? aq1('SELECT * FROM users WHERE id = ?', [$r['user_id']]) : null;
    acc_log('paragraph.' . $decision, $who, $r['work'] . ' ' . $r['vol'] . '/' . $r['page'] . ' ¶' . ((int) $r['para'] + 1) . ' ' . $r['language']);
    return [true, at('a_done')];
}

function tr_withdraw(array $me, int $id): void
{
    tr_db_ready();
    ax("DELETE FROM tr_paras WHERE id = ? AND user_id = ? AND status IN ('pending', 'rejected')", [$id, $me['id']]);
}

// ------------------------------------------------------------------------------------------------------ the API

function tr_json($data, int $code = 200, bool $public = false): never
{
    http_response_code($code);
    header('Content-Type: application/json; charset=utf-8');
    header('Cache-Control: ' . ($public ? 'public, max-age=120' : 'private, no-store'));
    if ($public) {
        header('Access-Control-Allow-Origin: *');            // the apps and other sites may read what is published
    }
    echo json_encode($data, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    exit;
}

/** /api/me, /api/tr/page, /api/tr/langs, /api/tr/export (GET); /api/tr/submit, /api/tr/withdraw, /api/tr/review (POST). */
function tr_api(array $rest): never
{
    tr_db_ready();
    $what = implode('/', $rest);
    $post = ($_SERVER['REQUEST_METHOD'] ?? 'GET') === 'POST';
    if ($post && !in_array($what, ['tr/submit', 'tr/withdraw', 'tr/review'], true)) {
        tr_json(['error' => 'method'], 405);
    }
    switch ($what) {
        case 'me':
            $me = acc_user();
            if (!$me) {
                tr_json(['signed_in' => false, 'langs' => ACC_LANGS]);
            }
            acc_session();
            tr_json(['signed_in' => true, 'username' => $me['username'], 'credit' => tr_credit($me),
                     'verified' => (bool) $me['verified_at'], 'token' => $_SESSION['token'], 'can_review' => tr_reviewer($me),
                     'languages' => json_decode($me['languages'], true) ?: [], 'langs' => ACC_LANGS,
                     'unread' => (int) (aq1('SELECT COUNT(*) AS n FROM messages WHERE to_id = ? AND read_at IS NULL', [$me['id']])['n'] ?? 0)]);
        case 'tr/langs':
            $work = (string) ($_GET['work'] ?? '');
            $rows = $work !== '' ? aq("SELECT language, COUNT(*) AS c FROM tr_paras WHERE status = 'approved' AND work = ? GROUP BY language", [$work])
                                 : aq("SELECT language, COUNT(*) AS c FROM tr_paras WHERE status = 'approved' GROUP BY language");
            tr_json(['langs' => array_column($rows, 'c', 'language')], 200, true);
        case 'tr/page':
            $work = (string) ($_GET['work'] ?? '');
            $vol = (int) ($_GET['vol'] ?? 0);
            $page = (int) ($_GET['page'] ?? 0);
            $me = acc_user();
            $review = tr_reviewer($me);
            $rows = aq("SELECT * FROM tr_paras WHERE work = ? AND vol = ? AND page = ? AND (status = 'approved'"
                       . ($me ? " OR (user_id = ? AND status IN ('pending', 'rejected'))" : '') . ($review ? " OR status = 'pending'" : '')
                       . ') ORDER BY para, language, id', $me ? [$work, $vol, $page, $me['id']] : [$work, $vol, $page]);
            $items = [];
            foreach ($rows as $r) {
                $mine = $me && (int) $r['user_id'] === (int) $me['id'];
                $items[] = ['id' => (int) $r['id'], 'para' => (int) $r['para'], 'hash' => $r['src_hash'], 'lang' => $r['language'],
                            'text' => $r['text'], 'credit' => $r['credit'], 'status' => $r['status'], 'mine' => $mine,
                            'source' => $r['source'], 'source_note' => $r['source_note'], 'reviewer' => $r['status'] === 'approved' ? $r['reviewer'] : '',
                            'note' => $mine || $review ? $r['review_note'] : '', 'at' => (int) ($r['reviewed_at'] ?: $r['created_at'])];
            }
            tr_json(['items' => $items, 'can_review' => $review], 200, !$me);
        case 'tr/export':
            $work = (string) ($_GET['work'] ?? '');
            $lang = (string) ($_GET['lang'] ?? '');
            if (!isset(site_books()[$work]) || !isset(ACC_LANGS[$lang])) {
                tr_json(['error' => 'work and lang'], 400, true);
            }
            $items = array_map(fn ($r) => ['vol' => (int) $r['vol'], 'page' => (int) $r['page'], 'para' => (int) $r['para'], 'hash' => $r['src_hash'],
                                           'text' => $r['text'], 'credit' => $r['credit'], 'source' => $r['source'], 'source_note' => $r['source_note'],
                                           'reviewer' => $r['reviewer'], 'reviewed_at' => (int) $r['reviewed_at']],
                               aq("SELECT * FROM tr_paras WHERE work = ? AND language = ? AND status = 'approved' ORDER BY vol, page, para", [$work, $lang]));
            if (!empty($_GET['download'])) {
                header('Content-Disposition: attachment; filename="fiqhboard-' . $work . '-' . $lang . '.json"');
            }
            tr_json(['format' => 'fiqhboard-translations/1', 'work' => $work, 'lang' => $lang, 'license' => 'CC BY-SA 4.0',
                     'site' => 'https://fiqhboard.com/contributors', 'generated' => gmdate('c'), 'count' => count($items), 'items' => $items], 200, true);
        case 'tr/submit':
        case 'tr/withdraw':
        case 'tr/review':
            $me = acc_user();
            if (!$me) {
                tr_json(['error' => 'signin'], 401);
            }
            if (!acc_post_ok()) {
                tr_json(['error' => at('bad_form')], 400);
            }
            if ($what === 'tr/withdraw') {
                tr_withdraw($me, (int) ($_POST['id'] ?? 0));
                tr_json(['ok' => true]);
            }
            if ($what === 'tr/review') {
                [$ok, $msg] = tr_review($me, (int) ($_POST['id'] ?? 0), (string) ($_POST['decision'] ?? ''), (string) ($_POST['note'] ?? ''));
                tr_json(['ok' => $ok, 'message' => $msg], $ok ? 200 : 403);
            }
            tr_json(...tr_submit($me, $_POST));
    }
    tr_json(['error' => 'not found'], 404);
}

/** A translation sent from the reader: [answer, status]. The translator's own waiting one for the same paragraph and
 *  language is replaced, not doubled. */
function tr_submit(array $me, array $in): array
{
    if (!$me['verified_at']) {
        return [['error' => at('need_verified')], 403];
    }
    $work = (string) ($in['work'] ?? '');
    $lang = (string) ($in['lang'] ?? '');
    $text = trim(preg_replace('/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/u', '', (string) ($in['text'] ?? '')) ?? '');
    $source = ($in['source'] ?? '') === 'pd' ? 'pd' : 'own';
    $note = mb_substr(trim((string) ($in['source_note'] ?? '')), 0, 300);
    $hash = strtolower((string) ($in['hash'] ?? ''));
    $vol = (int) ($in['vol'] ?? -1);
    $page = (int) ($in['page'] ?? -1);
    $para = (int) ($in['para'] ?? -1);
    $bad = match (true) {
        !isset(site_books()[$work]) || $vol < 0 || $page < 0 || $para < 0 || $vol > 99999 || $page > 99999 || $para > 9999,
        !preg_match('/^[0-9a-f]{16}$/', $hash) => 'place',
        !isset(ACC_LANGS[$lang]) || $lang === 'ar' => 'lang',
        $text === '' || mb_strlen($text) > TR_MAX => 'text',
        $source === 'pd' && mb_strlen($note) < 3 => 'source',
        ($in['rights'] ?? '') !== '1' => 'rights',
        default => '',
    };
    if ($bad !== '') {
        return [['error' => $bad], 400];
    }
    if (acc_limited('para', TR_DAY, 86400)) {
        return [['error' => at('too_many')], 429];
    }
    $src = mb_substr(trim((string) ($in['src'] ?? '')), 0, 1200);
    $was = aq1("SELECT id FROM tr_paras WHERE user_id = ? AND work = ? AND vol = ? AND page = ? AND para = ? AND language = ? AND status = 'pending'",
               [$me['id'], $work, $vol, $page, $para, $lang]);
    if ($was) {
        ax('UPDATE tr_paras SET text = ?, source = ?, source_note = ?, src_hash = ?, src_text = ?, credit = ?, updated_at = ? WHERE id = ?',
           [$text, $source, $note, $hash, $src, tr_credit($me), time(), $was['id']]);
        $id = (int) $was['id'];
    } else {
        $id = ax('INSERT INTO tr_paras(user_id, credit, work, vol, page, para, src_hash, src_text, language, text, source, source_note,
                  created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                 [$me['id'], tr_credit($me), $work, $vol, $page, $para, $hash, $src, $lang, $text, $source, $note, time(), time()]);
    }
    return [['ok' => true, 'id' => $id, 'status' => 'pending'], 200];
}

// ------------------------------------------------------------------------------------------------------ the pages

/** On My translations: what this user translated, by status, with the place of each. */
function tr_my_section(array $me): string
{
    tr_db_ready();
    $c = array_column(aq('SELECT status, COUNT(*) AS n FROM tr_paras WHERE user_id = ? GROUP BY status', [$me['id']]), 'n', 'status');
    $rows = aq('SELECT * FROM tr_paras WHERE user_id = ? ORDER BY updated_at DESC LIMIT 300', [$me['id']]);
    $html = '<section class="acc-card p-mine"><div class="acc-head"><h2>' . h(at('p_mine')) . '</h2><a class="acc-alt" href="/book.html">'
          . h(at('p_open_books')) . '</a></div>';
    if (!$rows) {
        return $html . '<p class="acc-small">' . h(at('p_none_yet')) . '</p></section>';
    }
    $html .= '<p class="acc-small">' . h(at('p_stats_mine', ['p' => n($c['pending'] ?? 0), 'a' => n($c['approved'] ?? 0), 'r' => n($c['rejected'] ?? 0)])) . '</p>'
           . '<div class="acc-scroll"><table class="acc-table p-table"><tr><th>' . h(at('p_place')) . '</th><th>' . h(at('p_translation'))
           . '</th><th>' . h(at('status')) . '</th><th></th></tr>';
    foreach ($rows as $r) {
        $dir = in_array($r['language'], ['fa', 'ur', 'ps', 'ug', 'sd', 'he', 'ku'], true) ? 'rtl' : 'ltr';
        $html .= '<tr><td><a href="' . h(tr_place_link($r)) . '">' . h(tr_book_name($r['work'])) . '</a><small>' . (int) $r['vol'] . '/' . (int) $r['page']
               . ' · ¶' . ((int) $r['para'] + 1) . ' · ' . h(tr_lang_name($r['language'])) . '</small></td>'
               . '<td><p class="p-text" lang="' . h($r['language']) . '" dir="' . $dir . '">' . h(mb_strimwidth($r['text'], 0, 220, '…')) . '</p></td>'
               . '<td><span class="acc-st p-' . h($r['status']) . '">' . h(tr_status_label($r['status'])) . '</span>'
               . ($r['review_note'] !== '' ? '<small>' . h($r['review_note']) . '</small>' : '') . '</td><td>'
               . (in_array($r['status'], ['pending', 'rejected'], true) ? '<form method="post" action="/translations" class="inline">' . acc_field()
                  . '<input type="hidden" name="do" value="para_withdraw"><input type="hidden" name="id" value="' . (int) $r['id'] . '"><button class="acc-mini">'
                  . h(at('p_withdraw')) . '</button></form>' : '') . '</td></tr>';
    }
    return $html . '</table></div></section>';
}

/** The panel's queue: the waiting translations (or the published, the rejected), by language and book, approved or
 *  rejected one by one or many at once. */
function tr_admin_queue(array $me): string
{
    tr_db_ready();
    $st = in_array($_GET['st'] ?? '', ['approved', 'rejected', 'superseded', 'all'], true) ? $_GET['st'] : 'pending';
    $lang = (string) ($_GET['lang'] ?? '');
    $work = (string) ($_GET['work'] ?? '');
    $mine = json_decode($me['languages'], true) ?: [];
    $where = $st === 'all' ? ['1 = 1'] : ['p.status = ?'];
    $p = $st === 'all' ? [] : [$st];
    if ($lang === 'mine' && $mine) {
        $where[] = 'p.language IN (' . implode(',', array_fill(0, count($mine), '?')) . ')';
        array_push($p, ...$mine);
    } elseif ($lang !== '' && $lang !== 'mine') {
        $where[] = 'p.language = ?';
        $p[] = $lang;
    }
    if ($work !== '') {
        $where[] = 'p.work = ?';
        $p[] = $work;
    }
    $page = max(0, (int) ($_GET['p'] ?? 0));
    $total = (int) (aq1('SELECT COUNT(*) AS n FROM tr_paras p WHERE ' . implode(' AND ', $where), $p)['n'] ?? 0);
    $rows = aq('SELECT p.*, u.username FROM tr_paras p LEFT JOIN users u ON u.id = p.user_id WHERE ' . implode(' AND ', $where)
               . ' ORDER BY p.created_at ' . ($st === 'pending' ? 'ASC' : 'DESC') . ' LIMIT 100 OFFSET ' . ($page * 100), $p);
    $q = fn (array $set) => '/admin/paragraphs?' . http_build_query(array_filter(array_merge(['st' => $st, 'lang' => $lang, 'work' => $work], $set), fn ($v) => $v !== ''));
    $chips = '';
    foreach (['pending' => 'p_st_pending', 'approved' => 'p_st_approved', 'rejected' => 'p_st_rejected', 'all' => 'a_all'] as $k => $label) {
        $chips .= '<a class="acc-chip' . ($st === $k ? ' on' : '') . '" href="' . h($q(['st' => $k, 'p' => ''])) . '">' . h(at($label)) . '</a>';
    }
    $langs = '<option value="">' . h(at('p_all_langs')) . '</option>' . ($mine ? '<option value="mine"' . ($lang === 'mine' ? ' selected' : '') . '>' . h(at('p_my_langs')) . '</option>' : '');
    foreach (aq('SELECT language, COUNT(*) AS c FROM tr_paras WHERE status = ? GROUP BY language ORDER BY c DESC', [$st === 'all' ? 'pending' : $st]) as $r) {
        $langs .= '<option value="' . h($r['language']) . '"' . ($lang === $r['language'] ? ' selected' : '') . '>' . h(tr_lang_name($r['language']) . ' · ' . n($r['c'])) . '</option>';
    }
    $books = '<option value="">' . h(at('p_all_books')) . '</option>';
    foreach (site_books() as $id => $w) {
        $books .= '<option value="' . h($id) . '"' . ($work === $id ? ' selected' : '') . '>' . h($w['latin']) . '</option>';
    }
    $html = '<div class="adm-bar"><div class="adm-chips">' . $chips . '</div><form method="get" class="adm-inline"><input type="hidden" name="st" value="' . h($st) . '">'
          . '<select name="lang" onchange="this.form.submit()">' . $langs . '</select><select name="work" onchange="this.form.submit()">' . $books . '</select></form></div>';
    if (!$rows) {
        return $html . '<p class="adm-empty">' . h(at('p_empty')) . '</p>';
    }
    $can = tr_reviewer($me);
    $html .= '<form method="post" class="p-queue">' . acc_hidden(['do' => 'para_bulk', 'back' => $q(['p' => $page ?: ''])])
           . ($can && $st === 'pending' ? '<div class="adm-bulk" hidden><span><b class="adm-bulk-n">0</b> · ' . h(at('p_bulk')) . '</span>'
              . '<button class="acc-mini" name="act" value="approve">' . h(at('p_approve')) . '</button><button class="acc-mini danger" name="act" value="reject">' . h(at('p_reject')) . '</button></div>' : '')
           . '<div class="acc-scroll"><table class="adm-table p-qt"><thead><tr>' . ($can && $st === 'pending' ? '<th><input type="checkbox" id="adm-all" aria-label="' . h(at('a_all')) . '"></th>' : '')
           . '<th>' . h(at('p_place')) . '</th><th>' . h(at('p_original')) . '</th><th>' . h(at('p_translation')) . '</th><th>' . h(at('status')) . '</th></tr></thead><tbody>';
    foreach ($rows as $r) {
        $id = (int) $r['id'];
        $dir = in_array($r['language'], ['fa', 'ur', 'ps', 'ug', 'sd', 'he', 'ku'], true) ? 'rtl' : 'ltr';
        $act = '';
        if ($can && $r['status'] === 'pending') {
            $act = '<div class="p-act"><input name="note[' . $id . ']" placeholder="' . h(at('p_note_ph')) . '" maxlength="1000">'
                 . '<button class="acc-mini" name="one" value="' . $id . ':approve">' . h(at('p_approve')) . '</button>'
                 . '<button class="acc-mini danger" name="one" value="' . $id . ':reject">' . h(at('p_reject')) . '</button></div>';
        }
        $html .= '<tr>' . ($can && $st === 'pending' ? '<td><input type="checkbox" name="ids[]" value="' . $id . '"></td>' : '')
               . '<td><a href="' . h(tr_place_link($r)) . '" target="_blank" rel="noopener"><b>' . h(tr_book_name($r['work'])) . '</b></a><small>' . (int) $r['vol'] . '/' . (int) $r['page']
               . ' · ¶' . ((int) $r['para'] + 1) . '</small><small>' . h(tr_lang_name($r['language'])) . '</small><small>' . ($r['username'] ? acc_at($r['username']) : h($r['credit']))
               . ' · ' . h(acc_when((int) $r['created_at'])) . '</small></td>'
               . '<td><p class="p-src arabic" dir="rtl" lang="ar">' . h(mb_strimwidth($r['src_text'], 0, 420, '…')) . '</p></td>'
               . '<td><p class="p-text" lang="' . h($r['language']) . '" dir="' . $dir . '">' . nl2br(h($r['text'])) . '</p>'
               . ($r['source'] === 'pd' ? '<small>' . h(at('p_source_pd', ['s' => $r['source_note']])) . '</small>' : '') . $act . '</td>'
               . '<td><span class="acc-st p-' . h($r['status']) . '">' . h(tr_status_label($r['status'])) . '</span>'
               . ($r['reviewer'] !== '' ? '<small>' . h($r['reviewer']) . '</small>' : '') . ($r['review_note'] !== '' ? '<small>' . h($r['review_note']) . '</small>' : '') . '</td></tr>';
    }
    $html .= '</tbody></table></div></form>';
    if ($total > 100) {
        $html .= '<nav class="adm-pages">' . ($page > 0 ? '<a class="acc-mini" href="' . h($q(['p' => $page - 1 ?: ''])) . '">‹</a>' : '')
               . '<span>' . n($page * 100 + 1) . '–' . n(min($total, ($page + 1) * 100)) . ' / ' . n($total) . '</span>'
               . (($page + 1) * 100 < $total ? '<a class="acc-mini" href="' . h($q(['p' => $page + 1])) . '">›</a>' : '') . '</nav>';
    }
    return $html;
}

/** The queue's buttons: one translation (one=ID:decision) or the chosen ones (ids[], act). */
function tr_admin_post(array $me, string $do): string
{
    $back = (string) ($_POST['back'] ?? '');
    $back = str_starts_with($back, '/admin/paragraphs') ? $back : '/admin/paragraphs';
    $notes = (array) ($_POST['note'] ?? []);
    if (!empty($_POST['one']) && preg_match('/^(\d+):(approve|reject)$/', (string) $_POST['one'], $m)) {
        [$ok, $msg] = tr_review($me, (int) $m[1], $m[2], (string) ($notes[$m[1]] ?? ''));
        acc_flash($msg, $ok ? 'ok' : 'bad');
        return $back;
    }
    $act = (string) ($_POST['act'] ?? '');
    $done = 0;
    $skipped = 0;
    foreach (array_slice(array_map('intval', (array) ($_POST['ids'] ?? [])), 0, 100) as $id) {
        [$ok] = tr_review($me, $id, $act, (string) ($notes[$id] ?? ''));
        $ok ? $done++ : $skipped++;
    }
    acc_flash(at('a_bulk_done', ['n' => $done, 'm' => $skipped]), $skipped ? 'warn' : 'ok');
    return $back;
}

/** /contributors: who translates, in which languages, how much is published, open to everyone. */
function tr_page_contributors(): array
{
    tr_db_ready();
    $tot = aq1("SELECT COUNT(*) AS n, COUNT(DISTINCT language) AS l, COUNT(DISTINCT COALESCE(user_id, credit)) AS u FROM tr_paras WHERE status = 'approved'");
    $people = aq("SELECT p.user_id, MAX(p.credit) AS credit, u.username, u.display_name, COUNT(*) AS c, GROUP_CONCAT(DISTINCT p.language) AS langs, MIN(p.reviewed_at) AS since
                  FROM tr_paras p LEFT JOIN users u ON u.id = p.user_id WHERE p.status = 'approved' GROUP BY COALESCE(p.user_id, p.credit) ORDER BY c DESC LIMIT 300");
    $html = '<header class="p-hero"><h1>' . h(at('p_contributors')) . '</h1><p class="acc-lead">' . h(at('p_contrib_lead')) . '</p>'
          . '<p class="p-total">' . h(at('p_total', ['n' => n($tot['n'] ?? 0), 'l' => n($tot['l'] ?? 0), 'u' => n($tot['u'] ?? 0)])) . '</p>'
          . '<p><a class="acc-go" href="' . (acc_user() ? '/book.html' : '/join') . '">' . h(at('p_join_cta')) . '</a></p></header>';
    if (!$people) {
        return acc_shell(at('p_contributors'), $html . '<p class="acc-card acc-empty">' . h(at('p_nobody')) . '</p>');
    }
    $html .= '<ol class="p-people">';
    foreach ($people as $r) {
        $name = $r['username'] ? ($r['display_name'] !== '' ? $r['display_name'] : $r['username']) : ltrim($r['credit'], '@');
        $langs = implode(' · ', array_map('tr_lang_name', array_filter(explode(',', (string) $r['langs']))));
        $named = $r['username'] && $r['display_name'] !== '';
        $html .= '<li><span class="adm-av" aria-hidden="true">' . h(mb_strtoupper(mb_substr($name, 0, 1))) . '</span><span class="p-who"><b>'
               . ($r['username'] && !$named ? acc_at($r['username']) : h($name)) . '</b>' . ($named ? ' ' . acc_at($r['username']) : '') . '<small>' . h($langs) . '</small></span><span class="p-count"><b>' . n($r['c']) . '</b> '
               . h(at('p_paras')) . '</span></li>';
    }
    $html .= '</ol><div class="acc-two">';
    $by = fn (string $sql, callable $name) => implode('', array_map(fn ($r) => '<li><span>' . h($name($r['k'])) . '</span><b>' . n($r['c']) . '</b></li>', aq($sql)));
    $html .= '<section class="acc-card"><h2>' . h(at('p_by_lang')) . '</h2><ul class="p-bars">'
           . $by("SELECT language AS k, COUNT(*) AS c FROM tr_paras WHERE status = 'approved' GROUP BY language ORDER BY c DESC", 'tr_lang_name') . '</ul></section>'
           . '<section class="acc-card"><h2>' . h(at('p_by_book')) . '</h2><ul class="p-bars">'
           . $by("SELECT work AS k, COUNT(*) AS c FROM tr_paras WHERE status = 'approved' GROUP BY work ORDER BY c DESC", 'tr_book_name') . '</ul></section></div>';
    return acc_shell(at('p_contributors'), $html);
}
