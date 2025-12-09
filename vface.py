from __future__ import annotations

import argparse
import logging
import os
import signal
import threading
import time
from pathlib import Path
from typing import Dict, Tuple
import json

import cv2
import face_recognition
import numpy as np

from funci.fun import FaceRepository

LOG_PATH = Path(__file__).with_name("vface.log")

CAM_CONFIG_DIR = Path(__file__).resolve().parent / "funci" / "cam"
CAM_CONFIG_FILE = CAM_CONFIG_DIR / "cameras.json"
DEFAULT_CAMERAS: Dict[str, Dict[str, str]] = {
    "1": {
        "ip": "10.10.60.149",
        "server": "10.10.60.149",
        "username": "admin",
        "password": "Kamera-12",
    },
    "2": {
        "ip": "10.10.60.145",
        "server": "10.10.60.145",
        "username": "admin",
        "password": "Kamera-12",
    },
    "3": {
        "ip": "10.10.60.6",
        "server": "10.10.60.6",
        "username": "admin",
        "password": "Kamera-1234",
    },
}


def build_rtsp(server: str, username: str, password: str) -> str:
    return f"rtsp://{username}:{password}@{server}:554/Streaming/Channels/101/"


def load_camera_config() -> Dict[str, Dict[str, str]]:
    CAM_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if CAM_CONFIG_FILE.exists():
        with CAM_CONFIG_FILE.open("r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict) and all(
            isinstance(v, dict)
            and "ip" in v
            and "server" in v
            and "username" in v
            and "password" in v
            for v in data.values()
        ):
            return data
    with CAM_CONFIG_FILE.open("w", encoding="utf-8") as f:
        json.dump(DEFAULT_CAMERAS, f, ensure_ascii=False, indent=2)
    return {k: v.copy() for k, v in DEFAULT_CAMERAS.items()}


def save_camera_config(cameras: Dict[str, Dict[str, str]]) -> None:
    CAM_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    with CAM_CONFIG_FILE.open("w", encoding="utf-8") as f:
        json.dump(cameras, f, ensure_ascii=False, indent=2)


def next_camera_key(cameras: Dict[str, Dict[str, str]]) -> str:
    nums = [int(k) for k in cameras.keys() if k.isdigit()]
    return str(max(nums, default=0) + 1)


def sorted_cameras(cameras: Dict[str, Dict[str, str]]):
    return sorted(cameras.items(), key=lambda item: int(item[0]) if item[0].isdigit() else item[0])


def setup_logger() -> logging.Logger:
    logger = logging.getLogger("vface")
    logger.setLevel(logging.INFO)

    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(message)s", "%Y-%m-%d %H:%M:%S"
    )

    file_handler = logging.FileHandler(LOG_PATH, encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Live распознавание лиц и пополнение базы."
    )
    parser.add_argument(
        "--img-dir",
        default="funci/img",
        help="Каталог для сохранения PNG лиц (без расширения в имени).",
    )
    parser.add_argument(
        "--json-dir",
        default="funci/json",
        help="Каталог с JSON базой.",
    )
    parser.add_argument(
        "--json-name",
        default="faces.json",
        help="Файл базы (внутри json-dir).",
    )
    parser.add_argument(
        "--tolerance",
        type=float,
        default=0.45,
        help="Порог сопоставления лиц.",
    )
    parser.add_argument(
        "--sample-interval",
        type=float,
        default=1.0,
        help="Интервал между обработанными кадрами (сек).",
    )
    return parser.parse_args()


def configure_ffmpeg() -> None:
    os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = (
        "rtsp_transport;tcp|buffer_size;102400|reorder_queue_size;0|"
        "max_delay;0|fflags;nobuffer|flags;low_delay|analyzeduration;0|probsize;32"
    )


