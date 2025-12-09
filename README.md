# HikFaceRec - Распознавание лиц с камер Hikvision

Система для распознавания и сохранения лиц с RTSP камер Hikvision с автоматической дедупликацией и базой данных.

## 🚀 Возможности

- ✅ Подключение к нескольким RTSP камерам одновременно
- ✅ Распознавание лиц в реальном времени
- ✅ Автоматическая дедупликация (избежание дубликатов)
- ✅ Сохранение изображений лиц в высоком качестве (с отступом 30%)
- ✅ JSON база данных для хранения метаданных
- ✅ Интерактивное консольное меню
- ✅ Просмотр сохранённых лиц
- ✅ Проверка разрешения камер
- ✅ Настройка камер через меню

## 📋 Требования

### Системные (Ubuntu/Debian):
```bash
sudo apt-get install -y python3-dev python3-pip cmake build-essential \
    libopenblas-dev liblapack-dev libatlas-base-dev ffmpeg \
    libsm6 libxext6 libxrender-dev libgomp1
```

### Python пакеты:
- opencv-python >= 4.8.0
- face-recognition >= 1.3.0
- numpy >= 1.24.0
- Pillow >= 10.0.0

## 🔧 Установка

### Быстрая установка (Ubuntu):

```bash
git clone https://github.com/mahmudproduction/hikfacerec.git
cd hikfacerec
chmod +x install_ubuntu.sh
./install_ubuntu.sh
```

### Ручная установка:

```bash
# 1. Установка системных зависимостей
sudo apt-get update
sudo apt-get install -y python3-dev python3-pip cmake build-essential \
    libopenblas-dev liblapack-dev libatlas-base-dev ffmpeg \
    libsm6 libxext6 libxrender-dev libgomp1

# 2. Установка Python пакетов
pip3 install --upgrade pip
pip3 install -r requirements.txt
```

## 🎮 Использование

### Запуск:

```bash
python3 vface.py
```

### Меню:

```
=== Меню Лиц ===
1. Камера [IP]
2. Камера [IP]
3. Камера [IP]
4. Все камеры
5. Настройки доступа камер
6. Просмотр лиц
7. Проверка разрешения камер
0. Выход
```

### Настройка камер:

1. Выберите пункт **5. Настройки доступа камер**
2. Добавьте/измените данные камеры:
   - Server/IP адрес
   - Username
   - Password
3. Или отредактируйте файл `funci/cam/cameras.json` вручную

## 📁 Структура проекта

```
hikfacerec/
├── vface.py                    # Главный скрипт
├── requirements.txt            # Python зависимости
├── install_ubuntu.sh          # Скрипт установки
├── README.md                   # Этот файл
├── README_UBUNTU.md           # Детальная инструкция для Ubuntu
├── DEPLOY.md                   # Инструкция по переносу
├── PROJECT_STRUCTURE.md        # Структура проекта
└── funci/
    ├── cam/
    │   └── cameras.json        # Конфигурация камер
    ├── fun/
    │   ├── __init__.py
    │   └── face_repo.py        # Модуль работы с базой
    ├── img/                     # Изображения лиц (создаётся автоматически)
    └── json/                    # База данных (создаётся автоматически)
```

## ⚙️ Конфигурация

### Настройка камер (`funci/cam/cameras.json`):

```json
{
  "1": {
    "ip": "10.10.60.149",
    "server": "10.10.60.149",
    "username": "admin",
    "password": "your_password"
  }
}
```

### Параметры запуска:

```bash
python3 vface.py --help

# Примеры:
python3 vface.py --tolerance 0.4 --sample-interval 0.5
python3 vface.py --img-dir custom/img --json-dir custom/json
```

## 📊 Формат базы данных

База данных хранится в `funci/json/faces.json`:

```json
{
  "last_id": 14,
  "faces": [
    {
      "id": 1,
      "sn": "agent",
      "images": {
        "img1": "uuid1",
        "img2": "uuid2"
      },
      "boxes": {
        "img1": [top, right, bottom, left],
        "img2": [top, right, bottom, left]
      },
      "encodings": [[...], [...]]
    }
  ]
}
```

## 🔍 Особенности

- **Высокое качество изображений**: Сохранение с отступом 30% вокруг лица
- **Автоматическая дедупликация**: Сравнение по face encodings, избежание дубликатов
- **Многопоточность**: Параллельная обработка нескольких камер
- **Логирование**: Все события записываются в `vface.log`

## 🐛 Troubleshooting

### Проблемы с установкой face-recognition:

```bash
# Убедитесь, что установлены все системные зависимости
sudo apt-get install -y python3-dev cmake build-essential libopenblas-dev
```

### Проблемы с подключением к RTSP:

- Проверьте доступность камеры: `ping [IP]`
- Проверьте RTSP порт: `telnet [IP] 554`
- Убедитесь, что логин/пароль правильные

### На сервере без GUI:

- Выбирайте опцию "Без вывода видео" в меню
- Пункт "Просмотр лиц" не будет работать без X11

## 📝 Логи

Все события записываются в `vface.log`:
- Подключение к камерам
- Обнаружение новых лиц
- Добавление ракурсов к существующим лицам
- Ошибки

## 🔐 Безопасность

⚠️ **Важно**: Файл `funci/cam/cameras.json` содержит пароли камер. Не загружайте его в публичный репозиторий или используйте `.gitignore`.

## 📄 Лицензия

Этот проект создан для внутреннего использования.

## 👤 Автор

Mahmud Production

## 🔗 Ссылки

- [Инструкция по установке на Ubuntu](README_UBUNTU.md)
- [Инструкция по переносу на сервер](DEPLOY.md)
- [Структура проекта](PROJECT_STRUCTURE.md)

