# Everything the customer has to provide lives here. Empty values show a visible placeholder.
SITE = {
    'BRAND': 'Mr. Wolf',
    'DOMAIN': 'mrwolfservice.ru',  # домен без https://

    # контакты (показываются в блоке «Контакты» и в подвале)
    'PHONE': '',             # например '+7 999 123-45-67'
    'TELEGRAM': '',          # ник без @, например 'mrwolf_service'
    'WHATSAPP': '',          # номер для WhatsApp, например '+7 999 123-45-67'
    'EMAIL': 'info@mrwolfservice.ru',  # почта для клиентов
    'HOURS': '',             # например 'Пн–Пт 9:00–19:00'
    'CITY': '',              # город или регион работы, например 'Москва и Московская область'

    # куда форма отправляет заявки (адрес функции из server/README.md)
    'FORM_ENDPOINT': 'form.php',   # обработчик на хостинге (form.php в корне сайта)

    # оператор персональных данных (для политики и согласия)
    'OPERATOR_NAME': '',     # например 'ИП Иванов Иван Иванович' или 'ООО «Мистер Вульф»'
    'OPERATOR_INN': '',
    'OPERATOR_OGRN': '',     # ОГРН или ОГРНИП
    'OPERATOR_ADDRESS': '',  # юридический адрес
    'PD_EMAIL': 'info@mrwolfservice.ru',  # почта для запросов по персональным данным
    'POLICY_DATE': '',       # дата утверждения политики, например '20 декабря 2026 г.'
}

# How empty values are shown inside legal texts
PLACEHOLDERS = {
    'OPERATOR_NAME': 'наименование оператора', 'OPERATOR_INN': 'ИНН', 'OPERATOR_OGRN': 'ОГРН / ОГРНИП',
    'OPERATOR_ADDRESS': 'адрес', 'PD_EMAIL': 'e-mail для обращений', 'POLICY_DATE': 'дата', 'DOMAIN': 'домен сайта',
    'PHONE': 'телефон', 'EMAIL': 'e-mail',
}