def capture_loop(
    server: str,
    username: str,
    password: str,
    display: bool,
    sample_interval: float,
    repo: FaceRepository,
    logger: logging.Logger,
    stop_event: threading.Event,
    window_name: str,
) -> None:
    configure_ffmpeg()
    rtsp_url = build_rtsp(server, username, password)
    cap = cv2.VideoCapture(rtsp_url, cv2.CAP_FFMPEG)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    if not cap.isOpened():
        logger.error("Не удалось открыть RTSP поток %s", rtsp_url)
        return

    # Получаем информацию о разрешении камеры
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    logger.info("📹 Разрешение камеры: %dx%d, FPS: %.2f", width, height, fps)
    print(f"📹 Разрешение камеры {server}: {width}x{height} пикселей, FPS: {fps:.2f}")

    last_sample = 0.0
    logger.info("Старт live-обработки %s. Ctrl+C для остановки.", rtsp_url)

    try:
        while True:
            if stop_event.is_set():
                break
            ret, frame = cap.read()
            if not ret:
                logger.warning("Не удалось получить кадр, ждём...")
                time.sleep(0.5)
                continue

            now = time.time()
            if now - last_sample < sample_interval:
                continue
            last_sample = now

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            boxes = face_recognition.face_locations(rgb)
            if not boxes:
                logger.debug("Лиц не найдено в текущем кадре.")
            else:
                encodings = face_recognition.face_encodings(rgb, boxes)
                repo.add_from_frame(rgb, boxes, encodings)

            if display:
                vis = frame.copy()
                for (top, right, bottom, left) in boxes:
                    cv2.rectangle(vis, (left, top), (right, bottom), (0, 255, 0), 2)
                cv2.imshow(window_name, vis)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    logger.info("Остановка по клавише Q (%s).", window_name)
                    stop_event.set()
                    break

    except KeyboardInterrupt:
        logger.info("Остановка по Ctrl+C.")
    finally:
        cap.release()
        if display:
            cv2.destroyWindow(window_name)


def access_menu() -> Dict[str, Dict[str, str]]:
    cameras = load_camera_config()
    while True:
        print("\n=== Настройки камер ===")
        for key, cam in sorted_cameras(cameras):
            server = cam["server"]
            username = cam["username"]
            password = cam["password"]
            masked_pass = password[:2] + "*" * max(len(password) - 2, 0)
            print(f"{key}. {server} ({username}/{masked_pass})")
        print("a. Добавить/обновить камеру")
        print("r. Удалить камеру")
        print("0. Назад")
        choice = input("Выберите пункт: ").strip().lower()
        if choice == "0":
            return cameras
        if choice == "a":
            key = input("Введите номер камеры (Enter для авто): ").strip()
            if not key:
                key = next_camera_key(cameras)
            if not key.isdigit():
                print("❌ Номер камеры должен быть числом.")
                continue
            server = input("Server/IP: ").strip()
            username = input("Username: ").strip()
            password = input("Password: ").strip()
            if server and username and password:
                cameras[key] = {
                    "ip": server,
                    "server": server,
                    "username": username,
                    "password": password,
                }
                save_camera_config(cameras)
                print(f"✅ Камера {key} добавлена/обновлена.")
            else:
                print("❌ Нужно заполнить все поля.")
        elif choice == "r":
            key = input("Введите номер камеры для удаления: ").strip()
            if key in cameras:
                cameras.pop(key)
                save_camera_config(cameras)
                print(f"✅ Камера {key} удалена.")
            else:
                print("❌ Камера не найдена.")
        elif choice in cameras:
            ip = cameras[choice]["ip"]
            server = cameras[choice]["server"]
            username = cameras[choice]["username"]
            password = cameras[choice]["password"]
            print(f"Текущая камера {choice}: server={server}, user={username}")
            server_new = input("Новый server/IP (Enter чтобы оставить): ").strip()
            username_new = input("Новый username (Enter чтобы оставить): ").strip()
            password_new = input("Новый password (Enter чтобы оставить): ").strip()
            if server_new:
                server = server_new
                ip = server_new
            if username_new:
                username = username_new
            if password_new:
                password = password_new
            cameras[choice] = {
                "ip": ip,
                "server": server,
                "username": username,
                "password": password,
            }
            save_camera_config(cameras)
            print(f"✅ Камера {choice} обновлена.")
        else:
            print("❌ Некорректный выбор.")


