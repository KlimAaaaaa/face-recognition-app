import tkinter as tk
from tkinter import messagebox
import cv2
from PIL import Image, ImageTk
import os

from config.ui_config import UIConfig
from screens.welcome_screen import WelcomeScreen
from screens.camera_screen import CameraScreen
from screens.meet_dialog import MeetDialog
from face_detector import FaceDetector
from face_manager import FaceManager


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
        self.last_face_count = 0

        # Инициализация детектора лиц
        self.face_detector = FaceDetector()
        self.face_manager = FaceManager(self)

        # Инициализация переменных для виджетов
        self.start_btn = None
        self.stop_btn = None
        self.status_indicator = None
        self.info_text = None

        # Создаем экземпляры классов экранов
        self.welcome_screen = WelcomeScreen(root, self.ui_config, self)
        self.camera_screen = CameraScreen(root, self.ui_config, self)
        self.meet_dialog = MeetDialog(root, self.ui_config, self)

        self.welcome_screen.show()

    def create_rounded_button(self, parent, text, command, style="primary"):
        """Создает кнопку со скруглёнными углами"""
        if style == "primary":
            bg = self.ui_config.colors["accent"]
            hover_bg = self.ui_config.colors["accent_hover"]
            fg = "#FFFFFF"
        elif style == "danger":  # ← ДОБАВЛЕНО
            bg = "#DC2626"  # красный цвет
            hover_bg = "#B91C1C"  # темно-красный при наведении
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
        self.welcome_screen.show()

    def show_camera_screen(self):
        """Показывает экран камеры"""
        self.camera_screen.show()

    def show_meet_dialog(self):
        """Показывает диалог знакомства"""
        self.meet_dialog.show()

    def add_info(self, message):
        """Добавляет сообщение в лог"""
        if self.info_text:
            self.info_text.insert(tk.END, message + "\n")
            self.info_text.see(tk.END)

    def clear_faces_database(self):
        """Очистка базы всех сохраненных лиц"""
        if not hasattr(self, "face_manager"):
            messagebox.showwarning("Внимание", "Менеджер лиц не инициализирован")
            return

        # Подтверждение действия
        confirm = messagebox.askyesno(
            "Подтверждение",
            "Вы уверены, что хотите удалить ВСЕ сохраненные лица?\n\n"
            "Это действие нельзя отменить.\n"
            "Будут удалены:\n"
            "• Все известные лица из базы\n"
            "• Все сохраненные фотографии\n"
            "• Все данные о распознавании",
        )

        if not confirm:
            return

        try:
            # Вызываем метод очистки в FaceManager
            success = self.face_manager.clear_all_faces()

            if success:
                messagebox.showinfo("Успех", "База лиц успешно очищена!")
                self.add_info("🗑️ База лиц полностью очищена")
                self.add_info("🔄 Все данные и фотографии удалены")

                # Обновляем статус
                if self.status_indicator:
                    self.status_indicator.config(
                        text="● База очищена", fg=self.ui_config.colors["warning"]
                    )

                # Сбрасываем счетчик лиц для перераспознавания
                self.last_face_count = 0
            else:
                messagebox.showerror("Ошибка", "Не удалось очистить базу лиц")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при очистке базы: {str(e)}")
            self.add_info(f"❌ Ошибка очистки базы: {str(e)}")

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

            # Сброс счетчика лиц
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
        """Обновляет видео с камеры с обнаружением лиц"""
        if self.is_camera_active and self.camera:
            ret, frame = self.camera.read()
            if ret:
                try:
                    # 1. Обнаружение лиц
                    faces = self.face_detector.detect_faces(frame)

                    # 2. Распознавание лиц
                    if hasattr(self, "face_manager"):
                        recognized_names = self.face_manager.recognize_and_draw_faces(
                            frame, faces
                        )
                    else:
                        recognized_names = ["Неизвестно"] * len(faces)

                    # 3. Рисуем лица с подписями
                    frame_with_faces = self.face_detector.draw_faces_with_names(
                        frame, faces, recognized_names
                    )

                    # 4. Добавляем отладочную информацию
                    debug_frame = frame_with_faces.copy()
                    cv2.putText(
                        debug_frame,
                        f"Лиц: {len(faces)}",
                        (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 255, 0),
                        2,
                    )

                    # 5. Логируем изменения количества лиц
                    if len(faces) != self.last_face_count:
                        known_count = sum(
                            1 for name in recognized_names if name != "Неизвестно"
                        )
                        unknown_count = len(faces) - known_count

                        self.add_info(
                            f"🙂 Лиц: {len(faces)} (известных: {known_count}, неизвестных: {unknown_count})"
                        )
                        self.last_face_count = len(faces)

                        # Если есть неизвестные лица, предлагаем сохранить их
                        if unknown_count > 0:
                            self.add_info(
                                f"❓ Есть {unknown_count} неизвестных лиц. Нажмите 'Познакомиться' для сохранения."
                            )

                    # 6. Отображаем кадр
                    rgb_frame = cv2.cvtColor(debug_frame, cv2.COLOR_BGR2RGB)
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
                    print(f"Ошибка обработки: {e}")
                    # Показываем кадр без обработки
                    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    img = Image.fromarray(rgb_frame)
                    img = img.resize((640, 480), Image.Resampling.LANCZOS)
                    imgtk = ImageTk.PhotoImage(image=img)

                    if (
                        hasattr(self, "camera_screen")
                        and self.camera_screen.video_label
                    ):
                        self.camera_screen.video_label.imgtk = imgtk
                        self.camera_screen.video_label.configure(image=imgtk)

            # Планируем следующий вызов
            self.root.after(15, self.update_video)
