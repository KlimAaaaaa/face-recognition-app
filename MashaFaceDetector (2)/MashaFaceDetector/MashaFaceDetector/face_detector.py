# сюда пишет Маша
import time
import os
from typing import List, Tuple, Dict, Optional
from datetime import datetime

import cv2
import numpy as np


class FaceDetector:
    """
    Класс для обнаружения лиц на видео с камеры
    """

    def __init__(self, cascade_path: str = None):
        """
        Инициализация детектора лиц

        Args:
            cascade_path: Путь к файлу каскада Хаара.
                         Если None, используется встроенный в OpenCV.
        """
        self.cascade_path = cascade_path
        self.face_cascade = self._load_cascade()

        # Статистика
        self.total_faces_detected = 0
        self.fps = 0
        self.frame_count = 0
        self.start_time = time.time()

        # Параметры для участника 3
        self.face_regions = []  # Список текущих областей лиц
        self.face_images = []  # Список изображений лиц (для передачи участнику 3)

        print("✅ Детектор лиц инициализирован")

    def _load_cascade(self):
        """Загрузка каскада Хаара для обнаружения лиц"""
        # Пробуем разные способы загрузки каскада

        # 1. Пользовательский путь
        if self.cascade_path and os.path.exists(self.cascade_path):
            cascade = cv2.CascadeClassifier(self.cascade_path)
            if not cascade.empty():
                return cascade

        # 2. Попробуем стандартный путь OpenCV (может не работать на Windows с русскими путями)
        try:
            cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
            cascade = cv2.CascadeClassifier(cascade_path)
            if not cascade.empty():
                return cascade
        except:
            pass

        # 3. Альтернативный путь (для Windows)
        try:
            # Путь относительно установки OpenCV
            alt_paths = [
                "C:/opencv/data/haarcascades/haarcascade_frontalface_default.xml",
                "C:/OpenCV/opencv/sources/data/haarcascades/haarcascade_frontalface_default.xml",
                os.path.join(
                    os.path.dirname(cv2.__file__),
                    "data",
                    "haarcascade_frontalface_default.xml",
                ),
            ]

            for path in alt_paths:
                if os.path.exists(path):
                    cascade = cv2.CascadeClassifier(path)
                    if not cascade.empty():
                        print(f"✅ Каскад загружен из: {path}")
                        return cascade
        except:
            pass

        # 4. Используем каскад для профиля, если фронтальный не найден
        try:
            cascade_path = cv2.data.haarcascades + "haarcascade_profileface.xml"
            cascade = cv2.CascadeClassifier(cascade_path)
            if not cascade.empty():
                print("⚠️ Используется профильный каскад вместо фронтального")
                return cascade
        except:
            pass

        # 5. Проверяем текущую директорию
        if os.path.exists("haarcascade_frontalface_default.xml"):
            cascade = cv2.CascadeClassifier("haarcascade_frontalface_default.xml")
            if not cascade.empty():
                return cascade

        # 6. Создаем простой детектор на основе HOG, если каскад не найден
        print("⚠️ Каскад Хаара не найден. Используется альтернативный метод...")
        return self._create_fallback_detector()

    def _create_fallback_detector(self):
        """Создание fallback детектора если каскад не найден"""
        # Используем DNN-based детектор как запасной вариант
        print("📦 Загрузка DNN-детектора лиц...")

        # Попробуем загрузить модель DNN
        try:
            # Используем предобученную модель OpenCV DNN
            modelFile = "res10_300x300_ssd_iter_140000_fp16.caffemodel"
            configFile = "deploy.prototxt"

            # Если файлы существуют
            if os.path.exists(modelFile) and os.path.exists(configFile):
                net = cv2.dnn.readNetFromCaffe(configFile, modelFile)
                print("✅ DNN-детектор загружен")
                return net
            else:
                # Скачиваем или используем альтернативный метод
                print(
                    "⚠️ DNN модель не найдена. Используется простой детектор по цвету кожи"
                )

                class FallbackDetector:
                    def detectMultiScale(self, gray, **kwargs):
                        # Простой детектор на основе цвета кожи
                        hsv = cv2.cvtColor(
                            cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR), cv2.COLOR_BGR2HSV
                        )

                        # Диапазон цвета кожи в HSV
                        lower_skin = np.array([0, 20, 70], dtype=np.uint8)
                        upper_skin = np.array([20, 255, 255], dtype=np.uint8)

                        # Маска кожи
                        mask = cv2.inRange(hsv, lower_skin, upper_skin)

                        # Морфологические операции
                        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))
                        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

                        # Поиск контуров
                        contours, _ = cv2.findContours(
                            mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
                        )

                        faces = []
                        for contour in contours:
                            if cv2.contourArea(contour) > 1000:
                                x, y, w, h = cv2.boundingRect(contour)
                                faces.append([x, y, w, h])

                        return np.array(faces) if faces else np.array([])

                return FallbackDetector()

        except Exception as e:
            print(f"❌ Ошибка при создании fallback детектора: {e}")

            # Минимальный fallback - возвращаем пустые результаты
            class EmptyDetector:
                def detectMultiScale(self, gray, **kwargs):
                    return np.array([])

            return EmptyDetector()

    def detect_faces(self, frame: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """
        Обнаружение лиц на кадре

        Args:
            frame: Входной кадр (BGR)

        Returns:
            Список прямоугольников (x, y, width, height) для каждого лица
        """
        # Конвертируем в оттенки серого
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Улучшаем контраст для лучшего обнаружения
        gray = cv2.equalizeHist(gray)

        # Обнаружение лиц
        try:
            if isinstance(self.face_cascade, cv2.CascadeClassifier):
                # Стандартный каскад Хаара
                faces = self.face_cascade.detectMultiScale(
                    gray,
                    scaleFactor=1.1,  # На сколько уменьшаем изображение
                    minNeighbors=5,  # Минимальное количество соседей
                    minSize=(40, 40),  # Минимальный размер лица
                    flags=cv2.CASCADE_SCALE_IMAGE,
                )
            elif hasattr(self.face_cascade, "detectMultiScale"):
                # Fallback детектор
                faces = self.face_cascade.detectMultiScale(gray)
            else:
                # DNN детектор
                faces = self._detect_faces_dnn(frame)
        except Exception as e:
            print(f"⚠️ Ошибка при обнаружении лиц: {e}")
            faces = np.array([])

        # Сохраняем информацию для участника 3
        self.face_regions = faces.tolist() if len(faces) > 0 else []
        self.face_images = []

        # Извлекаем изображения лиц
        for x, y, w, h in self.face_regions:
            # Добавляем небольшой отступ
            padding = 20
            x1 = max(0, x - padding)
            y1 = max(0, y - padding)
            x2 = min(frame.shape[1], x + w + padding)
            y2 = min(frame.shape[0], y + h + padding)

            face_img = frame[y1:y2, x1:x2]
            if face_img.size > 0:
                self.face_images.append(face_img)

        # Обновляем статистику
        self.total_faces_detected += len(faces)
        self.frame_count += 1

        # Логируем обнаруженные лица
        if len(faces) > 0:
            current_time = datetime.now().strftime("%H:%M:%S")
            print(f"[{current_time}] Обнаружено лиц: {len(faces)}")

        return faces

    def _detect_faces_dnn(self, frame):
        """Обнаружение лиц с помощью DNN"""
        # Этот метод будет использоваться если загружен DNN детектор
        try:
            # Получаем размеры кадра
            (h, w) = frame.shape[:2]

            # Создаем blob из кадра
            blob = cv2.dnn.blobFromImage(
                cv2.resize(frame, (300, 300)), 1.0, (300, 300), (104.0, 177.0, 123.0)
            )

            # Подаем blob в сеть
            self.face_cascade.setInput(blob)
            detections = self.face_cascade.forward()

            faces = []
            confidence_threshold = 0.5

            # Обрабатываем обнаружения
            for i in range(detections.shape[2]):
                confidence = detections[0, 0, i, 2]

                if confidence > confidence_threshold:
                    # Вычисляем координаты ограничивающего прямоугольника
                    box = detections[0, 0, i, 3:7] * np.array([w, h, w, h])
                    (startX, startY, endX, endY) = box.astype("int")

                    # Преобразуем в формат (x, y, width, height)
                    faces.append([startX, startY, endX - startX, endY - startY])

            return np.array(faces)
        except:
            return np.array([])

    # Остальные методы остаются без изменений...
    # [Остальной код остается таким же как в вашем исходном файле]

    def draw_faces(self, frame: np.ndarray, faces: List[Tuple]) -> np.ndarray:
        """
        Рисование прямоугольников вокруг лиц
        [Код метода остается без изменений]
        """
        frame_copy = frame.copy()

        for i, (x, y, w, h) in enumerate(faces):
            # Рисуем зеленый прямоугольник
            color = (0, 255, 0)  # Зеленый (BGR)
            thickness = 2

            cv2.rectangle(frame_copy, (x, y), (x + w, y + h), color, thickness)

            # Добавляем номер лица (для отладки)
            cv2.putText(
                frame_copy,
                f"Face #{i + 1}",
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                color,
                1,
            )

            # Рисуем точку в центре лица
            center_x = x + w // 2
            center_y = y + h // 2
            cv2.circle(frame_copy, (center_x, center_y), 3, (0, 0, 255), -1)

        return frame_copy

    # [Все остальные методы остаются без изменений...]


# Альтернативная функция для ручной загрузки каскада
def download_cascade_file():
    """Скачивание файла каскада Хаара если он не найден"""
    import urllib.request

    print("📥 Попытка скачать файл каскада Хаара...")

    url = "https://raw.githubusercontent.com/opencv/opencv/master/data/haarcascades/haarcascade_frontalface_default.xml"
    filename = "haarcascade_frontalface_default.xml"

    try:
        urllib.request.urlretrieve(url, filename)
        print(f"✅ Файл скачан: {filename}")
        return filename
    except Exception as e:
        print(f"❌ Не удалось скачать файл: {e}")
        return None


# Измененная точка входа для обработки ошибок
if __name__ == "__main__":
    print("=" * 50)
    print("🎭 Модуль обнаружения лиц (Участник 2)")
    print("=" * 50)

    # Пробуем скачать файл каскада если его нет
    cascade_file = "haarcascade_frontalface_default.xml"
    if not os.path.exists(cascade_file):
        print("⚠️ Файл каскада не найден в текущей директории")
        download = input("Хотите скачать файл каскада? (y/n): ")
        if download.lower() == "y":
            download_cascade_file()

    # Пробуем запустить с указанием пути к каскаду
    if os.path.exists(cascade_file):
        print(f"✅ Используется файл каскада: {cascade_file}")
        detector = FaceDetector(cascade_path=cascade_file)
    else:
        print("⚠️ Запуск без указания пути к каскаду...")
        detector = FaceDetector()

    # Запуск с веб-камеры
    run_face_detection()


class FaceDetector:
    def __init__(self, cascade_path: str = None):
        # ... существующий код инициализации ...
        self.total_faces_detected = 0
        self.fps = 0
        self.frame_count = 0
        self.start_time = time.time()
        self.face_regions = []
        self.face_images = []
        # ... остальной код ...

    ########### ДОБАВЬТЕ ЭТОТ МЕТОД:
    def reset_statistics(self):
        """
        Сброс статистики обнаружения лиц
        """
        self.total_faces_detected = 0
        self.frame_count = 0
        self.start_time = time.time()
        self.face_regions = []
        self.face_images = []
        print("📊 Статистика сброшена")

    # ... остальные методы класса ...