def check_camera_resolution(server: str, username: str, password: str, logger: logging.Logger) -> None:
    """Проверяет разрешение камеры, подключаясь к RTSP потоку."""
    print(f"\n🔍 Проверка разрешения камеры {server}...")
    configure_ffmpeg()
    rtsp_url = build_rtsp(server, username, password)
    cap = cv2.VideoCapture(rtsp_url, cv2.CAP_FFMPEG)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    if not cap.isOpened():
        print(f"❌ Не удалось подключиться к камере {server}")
        logger.error("Не удалось открыть RTSP поток для проверки: %s", rtsp_url)
        return

    try:
        # Получаем несколько кадров для стабилизации
        for _ in range(3):
            ret, frame = cap.read()
            if ret:
                break
            time.sleep(0.2)

        if not ret or frame is None:
            print(f"❌ Не удалось получить кадр с камеры {server}")
            return

        height, width = frame.shape[:2]
        fps = cap.get(cv2.CAP_PROP_FPS)
        fourcc = int(cap.get(cv2.CAP_PROP_FOURCC))
        fourcc_str = "".join([chr((fourcc >> 8 * i) & 0xFF) for i in range(4)])

        print(f"\n✅ Информация о камере {server}:")
        print(f"   📐 Разрешение: {width}x{height} пикселей")
        print(f"   🎬 FPS: {fps:.2f}")
        print(f"   🎞️  Кодек: {fourcc_str}")
        print(f"   💾 Размер кадра: {width * height:,} пикселей")
        
        # Показываем пример кадра
        print(f"\n   Показываю пример кадра (нажмите любую клавишу для закрытия)...")
        cv2.imshow(f"Камера {server} - {width}x{height}", frame)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

        logger.info("Проверка камеры %s: %dx%d, FPS: %.2f", server, width, height, fps)

    except Exception as e:
        print(f"❌ Ошибка при проверке камеры: {e}")
        logger.error("Ошибка проверки камеры %s: %s", server, e)
    finally:
        cap.release()


