"""
Диалоговое окно для добавления/редактирования информации о лице
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Callable


class FaceInfoDialog:
    """Диалоговое окно для ввода информации о лице"""

    def __init__(
        self,
        parent,
        ui_config,
        face_image=None,
        existing_name: str = "",
        existing_info: str = "",
    ):
        """
        Args:
            parent: Родительское окно
            ui_config: Конфигурация UI
            face_image: Изображение лица (опционально)
            existing_name: Существующее имя (для редактирования)
            existing_info: Существующая информация
        """
        self.parent = parent
        self.ui_config = ui_config
        self.face_image = face_image
        self.result = None

        # Создаем диалоговое окно
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Информация о лице")
        self.dialog.geometry("500x600")
        self.dialog.configure(bg=self.ui_config.colors["dark_bg"])
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()

        # Центрируем окно
        self.dialog.geometry(
            "+%d+%d" % (parent.winfo_rootx() + 50, parent.winfo_rooty() + 50)
        )

        # Переменные для хранения введенных данных
        self.name_var = tk.StringVar(value=existing_name)
        self.info_var = tk.StringVar(value=existing_info)

        # Создаем интерфейс
        self.create_widgets()

    def create_widgets(self):
        """Создание виджетов диалогового окна"""
        # Основной фрейм
        main_frame = tk.Frame(
            self.dialog, bg=self.ui_config.colors["dark_bg"], padx=20, pady=20
        )
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Заголовок
        title_label = tk.Label(
            main_frame,
            text="Информация о лице",
            font=("Arial", 18, "bold"),
            bg=self.ui_config.colors["dark_bg"],
            fg=self.ui_config.colors["text_primary"],
        )
        title_label.pack(pady=(0, 20))

        # Изображение лица (если есть)
        if self.face_image is not None:
            from PIL import Image, ImageTk
            import cv2

            try:
                # Конвертируем изображение для Tkinter
                rgb_image = cv2.cvtColor(self.face_image, cv2.COLOR_BGR2RGB)
                pil_image = Image.fromarray(rgb_image)
                pil_image = pil_image.resize((150, 150), Image.Resampling.LANCZOS)
                tk_image = ImageTk.PhotoImage(pil_image)

                image_label = tk.Label(
                    main_frame,
                    image=tk_image,
                    bg=self.ui_config.colors["card_bg"],
                    relief="solid",
                    borderwidth=1,
                )
                image_label.image = tk_image  # Сохраняем ссылку
                image_label.pack(pady=(0, 20))
            except Exception as e:
                print(f"❌ Ошибка отображения изображения: {e}")

        # Поле для имени
        name_frame = tk.Frame(main_frame, bg=self.ui_config.colors["dark_bg"])
        name_frame.pack(fill=tk.X, pady=(0, 15))

        tk.Label(
            name_frame,
            text="Имя:",
            font=("Arial", 11),
            bg=self.ui_config.colors["dark_bg"],
            fg=self.ui_config.colors["text_primary"],
        ).pack(anchor=tk.W)

        name_entry = tk.Entry(
            name_frame,
            textvariable=self.name_var,
            font=("Arial", 12),
            bg="white",
            fg=self.ui_config.colors["text_primary"],
            relief="solid",
            borderwidth=1,
        )
        name_entry.pack(fill=tk.X, pady=(5, 0))
        name_entry.focus_set()

        # Поле для информации
        info_frame = tk.Frame(main_frame, bg=self.ui_config.colors["dark_bg"])
        info_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))

        tk.Label(
            info_frame,
            text="Информация:",
            font=("Arial", 11),
            bg=self.ui_config.colors["dark_bg"],
            fg=self.ui_config.colors["text_primary"],
        ).pack(anchor=tk.W)

        info_text = tk.Text(
            info_frame,
            height=8,
            font=("Arial", 11),
            bg="white",
            fg=self.ui_config.colors["text_primary"],
            relief="solid",
            borderwidth=1,
            wrap="word",
        )
        info_text.pack(fill=tk.BOTH, expand=True, pady=(5, 0))

        # Вставляем существующую информацию
        info_text.insert("1.0", self.info_var.get())

        # Сохраняем ссылку на виджет
        self.info_text = info_text

        # Кнопки
        buttons_frame = tk.Frame(main_frame, bg=self.ui_config.colors["dark_bg"])
        buttons_frame.pack(fill=tk.X, pady=(10, 0))

        # Кнопка Отмена
        cancel_btn = tk.Button(
            buttons_frame,
            text="Отмена",
            command=self.on_cancel,
            font=("Arial", 11),
            bg=self.ui_config.colors["card_bg"],
            fg=self.ui_config.colors["text_primary"],
            relief="flat",
            padx=20,
            pady=8,
            cursor="hand2",
        )
        cancel_btn.pack(side=tk.RIGHT, padx=(10, 0))

        # Кнопка Сохранить
        save_btn = tk.Button(
            buttons_frame,
            text="Сохранить",
            command=self.on_save,
            font=("Arial", 11, "bold"),
            bg=self.ui_config.colors["accent"],
            fg="white",
            relief="flat",
            padx=25,
            pady=8,
            cursor="hand2",
        )
        save_btn.pack(side=tk.RIGHT)

        # Обработка клавиш
        self.dialog.bind("<Return>", lambda e: self.on_save())
        self.dialog.bind("<Escape>", lambda e: self.on_cancel())

    def on_save(self):
        """Обработка нажатия кнопки Сохранить"""
        name = self.name_var.get().strip()
        info = self.info_text.get("1.0", tk.END).strip()

        if not name:
            messagebox.showwarning("Внимание", "Пожалуйста, введите имя")
            return

        self.result = {"name": name, "info": info, "face_image": self.face_image}

        self.dialog.destroy()

    def on_cancel(self):
        """Обработка нажатия кнопки Отмена"""
        self.result = None
        self.dialog.destroy()

    def show(self) -> Optional[dict]:
        """
        Показывает диалоговое окно и возвращает результат

        Returns:
            Словарь с информацией о лице или None если отмена
        """
        self.parent.wait_window(self.dialog)
        return self.result
