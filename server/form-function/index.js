/*
  Приём заявок с сайта. Функция для Yandex Cloud Functions (среда Node.js 18 или новее).

  Что делает:
  1. Принимает POST с формы сайта (JSON: name, contact, role, msg, consent, page, url, company).
  2. Проверяет поля, согласие и «ловушку для ботов» (поле company должно быть пустым).
  3. Отправляет заявку письмом на почту (Яндекс Почта, данные остаются в России).
  4. По желанию шлёт в Telegram короткое уведомление БЕЗ персональных данных
     («Новая заявка, проверьте почту»), чтобы не было трансграничной передачи.

  Настройки — переменные окружения функции (их значения не хранятся в коде):
    ALLOWED_ORIGINS  адрес сайта, например https://mrwolf.ru,https://www.mrwolf.ru
    SMTP_USER        почтовый ящик на Яндексе, с которого уходит письмо, например site@mrwolf.ru
    SMTP_PASS        пароль приложения для этого ящика (не обычный пароль!)
    MAIL_TO          куда присылать заявки (можно через запятую)
    TG_TOKEN         (необязательно) токен Telegram-бота от @BotFather
    TG_CHAT_ID       (необязательно) id чата, куда бот пишет
    TG_MODE          notify (по умолчанию, без персональных данных) или full (вся заявка в Telegram)
*/
const nodemailer = require('nodemailer');

const env = (k, d = '') => (process.env[k] || d).trim();
const clean = (v, max) => String(v == null ? '' : v).replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g, '').trim().slice(0, max);
const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

module.exports.handler = async (event) => {
  const allowed = env('ALLOWED_ORIGINS').split(',').map((s) => s.trim()).filter(Boolean);
  const origin = (event.headers && (event.headers.Origin || event.headers.origin)) || '';
  const cors = {
    'Access-Control-Allow-Origin': allowed.includes(origin) ? origin : (allowed[0] || ''),
    'Access-Control-Allow-Methods': 'POST, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Vary': 'Origin',
  };
  const reply = (statusCode, obj) => ({ statusCode, headers: { ...cors, 'Content-Type': 'application/json' }, body: JSON.stringify(obj) });

  if (event.httpMethod === 'OPTIONS') return { statusCode: 204, headers: cors, body: '' };
  if (event.httpMethod !== 'POST') return reply(405, { ok: false });
  if (allowed.length && !allowed.includes(origin)) return reply(403, { ok: false });

  let data;
  try {
    const raw = event.isBase64Encoded ? Buffer.from(event.body || '', 'base64').toString('utf8') : (event.body || '');
    data = JSON.parse(raw);
  } catch (e) { return reply(400, { ok: false, error: 'bad json' }); }

  if (clean(data.company, 100)) return reply(200, { ok: true }); // bot trap: pretend success
  const lead = {
    name: clean(data.name, 80), contact: clean(data.contact, 80), role: clean(data.role, 80),
    msg: clean(data.msg, 2000), page: clean(data.page, 200), url: clean(data.url, 300),
  };
  if (!lead.name || lead.contact.length < 3 || data.consent !== true) return reply(400, { ok: false, error: 'invalid' });

  const when = new Date().toLocaleString('ru-RU', { timeZone: 'Europe/Moscow' });
  const text = [
    `Новая заявка с сайта (${when}, МСК)`, '',
    `Имя: ${lead.name}`, `Связь: ${lead.contact}`, `Кто: ${lead.role || '—'}`,
    `Сообщение: ${lead.msg || '—'}`, '', `Страница: ${lead.page}`, lead.url,
    'Согласие на обработку персональных данных: дано',
  ].join('\n');

  try {
    const transport = nodemailer.createTransport({
      host: 'smtp.yandex.ru', port: 465, secure: true,
      auth: { user: env('SMTP_USER'), pass: env('SMTP_PASS') },
    });
    await transport.sendMail({
      from: `"Заявки с сайта" <${env('SMTP_USER')}>`,
      to: env('MAIL_TO'),
      subject: `Заявка: ${lead.role || 'без категории'} — ${lead.name}`,
      text,
      html: `<pre style="font:14px/1.5 -apple-system,Segoe UI,Arial,sans-serif;white-space:pre-wrap">${esc(text)}</pre>`,
    });
  } catch (e) {
    console.error('mail failed', e && e.message);
    return reply(502, { ok: false, error: 'mail' });
  }

  if (env('TG_TOKEN') && env('TG_CHAT_ID')) {
    const full = env('TG_MODE', 'notify') === 'full';
    const tg = full ? text : `Новая заявка с сайта: ${lead.role || 'без категории'}. Подробности на почте ${env('MAIL_TO')}.`;
    try {
      await fetch(`https://api.telegram.org/bot${env('TG_TOKEN')}/sendMessage`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ chat_id: env('TG_CHAT_ID'), text: tg }),
      });
    } catch (e) { console.error('telegram failed', e && e.message); } // the mail already went out
  }

  return reply(200, { ok: true });
};
