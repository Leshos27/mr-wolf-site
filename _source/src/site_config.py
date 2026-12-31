# Everything the customer has to provide lives here. Empty values show a visible placeholder.
SITE = {
    'BRAND': 'Mr. Wolf',
    'DOMAIN': 'mrwolfservice.ru',  # домен без https://

    # контакты (показываются в блоке «Контакты» и в подвале)
    'PHONE': '+7 926 426-48-88',  # например '+7 999 123-45-67'
    'TELEGRAM': '',          # ник без @, например 'mrwolf_service'
    'WHATSAPP': '',          # номер для WhatsApp, например '+7 999 123-45-67'
    'EMAIL': 'info@mrwolfservice.ru',  # почта для клиентов
    'HOURS': '8:00–22:00',   # например 'Пн–Пт 9:00–19:00'
    'CITY': 'Москва и Московская область',  # город или регион работы

    # куда форма отправляет заявки (адрес функции из server/README.md)
    'FORM_ENDPOINT': 'form.php',   # обработчик на хостинге (form.php в корне сайта)

    # Яндекс: номер счётчика Метрики и код подтверждения Вебмастера (из мета-тега, только значение content)
    'METRIKA_ID': '115209088',
    'YANDEX_VERIFICATION': '2d87a54c9fdca90b',

    # каталог разовых услуг: True — показывать полный перечень с фильтром, False — только «решаем любую задачу» + звонок/заявка
    'ONEOFF_CATALOG': False,

    # оператор персональных данных (для политики и согласия)
    'OPERATOR_NAME': 'индивидуальный предприниматель Вертепова Анастасия Александровна',
    'OPERATOR_NAME_DATIVE': 'индивидуальному предпринимателю Вертеповой Анастасии Александровне',  # для текста согласия
    'OPERATOR_SHORT': 'ИП Вертепова А. А.',  # для подвала
    'OPERATOR_INN': '771890460420',
    'OPERATOR_OGRN': '321774600174560',  # ОГРНИП
    'OPERATOR_ADDRESS': '',  # юридический адрес
    'PD_EMAIL': 'info@mrwolfservice.ru',  # почта для запросов по персональным данным
    'POLICY_DATE': '16 декабря 2026 г.',  # дата утверждения политики
}

# How empty values are shown inside legal texts
PLACEHOLDERS = {
    'OPERATOR_NAME': 'наименование оператора', 'OPERATOR_NAME_DATIVE': 'наименование оператора', 'OPERATOR_INN': 'ИНН', 'OPERATOR_OGRN': 'ОГРН / ОГРНИП',
    'OPERATOR_ADDRESS': 'адрес', 'PD_EMAIL': 'e-mail для обращений', 'POLICY_DATE': 'дата', 'DOMAIN': 'домен сайта',
    'PHONE': 'телефон', 'EMAIL': 'e-mail',
}
