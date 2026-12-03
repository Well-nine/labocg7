"""Создаёт QR-код (qr.png) для адреса вашего сайта.

Запуск:   pip install "qrcode[pil]"
          python make_qr.py https://ваш-сайт.ru
Готовый qr.png вставьте в отчёт (рисунок «QR-код сайта»). Можно и без Python:
любой онлайн-генератор QR-кодов даёт тот же результат.
"""
import sys

import qrcode

url = sys.argv[1] if len(sys.argv) > 1 else input("Адрес сайта: ").strip()
qrcode.make(url, box_size=12, border=2).save("qr.png")
print("Готово: qr.png для", url)
