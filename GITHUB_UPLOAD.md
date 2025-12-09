# Инструкция по загрузке на GitHub

## ⚠️ Важно перед загрузкой

1. **Проверьте файл `funci/cam/cameras.json`** - он содержит пароли камер!
   - Если хотите загрузить его на GitHub, убедитесь, что репозиторий приватный
   - Или раскомментируйте строку в `.gitignore`: `# funci/cam/cameras.json` → `funci/cam/cameras.json`

2. **Убедитесь, что `.gitignore` настроен правильно** - он исключает:
   - Логи (`*.log`)
   - Изображения лиц (`funci/img/*`)
   - Базу данных (`funci/json/faces.json`)

## 📤 Загрузка на GitHub

### Вариант 1: Через командную строку (Git)

```bash
# 1. Перейдите в папку проекта
cd E:\py\hik\yolo

# 2. Инициализируйте Git репозиторий (если ещё не сделано)
git init

# 3. Добавьте удалённый репозиторий
git remote add origin https://github.com/mahmudproduction/hikfacerec.git

# 4. Проверьте, что будет загружено
git status

# 5. Добавьте все файлы
git add .

# 6. Создайте первый коммит
git commit -m "Initial commit: HikFaceRec - система распознавания лиц"

# 7. Загрузите на GitHub
git branch -M main
git push -u origin main
```

### Вариант 2: Через GitHub Desktop

1. Откройте GitHub Desktop
2. File → Add Local Repository
3. Выберите папку `E:\py\hik\yolo`
4. Нажмите "Publish repository"
5. Выберите `mahmudproduction/hikfacerec`

### Вариант 3: Через веб-интерфейс GitHub

1. Откройте https://github.com/mahmudproduction/hikfacerec
2. Нажмите "uploading an existing file"
3. Перетащите файлы из папки `yolo` (кроме тех, что в `.gitignore`)

## 📋 Файлы, которые будут загружены

✅ **Будут загружены:**
- `vface.py`
- `funci/fun/face_repo.py`
- `funci/fun/__init__.py`
- `requirements.txt`
- `install_ubuntu.sh`
- `README.md`
- `README_UBUNTU.md`
- `DEPLOY.md`
- `PROJECT_STRUCTURE.md`
- `GITHUB_UPLOAD.md`
- `.gitignore`
- `funci/cam/cameras.json` (если не исключён в .gitignore)
- `funci/img/.gitkeep`
- `funci/json/.gitkeep`

❌ **НЕ будут загружены:**
- `vface.log`
- `funci/img/*` (изображения лиц)
- `funci/json/faces.json` (база данных)
- `__pycache__/`
- `вудд/` (старая папка)

## 🔐 Безопасность

Если репозиторий публичный, **обязательно** исключите `funci/cam/cameras.json`:

1. Откройте `.gitignore`
2. Найдите строку: `# funci/cam/cameras.json`
3. Раскомментируйте: `funci/cam/cameras.json`
4. Сохраните файл

Или создайте `funci/cam/cameras.json.example` с примером без паролей:

```json
{
  "1": {
    "ip": "10.10.60.149",
    "server": "10.10.60.149",
    "username": "admin",
    "password": "CHANGE_ME"
  }
}
```

## 🚀 После загрузки на Ubuntu

```bash
# Клонируйте репозиторий
git clone https://github.com/mahmudproduction/hikfacerec.git
cd hikfacerec

# Установите зависимости
chmod +x install_ubuntu.sh
./install_ubuntu.sh

# Настройте камеры (если cameras.json не был загружен)
# Отредактируйте funci/cam/cameras.json или используйте меню в программе

# Запустите
python3 vface.py
```

## 📝 Обновление репозитория

После изменений:

```bash
git add .
git commit -m "Описание изменений"
git push
```

