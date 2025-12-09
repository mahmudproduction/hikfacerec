# Перенос проекта на Ubuntu сервер

## Шаги переноса

### 1. Копирование файлов на сервер

```bash
# На локальной машине (Windows) - упакуйте проект
# Скопируйте всю папку yolo на сервер через scp/sftp

# На сервере Ubuntu
cd /home/your_user/
mkdir -p projects
cd projects
# Распакуйте архив или склонируйте через git
```

### 2. Установка зависимостей

```bash
cd yolo
chmod +x install_ubuntu.sh
./install_ubuntu.sh
```

Или вручную:

```bash
sudo apt-get update
sudo apt-get install -y python3-dev python3-pip cmake build-essential \
    libopenblas-dev liblapack-dev libatlas-base-dev ffmpeg \
    libsm6 libxext6 libxrender-dev libgomp1

pip3 install --upgrade pip
pip3 install -r requirements.txt
```

### 3. Настройка конфигурации

Отредактируйте `funci/cam/cameras.json` с актуальными данными камер:

```bash
nano funci/cam/cameras.json
```

### 4. Проверка работы

```bash
python3 vface.py
```

Выберите пункт меню для тестирования.

### 5. Запуск в фоне (рекомендуется)

Используйте `screen` или `tmux`:

```bash
# Screen
screen -S vface
python3 vface.py
# Ctrl+A, затем D для отключения

# Или tmux
tmux new -s vface
python3 vface.py
# Ctrl+B, затем D для отключения
```

## Важные замечания

- **GUI режим**: На сервере без X11 опция "Показать видео" не работает. Выбирайте "Без вывода видео"
- **Сеть**: Убедитесь, что сервер имеет доступ к IP адресам камер по RTSP (порт 554)
- **Права доступа**: Убедитесь, что у пользователя есть права на запись в папки `funci/img/` и `funci/json/`
- **Логи**: Проверяйте `vface.log` для диагностики проблем

## Структура после переноса

```
yolo/
├── vface.py
├── requirements.txt
├── install_ubuntu.sh
├── README_UBUNTU.md
├── DEPLOY.md
├── funci/
│   ├── cam/
│   │   └── cameras.json    ← Настройте здесь!
│   ├── img/               ← Автоматически создастся
│   ├── json/
│   │   └── faces.json     ← Автоматически создастся
│   └── fun/
│       ├── __init__.py
│       └── face_repo.py
└── vface.log              ← Автоматически создастся
```

## Troubleshooting

### Ошибка при установке face-recognition

```bash
# Убедитесь, что установлены все системные зависимости
sudo apt-get install -y python3-dev cmake build-essential libopenblas-dev
```

### Ошибка подключения к RTSP

- Проверьте доступность камер: `ping 10.10.60.149`
- Проверьте RTSP порт: `telnet 10.10.60.149 554`
- Убедитесь, что логин/пароль в `cameras.json` правильные

### Проблемы с кодировкой

Все файлы используют UTF-8. Если видите кракозябры в логах:

```bash
export PYTHONIOENCODING=utf-8
python3 vface.py
```

