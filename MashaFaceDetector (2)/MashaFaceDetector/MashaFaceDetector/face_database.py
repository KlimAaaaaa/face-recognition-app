"""
Модуль для управления базой данных лиц
"""

import json
import os
import pickle
import numpy as np
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import cv2


class FaceDatabase:
    """Класс для хранения и управления базой данных лиц"""

    def __init__(
        self,
        db_path: str = "face_database.json",
        embeddings_path: str = "face_embeddings.pkl",
    ):
        self.db_path = db_path
        self.embeddings_path = embeddings_path
        self.faces: Dict[str, Dict] = {}
        self.face_embeddings: Dict[str, np.ndarray] = {}
        self.next_id = 1

        self.load_database()
        print(f"✅ База данных лиц загружена. Записей: {len(self.faces)}")

    def load_database(self):
        """Загрузка базы данных из файлов"""
        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, "r", encoding="utf-8") as f:
                    self.faces = json.load(f)
                print(f"📁 Загружено {len(self.faces)} записей")

                if self.faces:
                    max_id = max(int(face_id) for face_id in self.faces.keys())
                    self.next_id = max_id + 1
            except Exception as e:
                print(f"❌ Ошибка загрузки базы данных: {e}")
                self.faces = {}

        if os.path.exists(self.embeddings_path):
            try:
                with open(self.embeddings_path, "rb") as f:
                    self.face_embeddings = pickle.load(f)
                print(f"📁 Загружено {len(self.face_embeddings)} эмбеддингов")
            except Exception as e:
                print(f"❌ Ошибка загрузки эмбеддингов: {e}")
                self.face_embeddings = {}

    def save_database(self):
        """Сохранение базы данных в файлы"""
        try:
            with open(self.db_path, "w", encoding="utf-8") as f:
                json.dump(self.faces, f, ensure_ascii=False, indent=2)

            with open(self.embeddings_path, "wb") as f:
                pickle.dump(self.face_embeddings, f)

            print(f"💾 База данных сохранена")

        except Exception as e:
            print(f"❌ Ошибка сохранения базы данных: {e}")

    def add_face(
        self, face_image: np.ndarray, name: str, info: str = "", save_image: bool = True
    ) -> str:
        """Добавление нового лица в базу данных"""
        face_id = str(self.next_id)
        self.next_id += 1

        # Сохраняем изображение
        image_path = ""
        if save_image and face_image is not None and face_image.size > 0:
            faces_dir = "saved_faces"
            os.makedirs(faces_dir, exist_ok=True)

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            image_filename = f"{face_id}_{name.replace(' ', '_')}_{timestamp}.jpg"
            image_path = os.path.join(faces_dir, image_filename)

            try:
                cv2.imwrite(image_path, face_image)
                print(f"📸 Изображение лица сохранено: {image_path}")
            except Exception as e:
                print(f"❌ Ошибка сохранения изображения: {e}")
                image_path = ""

        # Генерируем эмбеддинг
        embedding = self.generate_embedding(face_image)

        # Сохраняем данные
        self.faces[face_id] = {
            "id": face_id,
            "name": name,
            "info": info,
            "image_path": image_path,
            "created_at": datetime.now().isoformat(),
            "last_seen": datetime.now().isoformat(),
            "encounter_count": 1,
        }

        if embedding is not None:
            self.face_embeddings[face_id] = embedding

        self.save_database()
        print(f"✅ Добавлено новое лицо: {name} (ID: {face_id})")
        return face_id

    def update_face_info(self, face_id: str, name: str = None, info: str = None):
        """Обновление информации о лице"""
        if face_id in self.faces:
            if name is not None:
                self.faces[face_id]["name"] = name
            if info is not None:
                self.faces[face_id]["info"] = info
            self.faces[face_id]["last_seen"] = datetime.now().isoformat()
            self.save_database()
            print(f"🔄 Обновлена информация для лица {face_id}")
        else:
            print(f"❌ Лицо с ID {face_id} не найдено")

    def recognize_face(
        self, face_image: np.ndarray, threshold: float = 0.7
    ) -> Tuple[Optional[str], float]:
        """Распознавание лица"""
        if not self.face_embeddings:
            return None, 0.0

        query_embedding = self.generate_embedding(face_image)
        if query_embedding is None:
            return None, 0.0

        best_match_id = None
        best_similarity = 0.0

        for face_id, embedding in self.face_embeddings.items():
            similarity = self.calculate_similarity(query_embedding, embedding)

            if similarity > best_similarity and similarity >= threshold:
                best_similarity = similarity
                best_match_id = face_id

        return best_match_id, best_similarity

    def generate_embedding(self, face_image: np.ndarray) -> Optional[np.ndarray]:
        """Генерация эмбеддинга для лица"""
        try:
            if face_image.size == 0:
                return None

            if len(face_image.shape) == 3:
                gray = cv2.cvtColor(face_image, cv2.COLOR_BGR2GRAY)
            else:
                gray = face_image

            gray = cv2.resize(gray, (100, 100))
            hist = cv2.calcHist([gray], [0], None, [64], [0, 256])
            hist = cv2.normalize(hist, hist).flatten()

            return hist

        except Exception as e:
            print(f"❌ Ошибка генерации эмбеддинга: {e}")
            return None

    def calculate_similarity(self, emb1: np.ndarray, emb2: np.ndarray) -> float:
        """Вычисление схожести между эмбеддингами"""
        try:
            dot_product = np.dot(emb1, emb2)
            norm1 = np.linalg.norm(emb1)
            norm2 = np.linalg.norm(emb2)

            if norm1 == 0 or norm2 == 0:
                return 0.0

            similarity = dot_product / (norm1 * norm2)
            return float(similarity)

        except Exception as e:
            print(f"❌ Ошибка вычисления схожести: {e}")
            return 0.0

    def get_face_info(self, face_id: str) -> Optional[Dict]:
        """Получение информации о лице по ID"""
        return self.faces.get(face_id)

    def get_all_faces(self) -> List[Dict]:
        """Получение списка всех лиц"""
        return list(self.faces.values())

    def delete_face(self, face_id: str):
        """Удаление лица из базы данных"""
        if face_id in self.faces:
            face_data = self.faces[face_id]
            if "image_path" in face_data and os.path.exists(face_data["image_path"]):
                try:
                    os.remove(face_data["image_path"])
                except:
                    pass

            del self.faces[face_id]

            if face_id in self.face_embeddings:
                del self.face_embeddings[face_id]

            self.save_database()
            print(f"🗑️ Лицо {face_id} удалено")
        else:
            print(f"❌ Лицо с ID {face_id} не найдено")

    def increment_encounter(self, face_id: str):
        """Увеличивает счетчик встреч для лица"""
        if face_id in self.faces:
            self.faces[face_id]["encounter_count"] += 1
            self.faces[face_id]["last_seen"] = datetime.now().isoformat()

    def search_faces(self, query: str) -> List[Dict]:
        """Поиск лиц по имени или информации"""
        results = []
        query_lower = query.lower()

        for face_data in self.faces.values():
            if (
                query_lower in face_data["name"].lower()
                or query_lower in face_data.get("info", "").lower()
            ):
                results.append(face_data)

        return results


# Синглтон экземпляр базы данных
_face_db_instance = None


def get_face_database() -> FaceDatabase:
    """Получение экземпляра базы данных лиц"""
    global _face_db_instance
    if _face_db_instance is None:
        _face_db_instance = FaceDatabase()
    return _face_db_instance
