# Структура проекта vface.py

## Дерево файлов проекта

```
yolo/
│
├── vface.py                    ⭐ ГЛАВНЫЙ ФАЙЛ - точка входа
│   └── Основной скрипт с меню и логикой работы
│
├── requirements.txt            📦 Python зависимости
│   └── opencv-python, face-recognition, numpy, Pillow
│
├── install_ubuntu.sh           🔧 Скрипт установки на Ubuntu
│
├── README_UBUNTU.md            📖 Инструкция по установке
│
├── DEPLOY.md                   📖 Инструкция по переносу на сервер
│
├── vface.log                   📝 Лог файл (создаётся автоматически)
│
└── funci/                      📁 Основная рабочая папка
    │
    ├── cam/                    📁 Конфигурация камер
    │   └── cameras.json        ⚙️  JSON с настройками камер
    │                           (server, username, password для каждой камеры)
    │
    ├── fun/                    📁 Модули (вспомогательные функции)
    │   ├── __init__.py         🔌 Инициализация модуля
    │   └── face_repo.py        💾 Класс FaceRepository
    │                           - Работа с базой лиц (JSON)
    │                           - Сохранение изображений лиц
    │                           - Поиск дубликатов
    │                           - Дедупликация
    │
    ├── img/                    📁 Изображения лиц
    │   └── [UUID файлы]        🖼️  PNG изображения лиц (без расширения)
    │                           - Имена: hex-идентификаторы (32 символа)
    │                           - Формат: PNG без потерь
    │                           - С отступом 30% вокруг лица
    │
    └── json/                   📁 База данных
        └── faces.json          💾 JSON база лиц
                                - Структура: {last_id, faces: [{id, sn, images, boxes, encodings}]}
                                - Автоматически создаётся и обновляется
```

## Описание файлов

### Основные файлы (4 файла)

1. **vface.py** (664 строки)
   - Главный скрипт приложения
   - Меню управления
   - Подключение к RTSP камерам
   - Обработка видеопотока
   - Распознавание лиц
   - Просмотр сохранённых лиц

2. **funci/fun/face_repo.py** (~144 строки)
   - Класс `FaceRepository` - работа с базой лиц
   - Сохранение изображений с отступом
   - Поиск дубликатов по face encodings
   - Загрузка/сохранение JSON базы

3. **funci/fun/__init__.py** (минимальный)
   - Инициализация модуля для импорта

4. **funci/cam/cameras.json** (конфигурация)
   - Настройки доступа к камерам
   - Структура: `{"1": {"ip": "...", "server": "...", "username": "...", "password": "..."}}`

### Конфигурационные файлы (3 файла)

5. **requirements.txt**
   - Список Python пакетов для установки

6. **install_ubuntu.sh**
   - Скрипт автоматической установки на Ubuntu

7. **funci/cam/cameras.json**
   - Конфигурация камер (редактируется через меню или вручную)

### Документация (2 файла)

8. **README_UBUNTU.md**
   - Инструкция по установке и использованию на Ubuntu

9. **DEPLOY.md**
   - Инструкция по переносу проекта на сервер

### Динамические файлы (создаются автоматически)

10. **vface.log**
    - Лог файл со всеми событиями

11. **funci/json/faces.json**
    - База данных лиц (создаётся автоматически)
    - Структура:
      ```json
      {
        "last_id": 14,
        "faces": [
          {
            "id": 1,
            "sn": "agent",
            "images": {"img1": "uuid1", "img2": "uuid2", ...},
            "boxes": {"img1": [top, right, bottom, left], ...},
            "encodings": [[...], [...]]
          }
        ]
      }
      ```

12. **funci/img/[UUID файлы]**
    - PNG изображения лиц (без расширения)
    - Имена: 32-символьные hex-идентификаторы
    - Создаются автоматически при обнаружении лиц

## Итого файлов в проекте

### Python файлы: 3
- `vface.py` - главный скрипт
- `funci/fun/face_repo.py` - модуль работы с базой
- `funci/fun/__init__.py` - инициализация модуля

### Конфигурационные файлы: 2
- `funci/cam/cameras.json` - настройки камер
- `requirements.txt` - зависимости

### Документация: 3
- `README_UBUNTU.md`
- `DEPLOY.md`
- `PROJECT_STRUCTURE.md` (этот файл)

### Скрипты: 1
- `install_ubuntu.sh`

### Динамические файлы: 2 типа
- `vface.log` - лог файл
- `funci/json/faces.json` - база данных
- `funci/img/*` - изображения лиц (множество файлов)

## Поток данных

```
RTSP камера
    ↓
vface.py (capture_loop)
    ↓
Получение кадра (cv2.VideoCapture)
    ↓
Распознавание лиц (face_recognition)
    ↓
face_repo.py (FaceRepository.add_from_frame)
    ↓
├─→ Сохранение изображения → funci/img/[UUID]
└─→ Обновление базы → funci/json/faces.json
```

## Зависимости

### Системные (Ubuntu):
- python3-dev, cmake, build-essential
- libopenblas-dev, liblapack-dev
- ffmpeg

### Python пакеты:
- opencv-python (cv2)
- face-recognition
- numpy
- Pillow (PIL)

## Всего файлов в проекте: ~9 основных + динамические

**Основные файлы проекта:**
1. vface.py
2. funci/fun/face_repo.py
3. funci/fun/__init__.py
4. funci/cam/cameras.json
5. requirements.txt
6. install_ubuntu.sh
7. README_UBUNTU.md
8. DEPLOY.md
9. PROJECT_STRUCTURE.md

**Динамические файлы (создаются автоматически):**
- vface.log
- funci/json/faces.json
- funci/img/* (множество PNG файлов)