def view_face(face_id: int, img_dir: Path, json_dir: Path, json_name: str, logger: logging.Logger) -> None:
    """Показывает все изображения лица с указанным ID в одном окне."""
    json_path = json_dir / json_name
    if not json_path.exists():
        print(f"❌ Файл базы {json_path} не найден.")
        return
    
    try:
        with json_path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        
        faces = data.get("faces", [])
        face_data = None
        for face in faces:
            if face.get("id") == face_id:
                face_data = face
                break
        
        if not face_data:
            print(f"❌ Лицо с ID {face_id} не найдено в базе.")
            return
        
        images = face_data.get("images", {})
        if not images:
            print(f"❌ У лица {face_id} нет изображений.")
            return
        
        print(f"\n📸 Лицо #{face_id} (sn: {face_data.get('sn', 'agent')})")
        print(f"   Найдено изображений: {len(images)}")
        
        # Загружаем все изображения
        loaded_images = []
        for img_key, img_uuid in sorted(images.items()):
            img_path = img_dir / img_uuid
            if not img_path.exists():
                logger.warning("Изображение не найдено: %s", img_path)
                print(f"   ⚠️  {img_key}: файл не найден ({img_uuid})")
                continue
            
            try:
                img = cv2.imread(str(img_path))
                if img is None:
                    logger.warning("Не удалось загрузить изображение: %s", img_path)
                    print(f"   ⚠️  {img_key}: ошибка загрузки")
                    continue
                
                h, w = img.shape[:2]
                loaded_images.append((img_key, img_uuid, img))
                print(f"   ✅ {img_key}: {img_uuid} ({w}x{h} px)")
            except Exception as e:
                logger.error("Ошибка при загрузке %s: %s", img_path, e)
                print(f"   ❌ {img_key}: ошибка ({e})")
        
        if not loaded_images:
            print("❌ Не удалось загрузить ни одного изображения.")
            return
        
        # Параметры отображения
        TARGET_SIZE = 600  # Увеличенный размер для лучшего качества
        PADDING = 15  # Отступ между изображениями
        TEXT_HEIGHT = 30  # Высота текста под изображением
        
        # Вычисляем размеры сетки
        num_images = len(loaded_images)
        cols = min(2, num_images)  # Максимум 2 колонки для больших изображений
        rows = (num_images + cols - 1) // cols  # Округление вверх
        
        # Размеры каждого изображения с текстом
        cell_width = TARGET_SIZE + PADDING * 2
        cell_height = TARGET_SIZE + TEXT_HEIGHT + PADDING * 2
        
        # Размер итогового окна
        window_width = cols * cell_width
        window_height = rows * cell_height
        
        # Создаём пустое изображение для сетки
        grid_img = np.ones((window_height, window_width, 3), dtype=np.uint8) * 255
        
        # Размещаем изображения в сетке
        for idx, (img_key, img_uuid, img) in enumerate(loaded_images):
            row = idx // cols
            col = idx % cols
            
            # Изменяем размер изображения с высококачественной интерполяцией
            h, w = img.shape[:2]
            
            # Если изображение меньше целевого размера, увеличиваем его
            # Если больше - уменьшаем, но сохраняем пропорции
            if w < TARGET_SIZE and h < TARGET_SIZE:
                # Увеличиваем маленькие изображения
                scale = min(TARGET_SIZE / w, TARGET_SIZE / h)
                new_w = int(w * scale)
                new_h = int(h * scale)
                # Используем LANCZOS4 для лучшего качества при увеличении
                resized = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
            else:
                # Уменьшаем большие изображения
                scale = min(TARGET_SIZE / w, TARGET_SIZE / h)
                new_w = int(w * scale)
                new_h = int(h * scale)
                # Используем LANCZOS4 для лучшего качества при уменьшении
                resized = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
            
            # Вычисляем позицию для центрирования
            x_offset = (TARGET_SIZE - new_w) // 2
            y_offset = (TARGET_SIZE - new_h) // 2
            
            x_start = col * cell_width + PADDING + x_offset
            y_start = row * cell_height + PADDING + y_offset
            x_end = x_start + new_w
            y_end = y_start + new_h
            
            # Вставляем изображение
            grid_img[y_start:y_end, x_start:x_end] = resized
            
            # Добавляем текст под изображением
            text_y = row * cell_height + TARGET_SIZE + PADDING + TEXT_HEIGHT - 5
            text_x = col * cell_width + PADDING
            label = f"{img_key} ({img_uuid[:8]}...)"
            cv2.putText(
                grid_img,
                label,
                (text_x, text_y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 0, 0),
                1,
                cv2.LINE_AA
            )
        
        # Показываем в одном окне
        window_name = f"Лицо #{face_id} - {len(loaded_images)} изображений"
        print(f"\n🖼️  Открыто окно: {window_name}")
        print("   Нажмите любую клавишу для закрытия...")
        
        cv2.imshow(window_name, grid_img)
        cv2.waitKey(0)
        cv2.destroyWindow(window_name)
        
        print("✅ Просмотр завершён.")
        logger.info("Просмотр лица #%d: показано %d изображений", face_id, len(loaded_images))
        
    except json.JSONDecodeError as e:
        print(f"❌ Ошибка чтения JSON: {e}")
        logger.error("Ошибка парсинга JSON: %s", e)
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        logger.error("Ошибка при просмотре лица: %s", e)


def check_resolution_menu(cameras: Dict[str, Dict[str, str]], logger: logging.Logger) -> None:
    """Меню для проверки разрешения камер."""
    while True:
        print("\n=== Проверка разрешения камер ===")
        for key, cam in sorted_cameras(cameras):
            print(f"{key}. Камера {cam['ip']}")
        print("a. Проверить все камеры")
        print("0. Назад")
        choice = input("Выберите пункт: ").strip().lower()
        
        if choice == "0":
            return
        elif choice == "a":
            for cam_key, cam in sorted_cameras(cameras):
                server = cam["server"]
                username = cam["username"]
                password = cam["password"]
                check_camera_resolution(server, username, password, logger)
                time.sleep(1)  # Небольшая пауза между проверками
        elif choice in cameras:
            cam = cameras[choice]
            server = cam["server"]
            username = cam["username"]
            password = cam["password"]
            check_camera_resolution(server, username, password, logger)
        else:
            print("❌ Некорректный выбор.")


