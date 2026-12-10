// Cloudflare Worker: приём заявок с сайта «Ботаника» → Telegram (+ почта, когда подключена Email Routing)
// Секреты/переменные: TG_TOKEN (secret), TG_CHAT (id чатов через запятую), MAIL_TO (адрес), привязка send_email EMAIL — по желанию.
import { EmailMessage } from 'cloudflare:email';
const ORIGINS = ['https://botanica.moscow', 'https://www.botanica.moscow', 'https://botanica-maksakova2904.replit.app'];
const KINDS = { booking: 'Бронь стола', banquet: 'Заявка на мероприятие', cert: 'Подарочный сертификат', event: 'Запись на событие' };
const LABELS = { name: 'Имя', phone: 'Телефон', date: 'Дата', time: 'Время', guests: 'Гостей', hall: 'Зал', format: 'Формат', amount: 'Номинал', event: 'Событие', comment: 'Комментарий' };
const seen = new Map(); // простая защита от частых отправок с одного IP (в пределах инстанса)

const cors = origin => ({
  'Access-Control-Allow-Origin': ORIGINS.includes(origin) ? origin : ORIGINS[0],
  'Access-Control-Allow-Methods': 'POST, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type',
  'Vary': 'Origin',
});
const json = (body, status, origin) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json', ...cors(origin) } });
const clean = v => String(v ?? '').replace(/[\u0000-\u001f]/g, ' ').trim().slice(0, 1000);
const esc = s => s.replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));

export default {
  async fetch(req, env) {
    const origin = req.headers.get('Origin') || '';
    if (req.method === 'OPTIONS') return new Response(null, { headers: cors(origin) });
    if (req.method !== 'POST') return json({ ok: false, error: 'method' }, 405, origin);
    if (!ORIGINS.includes(origin)) return json({ ok: false, error: 'origin' }, 403, origin);

    const ip = req.headers.get('CF-Connecting-IP') || '';
    const now = Date.now(), last = seen.get(ip) || 0;
    if (now - last < 20000) return json({ ok: false, error: 'too_often' }, 429, origin);
    seen.set(ip, now);

    let data;
    try { data = await req.json(); } catch { return json({ ok: false, error: 'bad_json' }, 400, origin); }
    if (data.website) return json({ ok: true }, 200, origin); // ловушка для ботов
    const name = clean(data.name), phone = clean(data.phone);
    if (!name || phone.replace(/\D/g, '').length < 10) return json({ ok: false, error: 'fields' }, 400, origin);

    const kind = KINDS[data.kind] || 'Заявка с сайта';
    const lines = Object.keys(LABELS).filter(k => clean(data[k])).map(k => [LABELS[k], clean(data[k])]);
    const page = clean(data.page);
    const when = new Date().toLocaleString('ru-RU', { timeZone: 'Europe/Moscow' });

    const tgText = `<b>${esc(kind)}</b>\n` + lines.map(([l, v]) => `${l}: ${esc(v)}`).join('\n') + `\n\n<i>${esc(when)} · ${esc(page)}</i>`;
    const tasks = [];
    if (env.TG_TOKEN && env.TG_CHAT) {
      for (const chat of String(env.TG_CHAT).split(',').map(x => x.trim()).filter(Boolean)) {
        tasks.push(fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/sendMessage`, {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ chat_id: chat, text: tgText, parse_mode: 'HTML', disable_web_page_preview: true }),
        }).then(r => r.ok));
      }
    }
    if (env.EMAIL && env.MAIL_TO) {
      tasks.push((async () => {
        const from = env.MAIL_FROM || 'zayavki@botanica.moscow';
        const subject = `=?UTF-8?B?${btoa(unescape(encodeURIComponent(kind + ' — ' + name)))}?=`;
        const body = lines.map(([l, v]) => `${l}: ${v}`).join('\r\n') + `\r\n\r\n${when} · ${page}`;
        const raw = `From: Ботаника — сайт <${from}>\r\nTo: ${env.MAIL_TO}\r\nSubject: ${subject}\r\nMIME-Version: 1.0\r\n` +
          `Content-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\nMessage-ID: <${crypto.randomUUID()}@botanica.moscow>\r\n\r\n` +
          btoa(unescape(encodeURIComponent(body)));
        await env.EMAIL.send(new EmailMessage(from, env.MAIL_TO, raw));
        return true;
      })().catch(() => false));
    }
    const res = await Promise.all(tasks);
    return json({ ok: res.some(Boolean) }, res.some(Boolean) ? 200 : 502, origin);
  },
};
