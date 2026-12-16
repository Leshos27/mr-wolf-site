<?php
/*
  Приём заявок с формы сайта на хостинге (PHP 7.4+).
  Принимает JSON от формы, проверяет поля и согласие, отправляет письмо на почту
  и, по желанию, короткое уведомление в Telegram без персональных данных.
  Настройки — в form-config.php рядом с этим файлом (создаётся из form-config.example.php).
*/
header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');

function reply($code, $data) { http_response_code($code); echo json_encode($data, JSON_UNESCAPED_UNICODE); exit; }

if ($_SERVER['REQUEST_METHOD'] !== 'POST') reply(405, ['ok' => false]);

$configFile = __DIR__ . '/form-config.php';
if (!is_file($configFile)) reply(500, ['ok' => false, 'error' => 'config']);
$cfg = require $configFile;

// the form is accepted only from our own site
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
$host = $_SERVER['HTTP_HOST'] ?? '';
$bare = function ($h) { return strtolower(preg_replace('/:\d+$/', '', (string)$h)); };
if ($origin !== '' && $bare(parse_url($origin, PHP_URL_HOST)) !== $bare($host)) reply(403, ['ok' => false]);

// a few requests per address, so a bot cannot flood the mailbox
$ip = $_SERVER['REMOTE_ADDR'] ?? 'unknown';
$rateFile = sys_get_temp_dir() . '/site-form-' . md5($ip);
$now = time();
$hits = array_filter(is_file($rateFile) ? (json_decode((string)file_get_contents($rateFile), true) ?: []) : [], function ($t) use ($now) { return $t > $now - 600; });
if (count($hits) >= 5) reply(429, ['ok' => false, 'error' => 'rate']);

$raw = file_get_contents('php://input');
if (strlen($raw) > 10000) reply(413, ['ok' => false]);
$data = json_decode($raw, true);
if (!is_array($data)) reply(400, ['ok' => false, 'error' => 'bad json']);

function clean($v, $max) {
  $v = is_scalar($v) ? (string)$v : '';
  $v = preg_replace('/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/u', '', $v);
  return mb_substr(trim($v), 0, $max);
}
if (clean($data['company'] ?? '', 100) !== '') reply(200, ['ok' => true]); // bot trap: pretend success

$lead = [
  'name' => clean($data['name'] ?? '', 80), 'contact' => clean($data['contact'] ?? '', 80),
  'role' => clean($data['role'] ?? '', 80), 'msg' => clean($data['msg'] ?? '', 2000),
  'page' => clean($data['page'] ?? '', 200), 'url' => clean($data['url'] ?? '', 300),
];
if ($lead['name'] === '' || mb_strlen($lead['contact']) < 3 || ($data['consent'] ?? false) !== true) reply(400, ['ok' => false, 'error' => 'invalid']);

$hits[] = $now;
@file_put_contents($rateFile, json_encode(array_values($hits)));

$tz = new DateTimeZone('Europe/Moscow');
$when = (new DateTime('now', $tz))->format('d.m.Y H:i');
$text = "Новая заявка с сайта ($when, МСК)\n\n"
  . "Имя: {$lead['name']}\nСвязь: {$lead['contact']}\nКто: " . ($lead['role'] ?: '—') . "\n"
  . "Сообщение: " . ($lead['msg'] ?: '—') . "\n\nСтраница: {$lead['page']}\n{$lead['url']}\n"
  . "Согласие на обработку персональных данных: дано\n";

$subject = 'Заявка: ' . ($lead['role'] ?: 'без категории') . ' — ' . $lead['name'];
$encSubject = '=?UTF-8?B?' . base64_encode($subject) . '?=';
$fromName = '=?UTF-8?B?' . base64_encode('Заявки с сайта') . '?=';
$headers = implode("\r\n", [
  'MIME-Version: 1.0',
  'Content-Type: text/plain; charset=UTF-8',
  'Content-Transfer-Encoding: base64',
  "From: $fromName <{$cfg['MAIL_FROM']}>",
  "Reply-To: {$cfg['MAIL_FROM']}",
]);
$sent = mail($cfg['MAIL_TO'], $encSubject, chunk_split(base64_encode($text)), $headers, '-f' . $cfg['MAIL_FROM']);
if (!$sent) reply(502, ['ok' => false, 'error' => 'mail']);

// optional Telegram notice; in "notify" mode it carries no personal data
if (!empty($cfg['TG_TOKEN']) && !empty($cfg['TG_CHAT_ID']) && function_exists('curl_init')) {
  $full = ($cfg['TG_MODE'] ?? 'notify') === 'full';
  $tg = $full ? $text : 'Новая заявка с сайта: ' . ($lead['role'] ?: 'без категории') . '. Подробности на почте ' . $cfg['MAIL_TO'] . '.';
  $ch = curl_init('https://api.telegram.org/bot' . $cfg['TG_TOKEN'] . '/sendMessage');
  curl_setopt_array($ch, [CURLOPT_POST => true, CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 5,
    CURLOPT_POSTFIELDS => ['chat_id' => $cfg['TG_CHAT_ID'], 'text' => $tg]]);
  curl_exec($ch);
  curl_close($ch);
}

reply(200, ['ok' => true]);