def main_menu(cameras: Dict[str, Dict[str, str]]) -> str:
    print("\n=== Меню Лиц ===")
    for key, cam in sorted_cameras(cameras):
        print(f"{key}. Камера {cam['ip']}")
    print("4. Все камеры")
    print("5. Настройки доступа камер")
    print("6. Просмотр лиц")
    print("7. Проверка разрешения камер")
    print("0. Выход")
    return input("Выберите пункт: ").strip()


def display_menu() -> str | None:
    while True:
        print("\n--- Показ видео ---")
        print("1. Показать видео (live)")
        print("2. Без вывода видео")
        print("0. Назад")
        choice = input("Выберите опцию: ").strip()
        if choice in {"1", "2", "0"}:
            return choice
        print("Некорректный выбор.")


def main() -> None:
    args = parse_args()
    logger = setup_logger()

    img_dir = Path(args.img_dir)
    json_dir = Path(args.json_dir)

    repo_lock = threading.Lock()
    repo = FaceRepository(
        img_dir=img_dir,
        json_dir=json_dir,
        json_name=args.json_name,
        tolerance=args.tolerance,
        logger=logger,
        lock=repo_lock,
    )

    # корректно завершать по CTRL+C
    signal.signal(signal.SIGINT, signal.default_int_handler)

    while True:
        cameras = load_camera_config()
        choice = main_menu(cameras)
        if choice == "0":
            logger.info("Выход из меню.")
            break
        if choice == "5":
            cameras = access_menu()
            continue
        if choice == "6":
            try:
                face_id_str = input("\nВведите номер лица для просмотра: ").strip()
                face_id = int(face_id_str)
                view_face(face_id, img_dir, json_dir, args.json_name, logger)
            except ValueError:
                print("❌ Некорректный номер. Введите число.")
            except KeyboardInterrupt:
                print("\n❌ Отменено.")
            continue
        if choice == "7":
            check_resolution_menu(cameras, logger)
            continue
        if choice == "4":
            if not cameras:
                print("❌ Нет настроенных камер. Добавьте их в меню настроек.")
                continue
            disp_choice = display_menu()
            if disp_choice == "0" or disp_choice is None:
                continue
            display = disp_choice == "1"
            stop_event = threading.Event()
            threads = []
            try:
                for cam_key, cam in sorted_cameras(cameras):
                    ip = cam["ip"]
                    server = cam["server"]
                    username = cam["username"]
                    password = cam["password"]
                    window_name = f"vface {ip}" if display else f"{ip}"
                    logger.info("Параллельный запуск камеры %s", ip)
                    thread = threading.Thread(
                        target=capture_loop,
                        args=(
                            server,
                            username,
                            password,
                            display,
                            args.sample_interval,
                            repo,
                            logger,
                            stop_event,
                            window_name,
                        ),
                        daemon=True,
                    )
                    thread.start()
                    threads.append(thread)

                while any(thread.is_alive() for thread in threads):
                    time.sleep(0.5)
            except KeyboardInterrupt:
                logger.info("Остановка всех камер (Ctrl+C).")
                stop_event.set()
            finally:
                stop_event.set()
                for thread in threads:
                    thread.join()
            continue

        if choice in cameras:
            disp_choice = display_menu()
            if disp_choice == "0" or disp_choice is None:
                continue
            display = disp_choice == "1"
            cam = cameras[choice]
            ip = cam["ip"]
            server = cam["server"]
            username = cam["username"]
            password = cam["password"]
            logger.info("Запуск камеры %s", ip)
            stop_event = threading.Event()
            try:
                capture_loop(
                    server=server,
                    username=username,
                    password=password,
                    display=display,
                    sample_interval=args.sample_interval,
                    repo=repo,
                    logger=logger,
                    stop_event=stop_event,
                    window_name=f"vface {ip}" if display else f"{ip}",
                )
            except KeyboardInterrupt:
                logger.info("Остановка по Ctrl+C.")
                stop_event.set()
        else:
            print("Некорректный пункт, попробуйте снова.")


if __name__ == "__main__":
    main()

