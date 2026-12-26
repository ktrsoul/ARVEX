import os
import re
import json
import urllib.request
import urllib.error
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['JSON_AS_ASCII'] = False

# Заполните эти значения своими контактами или задайте переменные окружения.
CONTACTS = {
    'phone': os.getenv('ARVEX_PHONE', '+7 928 502-92-18').strip(),
    'whatsapp': os.getenv('ARVEX_WHATSAPP', '+7 928 502-92-18').strip(),  # международный формат, только цифры, например 79991234567
    'telegram': os.getenv('ARVEX_TELEGRAM', 'VeltromShop').strip().lstrip('@'),
    'instagram': os.getenv('ARVEX_INSTAGRAM', 'zmz__05').strip().lstrip('@'),
}

CATEGORIES = [
    {'number': '01', 'name': 'РАШГАРДЫ', 'sub': 'RASHGUARDS', 'description': 'Компрессионная экипировка для грэпплинга и джиу-джитсу.', 'tone': 'rashguard'},
    {'number': '02', 'name': 'ШОРТЫ', 'sub': 'FIGHT SHORTS', 'description': 'Свобода движения и надёжная посадка на ковре.', 'tone': 'shorts'},
    {'number': '03', 'name': 'ФУТБОЛКИ', 'sub': 'TRAINING T-SHIRTS', 'description': 'Повседневная одежда с характером ARVEX.', 'tone': 'tee'},
]


def make_contacts():
    phone_digits = re.sub(r'\D', '', CONTACTS['phone'])
    return {
        **CONTACTS,
        'phone_href': f"tel:+{phone_digits}" if phone_digits else '',
        'whatsapp_href': f"https://wa.me/{re.sub(r'\D', '', CONTACTS['whatsapp'])}" if CONTACTS['whatsapp'] else '',
        'telegram_href': f"https://t.me/{CONTACTS['telegram']}" if CONTACTS['telegram'] else '',
        'instagram_href': f"https://instagram.com/{CONTACTS['instagram']}" if CONTACTS['instagram'] else '',
    }


@app.route('/')
def index():
    return render_template('index.html', categories=CATEGORIES, contacts=make_contacts())


@app.route('/order', methods=['POST'])
def order():
    data = request.get_json(silent=True) or {}
    name = (data.get('name') or '').strip()
    contact = (data.get('contact') or '').strip()
    message_text = (data.get('message') or '').strip()

    if not name or not contact:
        return jsonify({'ok': False, 'message': 'Укажите имя и контакт для обратной связи.'}), 400

    token = os.getenv('ARVEX_BOT_TOKEN', '').strip()
    chat_id = os.getenv('ARVEX_ADMIN_CHAT_ID', '').strip()
    if not token or not chat_id:
        return jsonify({
            'ok': False,
            'message': 'Форма пока не подключена к менеджеру. Напишите нам через доступные контакты.'
        }), 503

    text = (
        'НОВАЯ ЗАЯВКА ARVEX\n\n'
        f'Имя: {name}\nКонтакт: {contact}\n'
        f'Комментарий: {message_text or "Не указан"}'
    )
    payload = json.dumps({'chat_id': chat_id, 'text': text}).encode('utf-8')
    req = urllib.request.Request(
        f'https://api.telegram.org/bot{token}/sendMessage',
        data=payload,
        headers={'Content-Type': 'application/json'},
        method='POST'
    )
    try:
        with urllib.request.urlopen(req, timeout=12) as response:
            result = json.loads(response.read().decode('utf-8'))
        if not result.get('ok'):
            raise RuntimeError('Telegram API rejected the message')
    except (urllib.error.URLError, TimeoutError, RuntimeError, ValueError):
        app.logger.exception('Не удалось отправить заявку в Telegram')
        return jsonify({'ok': False, 'message': 'Не удалось отправить заявку. Попробуйте связаться с нами напрямую.'}), 502

    return jsonify({'ok': True, 'message': 'Заявка отправлена. Мы свяжемся с вами.'})


if __name__ == '__main__':
    app.run(debug=os.getenv('FLASK_DEBUG', '0') == '1')
