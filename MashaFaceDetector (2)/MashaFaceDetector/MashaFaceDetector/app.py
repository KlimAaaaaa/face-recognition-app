import tkinter as tk
from tkinter import messagebox
import cv2
from PIL import Image, ImageTk

from face_detector import FaceDetector
from face_manager import FaceManager

from config.ui_config import UIConfig
from screens.welcome_screen import WelcomeScreen
from screens.camera_screen import CameraScreen
from screens.meet_dialog import MeetDialog
from screens.faces_list_screen import FacesListScreen


class FaceRecognitionApp:
    """Главный класс приложения"""

    def __init__(self, root):
        self.root = root
        self.root.title("FaceFlow • AI Recognition")
        self.root.geometry("1000x700")

        self.ui_config = UIConfig()
        self.root.configure(bg=self.ui_config.colors["dark_bg"])
        self.root.resizable(True, True)

        self.is_camera_active = False
        self.camera = None
        self.face_detector = FaceDetector()
        self.last_face_count = 0

        # Менеджер лиц
        self.face_manager = FaceManager(self)

        # Создаем экземпляры классов экранов
        self.welcome_screen = WelcomeScreen(root, self.ui_config, self)
        self.camera_screen = CameraScreen(root, self.ui_config, self)
        self.meet_dialog = MeetDialog(root, self.ui_config, self)
        self.faces_list_screen = FacesListScreen(root, self.ui_config, self)

        # Создаем переменные для кнопок и статуса
        self.start_btn = None
        self.stop_btn = None
        self.status_indicator = None
        self.info_text = None

        self.welcome_screen.show()

    def create_rounded_button(self, parent, text, command, style="primary"):
        """Создает кнопку со скруглёнными углами"""
        if style == "primary":
            bg = self.ui_config.colors["accent"]
            hover_bg = self.ui_config.colors["accent_hover"]
            fg = "#FFFFFF"
        else:
            bg = self.ui_config.colors["card_bg"]
            hover_bg = self.ui_config.colors["border"]
            fg = self.ui_config.colors["text_primary"]

        btn = tk.Button(
            parent,
            text=text,
            command=command,
            font=("Arial", 12, "bold"),
            bg=bg,
            fg=fg,
            border=0,
            padx=30,
            pady=12,
            cursor="hand2",
            relief="flat",
            bd=0,
        )

        def on_enter(e):
            btn["bg"] = hover_bg

        def on_leave(e):
            btn["bg"] = bg

        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)

        return btn

    def show_welcome_screen(self):
        """Показывает стартовый экран"""
        self.camera_screen.hide()
        self.welcome_screen.show()

    def show_camera_screen(self):
        """Показывает экран камеры"""
        self.camera_screen.show()

    def show_meet_dialog(self):
        """Показывает диалог знакомства"""
        self.meet_dialog.show()

    def show_faces_list_screen(self):
        """Показывает экран списка сохраненных лиц"""
        self.faces_list_screen.show()

    def add_info(self, message):
        """Добавляет сообщение в лог"""
        if self.info_text:
            self.info_text.insert(tk.END, message + "\n")
            self.info_text.see(tk.END)

    def start_camera(self):
        """Запускает камеру"""
        try:
            self.camera = cv2.VideoCapture(0)
            if not self.camera.isOpened():
                messagebox.showerror("Ошибка", "Не удалось подключиться к камере!")
                return

            self.is_camera_active = True
            if self.start_btn:
                self.start_btn.config(state=tk.DISABLED)
            if self.stop_btn:
                self.stop_btn.config(state=tk.NORMAL)
            if self.status_indicator:
                self.status_indicator.config(
                    text="● Активен", fg=self.ui_config.colors["success"]
                )

            self.add_info("🎥 Камера запущена")
            self.add_info("👁️ Анализ изображения...")
            self.face_detector.reset_statistics()
            self.last_face_count = 0

            self.update_video()

        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при запуске камеры: {str(e)}")

    def stop_camera(self):
        """Останавливает камеру"""
        self.is_camera_active = False
        if self.camera:
            self.camera.release()

        if self.start_btn:
            self.start_btn.config(state=tk.NORMAL)
        if self.stop_btn:
            self.stop_btn.config(state=tk.DISABLED)
        if self.status_indicator:
            self.status_indicator.config(
                text="● Ожидание", fg=self.ui_config.colors["warning"]
            )

        self.add_info("⏹️ Камера остановлена")

        # Очищаем изображение камеры
        if hasattr(self, "camera_screen") and self.camera_screen.video_label:
            self.camera_screen.video_label.configure(image="")
            self.camera_screen.video_label.config(bg="#1F2937")

    def update_video(self):
        """Обновляет видео с камеры"""
        if self.is_camera_active and self.camera:
            ret, frame = self.camera.read()
            if ret:
                try:
                    # Обнаружение лиц
                    faces = self.face_detector.detect_faces(frame)

                    # Распознавание и рисование лиц с именами
                    if hasattr(self, "face_manager"):
                        frame_with_faces = self.face_manager.recognize_and_draw_faces(
                            frame, faces
                        )
                    else:
                        # Если менеджер лиц не инициализирован, используем обычный метод
                        frame_with_faces = self.face_detector.draw_faces(frame, faces)

                    # Добавление отладочной информации
                    frame_with_info = self.face_detector.add_debug_info(
                        frame_with_faces
                    )

                    # Логируем изменения количества лиц
                    if len(faces) != self.last_face_count:
                        self.add_info(f"🙂 Обнаружено лиц: {len(faces)}")
                        self.last_face_count = len(faces)

                        # Если есть неизвестные лица, предлагаем сохранить их
                        if (
                            hasattr(self, "face_manager")
                            and self.face_manager.current_face_names
                        ):
                            unknown_count = sum(
                                1
                                for name in self.face_manager.current_face_names.values()
                                if name == "Неизвестно"
                            )
                            if unknown_count > 0:
                                self.add_info(
                                    f"❓ Неизвестных лиц: {unknown_count} (нажмите 'S' для сохранения)"
                                )

                    # Отображение кадра
                    rgb_frame = cv2.cvtColor(frame_with_info, cv2.COLOR_BGR2RGB)
                    img = Image.fromarray(rgb_frame)
                    img = img.resize((640, 480), Image.Resampling.LANCZOS)
                    imgtk = ImageTk.PhotoImage(image=img)

                    if (
                        hasattr(self, "camera_screen")
                        and self.camera_screen.video_label
                    ):
                        self.camera_screen.video_label.imgtk = imgtk
                        self.camera_screen.video_label.configure(image=imgtk)

                except Exception as e:
                    print(f"Ошибка при обработке кадра: {e}")
                    self.add_info(f"⚠️ Ошибка обработки: {e}")

            # Планируем следующий вызов
            self.root.after(15, self.update_video)

    def save_unknown_faces(self):
        """Сохранение всех неизвестных лиц"""
        if not self.is_camera_active:
            messagebox.showinfo("Информация", "Сначала запустите камеру")
            return

        if not hasattr(self, "face_detector"):
            messagebox.showinfo("Информация", "Детектор лиц не инициализирован")
            return

        face_data = self.face_detector.get_face_data()

        if face_data["count"] == 0:
            messagebox.showinfo("Информация", "Лица не обнаружены")
            return

        if not hasattr(self, "face_manager"):
            messagebox.showinfo("Информация", "Менеджер лиц не инициализирован")
            return

        saved_count = 0

        for i, face_img in enumerate(face_data["images"]):
            # Проверяем, является ли лицо неизвестным
            if i in self.face_manager.current_face_names:
                if self.face_manager.current_face_names[i] == "Неизвестно":
                    if self.face_manager.save_unknown_face(i, face_img):
                        saved_count += 1

        if saved_count > 0:
            messagebox.showinfo("Успех", f"Сохранено {saved_count} новых лиц")
            # Обновляем отображение
            self.add_info(f"💾 Сохранено {saved_count} лиц")
        else:
            messagebox.showinfo(
                "Информация", "Все лица уже известны или нет лиц для сохранения"
            )
