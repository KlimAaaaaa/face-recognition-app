import tkinter as tk
from tkinter import messagebox, ttk


class MeetDialog:
    """Класс для диалога знакомства"""

    def __init__(self, root, ui_config, app):
        self.root = root
        self.ui_config = ui_config
        self.app = app

    def show(self):
        """Показывает диалог знакомства"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Знакомство с лицом")
        dialog.geometry("600x500")  # Увеличили размер
        dialog.configure(bg=self.ui_config.colors["dark_bg"])
        dialog.resizable(True, True)

        dialog.transient(self.root)
        dialog.grab_set()

        self._create_dialog_content(dialog)

    def _create_dialog_content(self, dialog):
        """Создает содержимое диалога"""
        # Заголовок
        title_frame = tk.Frame(dialog, bg=self.ui_config.colors["dark_bg"])
        title_frame.pack(fill=tk.X, padx=20, pady=20)

        title_label = tk.Label(
            title_frame,
            text="👋 Давайте познакомимся с лицом!",
            font=("Arial", 18, "bold"),
            bg=self.ui_config.colors["dark_bg"],
            fg=self.ui_config.colors["text_primary"],
        )
        title_label.pack()

        # Информация о текущих лицах
        info_frame = tk.Frame(dialog, bg=self.ui_config.colors["card_bg"])
        info_frame.pack(fill=tk.X, padx=20, pady=10)

        # Проверяем есть ли face_manager
        if not hasattr(self.app, "face_manager"):
            error_label = tk.Label(
                info_frame,
                text="⚠️  Менеджер лиц не инициализирован\nЗапустите камеру сначала",
                font=("Arial", 11),
                bg=self.ui_config.colors["card_bg"],
                fg=self.ui_config.colors["warning"],
                justify=tk.LEFT,
            )
            error_label.pack(pady=10)

            close_btn = self.app.create_rounded_button(
                dialog, "Закрыть", dialog.destroy
            )
            close_btn.pack(pady=20)
            return

        # Получаем информацию о неизвестных лицах
        unknown_count = self.app.face_manager.get_unknown_faces_count()

        if unknown_count == 0:
            info_text = "✅ Все лица распознаны!\nЕсли хотите добавить новое лицо, убедитесь что оно видно на камере."
            info_color = self.ui_config.colors["success"]
        else:
            info_text = f"🟡 Обнаружено {unknown_count} неизвестных лиц\nВыберите лицо и введите его имя:"
            info_color = self.ui_config.colors["warning"]

        info_label = tk.Label(
            info_frame,
            text=info_text,
            font=("Arial", 11),
            bg=self.ui_config.colors["card_bg"],
            fg=info_color,
            justify=tk.LEFT,
        )
        info_label.pack(pady=10)

        # Список лиц для выбора
        if unknown_count > 0:
            self._create_faces_list(dialog)

        # Форма ввода
        form_frame = tk.Frame(dialog, bg=self.ui_config.colors["dark_bg"])
        form_frame.pack(fill=tk.X, padx=20, pady=20)

        # Выбор лица (если есть несколько)
        if unknown_count > 1:
            face_label = tk.Label(
                form_frame,
                text="Выберите лицо:",
                font=("Arial", 11),
                bg=self.ui_config.colors["dark_bg"],
                fg=self.ui_config.colors["text_secondary"],
            )
            face_label.pack(anchor=tk.W, pady=(0, 5))

            self.face_var = tk.StringVar()
            faces_list = self.app.face_manager.get_unknown_faces_list()
            face_options = [f"Лицо #{face['id']+1}" for face in faces_list]

            face_combobox = ttk.Combobox(
                form_frame,
                textvariable=self.face_var,
                values=face_options,
                font=("Arial", 11),
                state="readonly",
                width=30,
            )
            face_combobox.pack(fill=tk.X, pady=(0, 10))
            face_combobox.current(0)  # Выбираем первый по умолчанию

        # Поле для имени
        name_label = tk.Label(
            form_frame,
            text="Введите имя для лица:",
            font=("Arial", 11),
            bg=self.ui_config.colors["dark_bg"],
            fg=self.ui_config.colors["text_secondary"],
        )
        name_label.pack(anchor=tk.W, pady=(10, 5))

        self.name_entry = tk.Entry(form_frame, font=("Arial", 12), width=30)
        self.name_entry.pack(fill=tk.X, pady=(0, 10))
        self.name_entry.focus()

        # Кнопки
        button_frame = tk.Frame(dialog, bg=self.ui_config.colors["dark_bg"])
        button_frame.pack(fill=tk.X, padx=20, pady=20)

        # Кнопка сохранить
        save_btn = self.app.create_rounded_button(
            button_frame, "💾 Сохранить лицо", lambda: self._save_face(dialog)
        )
        save_btn.pack(side=tk.LEFT, padx=5)

        # Кнопка отмена
        cancel_btn = self.app.create_rounded_button(
            button_frame, "Отмена", dialog.destroy, style="secondary"
        )
        cancel_btn.pack(side=tk.RIGHT, padx=5)

        # Обработка нажатия Enter
        def on_enter(event):
            self._save_face(dialog)

        self.name_entry.bind("<Return>", on_enter)

    def _create_faces_list(self, dialog):
        """Создает список лиц для выбора"""
        faces_frame = tk.Frame(dialog, bg=self.ui_config.colors["card_bg"])
        faces_frame.pack(fill=tk.X, padx=20, pady=10)

        faces_label = tk.Label(
            faces_frame,
            text="Обнаруженные лица:",
            font=("Arial", 11, "bold"),
            bg=self.ui_config.colors["card_bg"],
            fg=self.ui_config.colors["text_primary"],
        )
        faces_label.pack(anchor=tk.W, pady=(0, 5))

        # Получаем список лиц
        faces_list = self.app.face_manager.get_unknown_faces_list()

        for i, face in enumerate(faces_list):
            face_info = f"• Лицо #{face['id']+1} (x:{face['location'][0]}, y:{face['location'][1]})"
            face_label = tk.Label(
                faces_frame,
                text=face_info,
                font=("Arial", 10),
                bg=self.ui_config.colors["card_bg"],
                fg=self.ui_config.colors["text_secondary"],
                justify=tk.LEFT,
            )
            face_label.pack(anchor=tk.W)

    def _save_face(self, dialog):
        """Сохранение лица"""
        name = self.name_entry.get().strip()

        if not name:
            messagebox.showwarning("Внимание", "Пожалуйста, введите имя", parent=dialog)
            return

        # Определяем какое лицо сохранять
        face_id = 0
        if hasattr(self, "face_var"):
            selected = self.face_var.get()
            if selected.startswith("Лицо #"):
                try:
                    face_id = int(selected.split("#")[1]) - 1
                except:
                    face_id = 0

        # Сохраняем лицо
        success = self.app.face_manager.save_unknown_face(face_id, name)

        if success:
            messagebox.showinfo("Успех", f"Лицо сохранено как '{name}'", parent=dialog)
            self.app.add_info(f"💾 Сохранено лицо: {name}")
            dialog.destroy()

            # Обновляем информацию в интерфейсе
            if hasattr(self.app, "add_info"):
                self.app.add_info(f"👤 Теперь лицо распознается как: {name}")
        else:
            messagebox.showerror("Ошибка", "Не удалось сохранить лицо", parent=dialog)
