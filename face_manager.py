import cv2
import numpy as np
import os
import pickle
from datetime import datetime
import tkinter as tk
from tkinter import simpledialog, messagebox
import shutil  # ← ДОБАВЛЕНО для удаления папки


class FaceManager:
    def __init__(self, app):
        """Инициализация менеджера лиц"""
        self.app = app
        self.known_faces_encodings = []
        self.known_faces_names = []
        self.current_face_names = {}
        self.last_frame = None
        self.last_faces = []

        # Папки для хранения данных
        self.faces_dir = "known_faces"
        self.data_file = "face_data.pkl"

        os.makedirs(self.faces_dir, exist_ok=True)

        # Загружаем сохраненные лица
        self.load_faces()

    def load_faces(self):
        """Загрузка сохраненных лиц"""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, "rb") as f:
                    data = pickle.load(f)
                    self.known_faces_encodings = data.get("encodings", [])
                    self.known_faces_names = data.get("names", [])
                print(f"✅ Загружено {len(self.known_faces_names)} известных лиц")
        except Exception as e:
            print(f"⚠️  Ошибка загрузки лиц: {e}")
            self.known_faces_encodings = []
            self.known_faces_names = []

    def save_faces(self):
        """Сохранение лиц в файл"""
        try:
            data = {
                "encodings": self.known_faces_encodings,
                "names": self.known_faces_names,
            }
            with open(self.data_file, "wb") as f:
                pickle.dump(data, f)
            print(f"✅ Сохранено {len(self.known_faces_names)} лиц")
        except Exception as e:
            print(f"⚠️  Ошибка сохранения лиц: {e}")

    def clear_all_faces(self):
        """Полная очистка базы всех сохраненных лиц"""
        try:
            # 1. Удаляем все файлы в папке known_faces
            if os.path.exists(self.faces_dir):
                for filename in os.listdir(self.faces_dir):
                    file_path = os.path.join(self.faces_dir, filename)
                    try:
                        if os.path.isfile(file_path) or os.path.islink(file_path):
                            os.unlink(file_path)
                        elif os.path.isdir(file_path):
                            shutil.rmtree(file_path)
                    except Exception as e:
                        print(f"Ошибка удаления {file_path}: {e}")

                print(f"🗑️  Удалены все файлы из папки {self.faces_dir}")

            # 2. Удаляем файл с данными
            if os.path.exists(self.data_file):
                os.remove(self.data_file)
                print(f"🗑️  Удален файл данных {self.data_file}")

            # 3. Очищаем списки в памяти
            self.known_faces_encodings = []
            self.known_faces_names = []
            self.current_face_names = {}
            self.last_frame = None
            self.last_faces = []

            # 4. Создаем пустую папку заново
            os.makedirs(self.faces_dir, exist_ok=True)

            # 5. Сохраняем пустую базу
            self.save_faces()

            print("✅ База лиц полностью очищена")
            return True

        except Exception as e:
            print(f"❌ Ошибка очистки базы лиц: {e}")
            import traceback

            traceback.print_exc()
            return False

    def get_face_encoding(self, face_img):
        """Получение кодировки лица (упрощенная версия)"""
        # В реальном проекте здесь будет face_recognition.face_encodings()
        # Для демонстрации создаем простой "отпечаток"

        # Преобразуем в grayscale и изменяем размер
        gray = cv2.cvtColor(face_img, cv2.COLOR_BGR2GRAY)
        resized = cv2.resize(gray, (64, 64))

        # Нормализуем и создаем "отпечаток"
        normalized = resized / 255.0
        encoding = normalized.flatten()

        return encoding

    def recognize_face(self, face_img):
        """Распознавание лица"""
        if len(self.known_faces_encodings) == 0:
            return "Неизвестно"

        # Получаем кодировку текущего лица
        current_encoding = self.get_face_encoding(face_img)

        # Ищем ближайшее совпадение
        best_match_index = None
        best_distance = float("inf")

        for i, known_encoding in enumerate(self.known_faces_encodings):
            # Упрощенное сравнение
            distance = np.linalg.norm(current_encoding - known_encoding)

            if distance < best_distance:
                best_distance = distance
                best_match_index = i

        # Если нашли достаточно близкое совпадение
        if best_match_index is not None and best_distance < 0.6:
            return self.known_faces_names[best_match_index]

        return "Неизвестно"

    def recognize_and_draw_faces(self, frame, faces):
        """Распознавание лиц и их обводка"""
        recognized_names = []
        self.current_face_names = {}
        self.last_frame = frame.copy()
        self.last_faces = faces.copy()

        for i, (x, y, w, h) in enumerate(faces):
            # Извлекаем лицо из кадра
            face_img = frame[y : y + h, x : x + w]

            # Распознаем лицо
            name = self.recognize_face(face_img)

            recognized_names.append(name)
            self.current_face_names[i] = {
                "name": name,
                "face_img": face_img,
                "location": (x, y, w, h),
                "x": x,
                "y": y,
                "w": w,
                "h": h,
            }

        return recognized_names

    def save_unknown_face(self, face_id, name):
        """Сохранение неизвестного лица"""
        try:
            print(f"🔍 Попытка сохранить лицо ID: {face_id}")

            # Проверяем есть ли текущие лица
            if not self.current_face_names:
                print("⚠️  Нет данных о текущих лицах")
                return False

            # Получаем все неизвестные лица
            unknown_faces = self.get_unknown_faces_list()
            print(f"📊 Неизвестных лиц найдено: {len(unknown_faces)}")

            if not unknown_faces:
                print("⚠️  Нет неизвестных лиц для сохранения")
                return False

            # Если указан face_id, проверяем его корректность
            if face_id >= len(unknown_faces):
                print(
                    f"⚠️  Некорректный face_id: {face_id}, максимум: {len(unknown_faces)-1}"
                )
                face_id = 0

            # Берем выбранное лицо
            face_data = unknown_faces[face_id]

            # Извлекаем лицо из последнего кадра
            x, y, w, h = face_data["location"]
            face_img = self.last_frame[y : y + h, x : x + w]

            # Сохраняем изображение
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_name = "".join(
                c for c in name if c.isalnum() or c in (" ", "-", "_")
            ).rstrip()
            face_filename = f"{self.faces_dir}/{safe_name}_{timestamp}.jpg"
            cv2.imwrite(face_filename, face_img)

            # Получаем кодировку лица
            encoding = self.get_face_encoding(face_img)

            # Добавляем в базу
            self.known_faces_encodings.append(encoding)
            self.known_faces_names.append(name)

            # Сохраняем в файл
            self.save_faces()

            # Обновляем текущее имя лица
            for idx, data in self.current_face_names.items():
                if (
                    data["x"] == x
                    and data["y"] == y
                    and data["w"] == w
                    and data["h"] == h
                ):
                    data["name"] = name
                    break

            print(f"✅ Лицо сохранено как '{name}' (файл: {face_filename})")
            return True

        except Exception as e:
            print(f"❌ Ошибка сохранения лица: {e}")
            import traceback

            traceback.print_exc()

        return False

    def get_unknown_faces_count(self):
        """Получение количества неизвестных лиц"""
        count = 0
        for face_data in self.current_face_names.values():
            if face_data["name"] == "Неизвестно":
                count += 1
        return count

    def get_unknown_faces_list(self):
        """Получение списка неизвестных лиц"""
        unknown_faces = []

        for face_id, face_data in self.current_face_names.items():
            if face_data["name"] == "Неизвестно":
                unknown_faces.append(
                    {
                        "id": face_id,
                        "face_img": face_data["face_img"],
                        "location": (
                            face_data["x"],
                            face_data["y"],
                            face_data["w"],
                            face_data["h"],
                        ),
                    }
                )

        return unknown_faces

    def get_database_info(self):
        """Получение информации о базе данных"""
        return {
            "total_faces": len(self.known_faces_names),
            "known_names": self.known_faces_names.copy(),
            "faces_dir": self.faces_dir,
            "data_file": self.data_file,
        }
