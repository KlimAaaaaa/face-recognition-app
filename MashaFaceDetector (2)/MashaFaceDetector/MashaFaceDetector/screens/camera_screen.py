import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk


class CameraScreen:
    """Экран работы с камерой"""

    def __init__(self, parent, ui_config, app):
        self.parent = parent
        self.ui_config = ui_config
        self.app = app
        self.frame = None
        self.video_label = None

    def show(self):
        """Показывает экран камеры"""
        # Скрываем другие экраны
        self.app.welcome_screen.hide()

        # Создаем виджеты если они еще не созданы
        if self.frame is None:
            self.create_widgets()

        self.frame.pack(fill=tk.BOTH, expand=True)

    def hide(self):
        """Скрывает экран камеры"""
        if self.frame:
            self.frame.pack_forget()

    def create_widgets(self):
        """Создание виджетов экрана камеры"""
        self.frame = tk.Frame(
            self.parent, bg=self.ui_config.colors["dark_bg"], padx=20, pady=20
        )

        # Заголовок
        header_frame = tk.Frame(self.frame, bg=self.ui_config.colors["dark_bg"])
        header_frame.pack(fill=tk.X, pady=(0, 20))

        tk.Label(
            header_frame,
            text="🎥 Распознавание лиц в реальном времени",
            font=("Arial", 24, "bold"),
            bg=self.ui_config.colors["dark_bg"],
            fg=self.ui_config.colors["text_primary"],
        ).pack(side=tk.LEFT)

        # Кнопка Назад
        back_btn = tk.Button(
            header_frame,
            text="← Назад",
            command=self.app.show_welcome_screen,
            font=("Arial", 11),
            bg=self.ui_config.colors["card_bg"],
            fg=self.ui_config.colors["text_primary"],
            relief="flat",
            padx=15,
            pady=8,
            cursor="hand2",
        )
        back_btn.pack(side=tk.RIGHT)

        # Основное содержимое
        content_frame = tk.Frame(self.frame, bg=self.ui_config.colors["dark_bg"])
        content_frame.pack(fill=tk.BOTH, expand=True)

        # Левая панель (видео)
        video_frame = tk.Frame(content_frame, bg=self.ui_config.colors["dark_bg"])
        video_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 20))

        # Заголовок видео
        tk.Label(
            video_frame,
            text="Видео с камеры",
            font=("Arial", 16, "bold"),
            bg=self.ui_config.colors["dark_bg"],
            fg=self.ui_config.colors["text_primary"],
        ).pack(anchor=tk.W, pady=(0, 10))

        # Контейнер для видео
        video_container = tk.Frame(
            video_frame, bg="#1F2937", relief="solid", borderwidth=1
        )
        video_container.pack(fill=tk.BOTH, expand=True)

        # Метка для видео
        self.video_label = tk.Label(
            video_container,
            bg="#1F2937",
            text="Камера не запущена",
            font=("Arial", 14),
            fg=self.ui_config.colors["text_secondary"],
        )
        self.video_label.pack(expand=True)

        # Фрейм для элементов управления - ОПРЕДЕЛЯЕМ ЗДЕСЬ!
        control_frame = tk.Frame(video_frame, bg=self.ui_config.colors["dark_bg"])
        control_frame.pack(fill=tk.X, pady=(20, 0))

        # Кнопка Запуск
        self.app.start_btn = tk.Button(
            control_frame,
            text="▶️ Запустить камеру",
            command=self.app.start_camera,
            font=("Arial", 11),
            bg=self.ui_config.colors["accent"],
            fg="white",
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2",
        )
        self.app.start_btn.pack(side=tk.LEFT, padx=(0, 10))

        # Кнопка Остановка
        self.app.stop_btn = tk.Button(
            control_frame,
            text="⏹️ Остановить камеру",
            command=self.app.stop_camera,
            font=("Arial", 11),
            bg=self.ui_config.colors["warning"],
            fg="white",
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2",
            state=tk.DISABLED,
        )
        self.app.stop_btn.pack(side=tk.LEFT, padx=(0, 10))

        # Кнопка для сохранения лиц
        save_faces_btn = tk.Button(
            control_frame,
            text="💾 Сохранить неизвестные лица (S)",
            command=self.app.save_unknown_faces,
            font=("Arial", 11),
            bg=self.ui_config.colors["accent"],
            fg="white",
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2",
        )
        save_faces_btn.pack(side=tk.LEFT, padx=(0, 10))

        # Правая панель (информация)
        info_frame = tk.Frame(
            content_frame,
            bg=self.ui_config.colors["card_bg"],
            relief="solid",
            borderwidth=1,
            width=300,
        )
        info_frame.pack(side=tk.RIGHT, fill=tk.Y)
        info_frame.pack_propagate(False)

        # Заголовок информации
        tk.Label(
            info_frame,
            text="📊 Информация",
            font=("Arial", 16, "bold"),
            bg=self.ui_config.colors["card_bg"],
            fg=self.ui_config.colors["text_primary"],
            pady=15,
        ).pack(fill=tk.X)

        # Статус
        status_frame = tk.Frame(
            info_frame, bg=self.ui_config.colors["card_bg"], padx=20
        )
        status_frame.pack(fill=tk.X, pady=(0, 20))

        tk.Label(
            status_frame,
            text="Статус камеры:",
            font=("Arial", 11, "bold"),
            bg=self.ui_config.colors["card_bg"],
            fg=self.ui_config.colors["text_primary"],
        ).pack(anchor=tk.W)

        self.app.status_indicator = tk.Label(
            status_frame,
            text="● Ожидание",
            font=("Arial", 11),
            bg=self.ui_config.colors["card_bg"],
            fg=self.ui_config.colors["warning"],
        )
        self.app.status_indicator.pack(anchor=tk.W, pady=(5, 0))

        # Лог
        log_frame = tk.Frame(info_frame, bg=self.ui_config.colors["card_bg"], padx=20)
        log_frame.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            log_frame,
            text="Лог событий:",
            font=("Arial", 11, "bold"),
            bg=self.ui_config.colors["card_bg"],
            fg=self.ui_config.colors["text_primary"],
        ).pack(anchor=tk.W)

        # Текстовое поле для лога
        text_frame = tk.Frame(log_frame, bg=self.ui_config.colors["card_bg"])
        text_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))

        self.app.info_text = tk.Text(
            text_frame,
            height=15,
            font=("Arial", 10),
            bg=self.ui_config.colors["dark_bg"],
            fg=self.ui_config.colors["text_secondary"],
            relief="solid",
            borderwidth=1,
            wrap="word",
        )
        self.app.info_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Скроллбар для текста
        scrollbar = tk.Scrollbar(text_frame, command=self.app.info_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.app.info_text.config(yscrollcommand=scrollbar.set)

        # Обработка горячих клавиш
        self.parent.bind("s", lambda e: self.app.save_unknown_faces())
        self.parent.bind("S", lambda e: self.app.save_unknown_faces())
