# 🚀 Полная инструкция по установке Visionika на VDS (с нуля)

Эта инструкция проведет вас от настройки проекта до запуска работающего бота на сервере.

---

## 🟢 Шаг 0: Подготовка

### 1. Настройка файлов
Перед загрузкой на сервер необходимо подготовить локальные файлы проекта:

*   **`.env`**: Создайте файл `.env` на основе примера ниже. Заполните его вашими токенами.
*   **`config.py`**: По желанию измените цены на пакеты "персиков": (не меняйте их названия, при желании можно создать новый пакет например "20_photos": {"peaches": 20, "price": 1000})
    ```python
    PACKAGES = {
    "1_photo": {"peaches": 1, "price": 79},
    "3_photos": {"peaches": 3, "price": 199},
    "5_photos": {"peaches": 5, "price": 299},
    "10_photos": {"peaches": 10, "price": 500},
    }
    ```
*   **`handlers/user_handlers.py`**: Здесь можно изменить юзернейм поддержки (`@support_user`).

### 2. Покупка API токенов
Зарегистрируйтесь на сайте [use.n8ked.app](https://use.n8ked.app/) и купите токены (доступна оплата криптовалютой). Скопируйте API токен в ваш `.env`.

---

## 🟢 Шаг 1: Аренда VDS

1.  **Арендуйте VDS**: Подойдет любой надежный хостинг (Timeweb, Рег.ру, Selectel).
    *   **Характеристики**: Минимум 1 ГБ ОЗУ, 1 ядро CPU.
    *   **ОС**: Ubuntu 22.04 LTS (рекомендуется).

---

## 🟢 Шаг 2: Подключение к серверу

Используйте терминал или программы PuTTY / Termius:
```bash
ssh root@IP_ВАШЕГО_СЕРВЕРА
```
Введите пароль, присланный хостинг-провайдером.

---

## 🟢 Шаг 3: Создание пользователя (Безопасность)

Запускать бота от `root` небезопасно. Создадим пользователя `visionika`:
```bash
# Создаем пользователя
adduser visionika
# Придумайте пароль и нажмите Enter несколько раз.

# Даем права sudo
usermod -aG sudo visionika

# Переключаемся на нового пользователя
su - visionika
```

---

## 🟢 Шаг 4: Настройка окружения

Выполните команды по очереди:
```bash
# Обновляем систему
sudo apt update && sudo apt upgrade -y

# Устанавливаем Python и необходимые утилиты
sudo apt install python3-pip python3-venv -y

# Создаем папку проекта
mkdir ~/bot
cd ~/bot
```

---

## 🟢 Шаг 5: Перенос файлов

Загрузите файлы бота в папку `/home/visionika/bot` через FileZilla или WinSCP. Подключайтесь под пользователем `visionika`.

**Обязательные файлы и папки:**
*   Файлы: `main.py`, `config.py`, `database.py`, `locales.py`, `.env`
*   Папки: `handlers/`, `keyboards/`, `middlewares/`, `services/`, `utils/`, `assets/`
*   `requirements.txt`

---

## 🟢 Шаг 6: Запуск Python

Вернитесь в терминал сервера:
```bash
cd ~/bot

# Создаем виртуальное окружение
python3 -m venv venv
source venv/bin/activate

# Устанавливаем библиотеки
pip install -r requirements.txt
```

---

## 🟢 Шаг 7: Автозапуск (Systemd)

Чтобы бот работал 24/7 и запускался после перезагрузки сервера:

1.  **Создайте файл сервиса**:
    ```bash
    sudo nano /etc/systemd/system/visionika.service
    ```
2.  **Вставьте следующее содержимое**:
    ```ini
    [Unit]
    Description=Visionika Telegram Bot
    After=network.target

    [Service]
    User=visionika
    Group=visionika
    WorkingDirectory=/home/visionika/bot
    VIRTUAL_ENV=/home/visionika/bot/venv
    Environment=PATH=$VIRTUAL_ENV/bin:$PATH
    ExecStart=/home/visionika/bot/venv/bin/python main.py
    Restart=always
    RestartSec=5

    [Install]
    WantedBy=multi-user.target
    ```
3.  **Запустите сервис**:
    ```bash
    sudo systemctl daemon-reload
    sudo systemctl enable visionika
    sudo systemctl start visionika
    ```

---

## ✅ Как проверять работу?

*   **Логи в реальном времени**: `journalctl -u visionika -f`
*   **Статус сервиса**: `systemctl status visionika`
*   **Перезагрузка после правок кода**: `sudo systemctl restart visionika`

---

## 🆘 Ошибка: "readonly database"

Если в логах ошибка `sqlite3.OperationalError: attempt to write a readonly database`:
```bash
# Даем пользователю visionika права на всю папку
sudo chown -R visionika:visionika /home/visionika/bot
sudo chmod 775 /home/visionika/bot
# Перезагружаем
sudo systemctl restart visionika
```

---

## 📄 Пример файла .env (Подробно)

```env
# --- ОСНОВНЫЕ ---
BOT_TOKEN=123456:ABC-DEF...         # От @BotFather
BOT_USERNAME=visionika_bot            # Юзернейм бота БЕЗ @
ADMIN_IDS=1234567,8901234           # Ваши ID через запятую

# --- API ---
N8KED_API_TOKEN=sk-n8k-...          # С сайта use.n8ked.app

# --- ПЛАТЕЖИ (Platega) ---
PLATEGA_MERCHANT_ID=550e8400...     # Из кабинета Platega
PLATEGA_TOKEN=...                   # API Secret Platega

# --- ДОПОЛНИТЕЛЬНО ---
BOT_USERNAME=                       # Юзернейм бота БЕЗ @
CHANNEL_ID=-100...                  # Ссылка на канал для проверки подписки и его id
CHANNEL_URL=https://t.me/...
REFERRAL_PERCENT=30                 # % реферальных бонусов
```
