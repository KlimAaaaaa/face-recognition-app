import tkinter as tk


class WelcomeScreen:
    """Стартовый экран приложения"""

    def __init__(self, parent, ui_config, app):
        self.parent = parent
        self.ui_config = ui_config
        self.app = app
        self.frame = None  # ← ВАЖНО: инициализируем как None

    def show(self):
        """Показывает стартовый экран"""
        # Скрываем другие экраны
        self.app.camera_screen.hide()
        self.app.faces_list_screen.hide()  # если этот экран существует

        # Создаем виджеты если они еще не созданы
        if self.frame is None:
            self.create_widgets()

        self.frame.pack(fill=tk.BOTH, expand=True)

    def hide(self):
        """Скрывает стартовый экран"""
        if self.frame:
            self.frame.pack_forget()

    def create_widgets(self):
        """Создание виджетов стартового экрана"""
        self.frame = tk.Frame(
            self.parent, bg=self.ui_config.colors["dark_bg"], padx=50, pady=50
        )

        # Заголовок
        title_label = tk.Label(
            self.frame,
            text="FaceFlow",
            font=("Arial", 48, "bold"),
            bg=self.ui_config.colors["dark_bg"],
            fg=self.ui_config.colors["text_primary"],
        )
        title_label.pack(pady=(30, 10))

        # Подзаголовок
        subtitle_label = tk.Label(
            self.frame,
            text="AI Face Recognition System",
            font=("Arial", 18),
            bg=self.ui_config.colors["dark_bg"],
            fg=self.ui_config.colors["text_secondary"],
        )
        subtitle_label.pack(pady=(0, 50))

        # Фрейм для кнопок
        buttons_frame = tk.Frame(self.frame, bg=self.ui_config.colors["dark_bg"])
        buttons_frame.pack()

        # Кнопка начала работы
        start_btn = self.app.create_rounded_button(
            buttons_frame,
            "🚀 Начать работу с камерой",
            self.app.show_camera_screen,
            style="primary",
        )
        start_btn.pack(pady=10)

        # Кнопка знакомства
        meet_btn = self.app.create_rounded_button(
            buttons_frame, "👋 Знакомство", self.app.show_meet_dialog, style="secondary"
        )
        meet_btn.pack(pady=10)

        # Кнопка для просмотра базы данных лиц
        faces_db_btn = self.app.create_rounded_button(
            buttons_frame,
            "📁 База данных лиц",
            self.app.show_faces_list_screen,
            style="secondary",
        )
        faces_db_btn.pack(pady=10)

        # Информация
        info_label = tk.Label(
            self.frame,
            text="Для работы требуется веб-камера",
            font=("Arial", 11),
            bg=self.ui_config.colors["dark_bg"],
            fg=self.ui_config.colors["text_secondary"],
        )
        info_label.pack(pady=(50, 0))

    def show(self):
        """Показывает стартовый экран"""
        # Закомментируйте эти строки на время:
        # self.app.camera_screen.hide()
        # self.app.faces_list_screen.hide()

        # Создаем виджеты если они еще не созданы
        if self.frame is None:
            self.create_widgets()

        self.frame.pack(fill=tk.BOTH, expand=True)
