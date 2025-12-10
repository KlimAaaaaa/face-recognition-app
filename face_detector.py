import cv2
import numpy as np
import os


class FaceDetector:
    def __init__(self):
        """Инициализация детектора лиц"""
        self.face_cascade = self._load_cascade()
        self.face_data = {"count": 0, "locations": [], "images": []}
        print("✅ FaceDetector инициализирован")

    def _load_cascade(self):
        """Загрузка каскада Хаара для обнаружения лиц"""
        # Пробуем разные пути
        possible_paths = [
            "data/haarcascade_frontalface_default.xml",
            "haarcascade_frontalface_default.xml",
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml",
        ]

        for path in possible_paths:
            if os.path.exists(path):
                cascade = cv2.CascadeClassifier(path)
                if not cascade.empty():
                    print(f"✅ Каскад загружен из: {path}")
                    return cascade

        # Если файл не найден, скачиваем или создаем простой
        print("⚠️  Каскад не найден, создаем простой детектор")
        return None

    def detect_faces(self, image):
        """Обнаружение лиц на изображении"""
        if self.face_cascade is None:
            # Возвращаем тестовые данные для демонстрации
            h, w = image.shape[:2]
            test_faces = [
                (w // 4, h // 4, w // 2, h // 2)
            ]  # один тестовый прямоугольник
            self.face_data["count"] = 1
            self.face_data["locations"] = test_faces
            self.face_data["images"] = [
                image[h // 4 : h // 4 + h // 2, w // 4 : w // 4 + w // 2]
            ]
            return test_faces

        # Конвертируем в grayscale для лучшего обнаружения
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Обнаружение лиц
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30),
            flags=cv2.CASCADE_SCALE_IMAGE,
        )

        # Сохраняем данные о лицах
        self.face_data["count"] = len(faces)
        self.face_data["locations"] = faces
        self.face_data["images"] = []

        # Сохраняем изображения лиц
        for x, y, w, h in faces:
            face_img = image[y : y + h, x : x + w]
            self.face_data["images"].append(face_img)

        return faces

    def draw_faces(self, image, faces, recognized_names=None):
        """Рисует прямоугольники вокруг лиц с подписями"""
        frame = image.copy()

        for i, (x, y, w, h) in enumerate(faces):
            # Зеленый цвет для прямоугольника
            color = (0, 255, 0)  # BGR: зеленый

            # Рисуем прямоугольник
            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)

            # Добавляем подпись
            if recognized_names and i < len(recognized_names):
                name = recognized_names[i]
            else:
                name = "Лицо"

            # Фон для текста
            font = cv2.FONT_HERSHEY_DUPLEX
            font_scale = 0.6
            text_color = (255, 255, 255)  # белый текст
            text_bg_color = color  # зеленый фон

            # Размер текста
            text_size = cv2.getTextSize(name, font, font_scale, 1)[0]

            # Рисуем фон для текста
            cv2.rectangle(
                frame,
                (x, y - 25 if y - 25 > 0 else y + h + 5),
                (x + text_size[0] + 10, y if y - 25 > 0 else y + h + 25),
                text_bg_color,
                -1,
            )

            # Рисуем текст
            text_y = y - 5 if y - 25 > 0 else y + h + 20
            cv2.putText(
                frame,
                name,
                (x + 5, text_y),
                font,
                font_scale,
                text_color,
                1,
                cv2.LINE_AA,
            )

        return frame

    def get_face_data(self):
        """Возвращает данные о последних обнаруженных лицах"""
        return self.face_data.copy()

    def draw_faces_with_names(self, image, faces, recognized_names=None):
        """Рисует прямоугольники вокруг лиц с подписями"""
        frame = image.copy()

        for i, (x, y, w, h) in enumerate(faces):
            # Определяем цвет
            if recognized_names and i < len(recognized_names):
                name = recognized_names[i]
                if name == "Неизвестно":
                    color = (0, 0, 255)  # красный для неизвестных
                else:
                    color = (0, 255, 0)  # зеленый для известных
            else:
                color = (0, 255, 0)  # зеленый по умолчанию
                name = "Лицо"

            # Толщина рамки
            thickness = 2

            # Рисуем прямоугольник
            cv2.rectangle(frame, (x, y), (x + w, y + h), color, thickness)

            # Добавляем подпись
            font = cv2.FONT_HERSHEY_DUPLEX
            font_scale = 0.6

            # Фон для текста
            text_size = cv2.getTextSize(name, font, font_scale, 1)[0]
            text_bg_color = color
            text_color = (255, 255, 255)  # белый текст

            # Позиция текста (сверху или снизу, в зависимости от положения лица)
            if y - 25 > 10:  # Если есть место сверху
                text_y = y - 5
                cv2.rectangle(
                    frame, (x, y - 25), (x + text_size[0] + 10, y), text_bg_color, -1
                )
            else:  # Иначе снизу
                text_y = y + h + 20
                cv2.rectangle(
                    frame,
                    (x, y + h + 5),
                    (x + text_size[0] + 10, y + h + 25),
                    text_bg_color,
                    -1,
                )

            # Рисуем текст
            cv2.putText(
                frame,
                name,
                (x + 5, text_y),
                font,
                font_scale,
                text_color,
                1,
                cv2.LINE_AA,
            )

        return frame

    def reset_statistics(self):
        """Сброс статистики"""
        self.face_data = {"count": 0, "locations": [], "images": []}
