# Установка vface.py на Ubuntu

## Быстрая установка

```bash
# 1. Скопируйте проект на сервер
# 2. Перейдите в папку проекта
cd /path/to/yolo

# 3. Сделайте скрипт установки исполняемым
chmod +x install_ubuntu.sh

# 4. Запустите установку
./install_ubuntu.sh
```

## Ручная установка

### 1. Установка системных пакетов

```bash
sudo apt-get update
sudo apt-get install -y \
    python3-dev \
    python3-pip \
    cmake \
    build-essential \
    libopenblas-dev \
    liblapack-dev \
    libatlas-base-dev \
    ffmpeg \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1
```

### 2. Установка Python зависимостей

```bash
pip3 install --upgrade pip
pip3 install -r requirements.txt
```

## Структура проекта

```
yolo/
├── vface.py              # Основной скрипт
├── requirements.txt      # Python зависимости
├── install_ubuntu.sh     # Скрипт автоматической установки
├── funci/
│   ├── cam/
│   │   └── cameras.json  # Конфигурация камер (server, username, password)
│   ├── img/              # Изображения лиц (PNG без расширения)
│   ├── json/
│   │   └── faces.json    # База данных лиц
│   └── fun/
│       ├── __init__.py
│       └── face_repo.py  # Модуль работы с базой лиц
└── vface.log             # Лог файл
```

## Настройка камер

Отредактируйте файл `funci/cam/cameras.json`:

```json
{
  "1": {
    "ip": "10.10.60.149",
    "server": "10.10.60.149",
    "username": "admin",
    "password": "Kamera-12"
  }
}
```

## Запуск

```bash
python3 vface.py
```

## Запуск в фоне (screen/tmux)

```bash
# Использование screen
screen -S vface
python3 vface.py
# Нажмите Ctrl+A, затем D для отключения

# Вернуться к сессии
screen -r vface

# Использование tmux
tmux new -s vface
python3 vface.py
# Нажмите Ctrl+B, затем D для отключения

# Вернуться к сессии
tmux attach -t vface
```

## Запуск как systemd сервис (опционально)

Создайте файл `/etc/systemd/system/vface.service`:

```ini
[Unit]
Description=vface - Face Recognition Service
After=network.target

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/yolo
ExecStart=/usr/bin/python3 /path/to/yolo/vface.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Активация:

```bash
sudo systemctl daemon-reload
sudo systemctl enable vface
sudo systemctl start vface
sudo systemctl status vface
```

## Примечания

- На сервере без GUI опция "Показать видео" не будет работать (нужен X11)
- Убедитесь, что сервер имеет доступ к RTSP потокам камер
- Логи сохраняются в `vface.log`
- База лиц хранится в `funci/json/faces.json`
- Изображения лиц сохраняются в `funci/img/`

