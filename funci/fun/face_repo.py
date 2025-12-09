from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Tuple
import threading

import face_recognition
import numpy as np
from PIL import Image


@dataclass
class FaceRecord:
    id: int
    sn: str = "agent"
    images: Dict[str, str] = field(default_factory=dict)
    boxes: Dict[str, Tuple[int, int, int, int]] = field(default_factory=dict)
    encodings: List[List[float]] = field(default_factory=list)

    def next_image_key(self) -> str:
        return f"img{len(self.images) + 1}"


class FaceRepository:
    def __init__(
        self,
        img_dir: Path,
        json_dir: Path,
        json_name: str = "faces.json",
        tolerance: float = 0.45,
        face_padding: float = 0.3,
        logger=None,
        lock: threading.Lock | None = None,
    ) -> None:
        self.img_dir = img_dir
        self.json_dir = json_dir
        self.json_path = self.json_dir / json_name
        self.tolerance = tolerance
        self.face_padding = face_padding  # Отступ вокруг лица (30% по умолчанию)
        self.logger = logger
        self.lock = lock or threading.Lock()

        self.img_dir.mkdir(parents=True, exist_ok=True)
        self.json_dir.mkdir(parents=True, exist_ok=True)

        self.data = self._load_json()
        self.records: List[FaceRecord] = [
            self._entry_to_record(entry) for entry in self.data.get("faces", [])
        ]
        self.next_id = int(self.data.get("last_id", 0))

    def _log(self, message: str) -> None:
        if self.logger:
            self.logger.info(message)
        else:
            print(message)

    def _load_json(self) -> Dict[str, object]:
        if not self.json_path.exists():
            self._log(f"JSON база {self.json_path} не найдена, создаём новую")
            return {"last_id": 0, "faces": []}
        with self.json_path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def _save_json(self) -> None:
        self.data["last_id"] = self.next_id
        self.data["faces"] = [self._record_to_entry(rec) for rec in self.records]
        with self.json_path.open("w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def _entry_to_record(self, entry: Dict[str, object]) -> FaceRecord:
        return FaceRecord(
            id=entry["id"],
            sn=entry.get("sn", "agent"),
            images=entry.get("images", {}),
            boxes=entry.get("boxes", {}),
            encodings=entry.get("encodings", []),
        )

    def _record_to_entry(self, record: FaceRecord) -> Dict[str, object]:
        return {
            "id": record.id,
            "sn": record.sn,
            "images": record.images,
            "boxes": record.boxes,
            "encodings": record.encodings,
        }

    def _save_face_image(self, image_array, box) -> str:
        """
        Сохраняет изображение лица с отступом для лучшего качества.
        Использует padding вокруг лица для сохранения большего контекста.
        """
        top, right, bottom, left = box
        img_height, img_width = image_array.shape[:2]
        
        # Вычисляем размеры лица
        face_width = right - left
        face_height = bottom - top
        
        # Добавляем отступ вокруг лица (30% от размера лица)
        padding_x = int(face_width * self.face_padding)
        padding_y = int(face_height * self.face_padding)
        
        # Расширяем границы с учётом отступов
        crop_left = max(0, left - padding_x)
        crop_right = min(img_width, right + padding_x)
        crop_top = max(0, top - padding_y)
        crop_bottom = min(img_height, bottom + padding_y)
        
        # Обрезаем изображение с отступом
        face_region = image_array[crop_top:crop_bottom, crop_left:crop_right]
        
        # Конвертируем в PIL Image для сохранения в максимальном качестве
        face_img = Image.fromarray(face_region)
        
        file_id = uuid.uuid4().hex
        output_path = self.img_dir / file_id  # без расширения
        
        # Сохраняем PNG в максимальном качестве (PNG без потерь, но optimize=False для скорости)
        face_img.save(
            output_path,
            format="PNG",
            optimize=False,  # Не оптимизировать для максимальной скорости сохранения
            compress_level=1,  # Минимальное сжатие для быстрого сохранения (PNG всё равно без потерь)
        )
        
        return file_id

    def _find_match(self, encoding: np.ndarray) -> FaceRecord | None:
        best_record = None
        best_distance = self.tolerance
        for record in self.records:
            if not record.encodings:
                continue
            distances = face_recognition.face_distance(
                np.array(record.encodings), encoding
            )
            min_dist = distances.min()
            if min_dist <= best_distance:
                best_distance = min_dist
                best_record = record
        return best_record

    def add_from_frame(
        self,
        image_array,
        boxes: List[Tuple[int, int, int, int]],
        encodings: List[np.ndarray],
    ) -> None:
        for box, encoding in zip(boxes, encodings, strict=False):
            with self.lock:
                file_id = self._save_face_image(image_array, box)

                match = self._find_match(encoding)
                if match is None:
                    self.next_id += 1
                    record = FaceRecord(
                        id=self.next_id,
                        encodings=[encoding.tolist()],
                    )
                    key = record.next_image_key()
                    record.images[key] = file_id
                    record.boxes[key] = box
                    self.records.append(record)
                    self._log(f"➕ Новое лицо #{record.id}, файл={file_id}")
                else:
                    match.encodings.append(encoding.tolist())
                    key = match.next_image_key()
                    match.images[key] = file_id
                    match.boxes[key] = box
                    self._log(f"🔁 Добавлен ракурс к лицу #{match.id}, файл={file_id}")

                self._save_json()

