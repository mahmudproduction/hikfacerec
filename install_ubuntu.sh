#!/bin/bash
# Скрипт установки зависимостей для vface.py на Ubuntu

set -e

echo "=== Установка системных зависимостей ==="

# Обновление списка пакетов
sudo apt-get update

# Системные пакеты для face-recognition и dlib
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

echo ""
echo "=== Установка Python зависимостей ==="

# Установка Python пакетов
pip3 install --upgrade pip
pip3 install -r requirements.txt

echo ""
echo "=== Проверка установки ==="
python3 -c "import cv2; import face_recognition; import numpy; from PIL import Image; print('✅ Все зависимости установлены успешно!')"

echo ""
echo "=== Готово! ==="
echo "Теперь можно запускать: python3 vface.py"

