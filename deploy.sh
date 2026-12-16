#!/bin/sh
# Выкладка сайта на хостинг. Запуск в SSH-консоли хостинга:
#   sh ~/mr-wolf-site/deploy.sh ~/ПАПКА_САЙТА/public_html
# Копирует только файлы сайта. Настройки формы (form-config.php) не перезаписывает.
set -e
SRC="$(cd "$(dirname "$0")" && pwd)"
DEST="$1"
if [ -z "$DEST" ] || [ ! -d "$DEST" ]; then
  echo "Укажите папку сайта, например: sh $0 ~/mrwolfservice.ru/public_html"; exit 1
fi
cd "$SRC"
git pull --ff-only >/dev/null 2>&1 || true
cp -f ./*.html form.php form-config.example.php .htaccess robots.txt sitemap.xml "$DEST"/
mkdir -p "$DEST/assets"
cp -rf assets/. "$DEST/assets/"
# the first version used a sample mailbox; switch an untouched config to the real one
if [ -f "$DEST/form-config.php" ] && grep -q 'zayavki@mrwolfservice.ru' "$DEST/form-config.php"; then
  sed -i 's/zayavki@mrwolfservice.ru/info@mrwolfservice.ru/g' "$DEST/form-config.php"
  echo "Почта для заявок изменена на info@mrwolfservice.ru"
fi
if [ ! -f "$DEST/form-config.php" ]; then
  cp form-config.example.php "$DEST/form-config.php"
  echo "Создан form-config.php: проверьте в нём почту для заявок."
fi
echo "Готово: сайт выложен в $DEST"
