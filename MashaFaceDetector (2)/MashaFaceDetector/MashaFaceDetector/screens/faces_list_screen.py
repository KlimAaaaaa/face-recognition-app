"""
Экран для просмотра и управления сохраненными лицами
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import List, Dict
from PIL import Image, ImageTk
import cv2
import os


class FacesListScreen:
    """Экран списка сохраненных лиц"""

    def __init__(self, parent, ui_config, app):
        self.parent = parent
        self.ui_config = ui_config
        self.app = app
        self.frame = None

    def show(self):
        """Показывает экран списка лиц"""
        # Скрываем другие экраны
        self.app.welcome_screen.hide()
        self.app.camera_screen.hide()

        # Создаем основной фрейм
        if self.frame is None:
            self.create_widgets()

        self.frame.pack(fill=tk.BOTH, expand=True)
        self.load_faces_list()

    def hide(self):
        """Скрывает экран"""
        if self.frame:
            self.frame.pack_forget()

    def create_widgets(self):
        """Создание виджетов экрана"""
        self.frame = tk.Frame(
            self.parent, bg=self.ui_config.colors["dark_bg"], padx=30, pady=30
        )

        # Заголовок
        header_frame = tk.Frame(self.frame, bg=self.ui_config.colors["dark_bg"])
        header_frame.pack(fill=tk.X, pady=(0, 20))

        tk.Label(
            header_frame,
            text="📁 База данных лиц",
            font=("Arial", 24, "bold"),
            bg=self.ui_config.colors["dark_bg"],
            fg=self.ui_config.colors["text_primary"],
        ).pack(side=tk.LEFT)

        # # Кнопка Назад
        # back_btn = tk.Button(
        #     header_frame,
        #     text="← Назад",
        #     command=self.app.show_welcome_screen,
        #     font=("Arial", 11),
        #     bg=self.ui_config.colors["card_bg"],
        #     fg=self.ui_config.colors["text_primary"],
        #     relief="flat",
        #     padx=15,
        #     pady=8,
        #     cursor="hand2",
        # )
        # back_btn.pack(side=tk.RIGHT)

        # Панель поиска
        search_frame = tk.Frame(self.frame, bg=self.ui_config.colors["dark_bg"])
        search_frame.pack(fill=tk.X, pady=(0, 20))

        tk.Label(
            search_frame,
            text="Поиск:",
            font=("Arial", 11),
            bg=self.ui_config.colors["dark_bg"],
            fg=self.ui_config.colors["text_primary"],
        ).pack(side=tk.LEFT, padx=(0, 10))

        self.search_var = tk.StringVar()
        search_entry = tk.Entry(
            search_frame,
            textvariable=self.search_var,
            font=("Arial", 11),
            width=40,
            bg="white",
            relief="solid",
            borderwidth=1,
        )
        search_entry.pack(side=tk.LEFT, padx=(0, 10))

        search_btn = tk.Button(
            search_frame,
            text="Найти",
            command=self.search_faces,
            font=("Arial", 11),
            bg=self.ui_config.colors["accent"],
            fg="white",
            relief="flat",
            padx=15,
            pady=5,
            cursor="hand2",
        )
        search_btn.pack(side=tk.LEFT)

        clear_btn = tk.Button(
            search_frame,
            text="Очистить",
            command=self.clear_search,
            font=("Arial", 11),
            bg=self.ui_config.colors["card_bg"],
            fg=self.ui_config.colors["text_primary"],
            relief="flat",
            padx=15,
            pady=5,
            cursor="hand2",
        )
        clear_btn.pack(side=tk.LEFT, padx=(5, 0))

        # Фрейм для списка лиц
        list_frame = tk.Frame(self.frame, bg=self.ui_config.colors["dark_bg"])
        list_frame.pack(fill=tk.BOTH, expand=True)

        # Создаем Treeview для списка лиц
        columns = ("id", "name", "info", "created", "encounters")

        self.tree = ttk.Treeview(
            list_frame,
            columns=columns,
            show="headings",
            height=15,
            style="Custom.Treeview",
        )

        # Настраиваем стиль
        style = ttk.Style()
        style.configure(
            "Custom.Treeview",
            background=self.ui_config.colors["card_bg"],
            fieldbackground=self.ui_config.colors["card_bg"],
            foreground=self.ui_config.colors["text_primary"],
        )

        style.configure(
            "Custom.Treeview.Heading",
            background=self.ui_config.colors["accent"],
            foreground="white",
            font=("Arial", 11, "bold"),
        )

        # Настраиваем колонки
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Имя")
        self.tree.heading("info", text="Информация")
        self.tree.heading("created", text="Дата создания")
        self.tree.heading("encounters", text="Встреч")

        self.tree.column("id", width=50, anchor=tk.CENTER)
        self.tree.column("name", width=150)
        self.tree.column("info", width=250)
        self.tree.column("created", width=120)
        self.tree.column("encounters", width=80, anchor=tk.CENTER)

        # Добавляем скроллбар
        scrollbar = ttk.Scrollbar(
            list_frame, orient=tk.VERTICAL, command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Кнопки управления
        buttons_frame = tk.Frame(self.frame, bg=self.ui_config.colors["dark_bg"])
        buttons_frame.pack(fill=tk.X, pady=(20, 0))

        # Кнопка Просмотр
        view_btn = tk.Button(
            buttons_frame,
            text="👁️ Просмотр",
            command=self.view_face,
            font=("Arial", 11),
            bg=self.ui_config.colors["accent"],
            fg="white",
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2",
        )
        view_btn.pack(side=tk.LEFT, padx=(0, 10))

        # Кнопка Редактировать
        edit_btn = tk.Button(
            buttons_frame,
            text="✏️ Редактировать",
            command=self.edit_face,
            font=("Arial", 11),
            bg=self.ui_config.colors["accent"],
            fg="white",
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2",
        )
        edit_btn.pack(side=tk.LEFT, padx=(0, 10))

        # Кнопка Удалить
        delete_btn = tk.Button(
            buttons_frame,
            text="🗑️ Удалить",
            command=self.delete_face,
            font=("Arial", 11),
            bg=self.ui_config.colors["warning"],
            fg="white",
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2",
        )
        delete_btn.pack(side=tk.LEFT, padx=(0, 10))

        # Кнопка Обновить
        refresh_btn = tk.Button(
            buttons_frame,
            text="🔄 Обновить",
            command=self.load_faces_list,
            font=("Arial", 11),
            bg=self.ui_config.colors["card_bg"],
            fg=self.ui_config.colors["text_primary"],
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2",
        )
        refresh_btn.pack(side=tk.RIGHT)

    def load_faces_list(self, faces_list: List[Dict] = None):
        """Загрузка списка лиц в Treeview"""
        # Очищаем текущий список
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Получаем список лиц
        if faces_list is None:
            faces_list = self.app.face_manager.get_face_list()

        # Добавляем лица в список
        for face in faces_list:
            # Форматируем дату
            created_at = face.get("created_at", "")
            if created_at:
                try:
                    from datetime import datetime

                    dt = datetime.fromisoformat(created_at)
                    created_at = dt.strftime("%d.%m.%Y %H:%M")
                except:
                    pass

            self.tree.insert(
                "",
                tk.END,
                values=(
                    face.get("id", ""),
                    face.get("name", ""),
                    (
                        face.get("info", "")[:50] + "..."
                        if len(face.get("info", "")) > 50
                        else face.get("info", "")
                    ),
                    created_at,
                    face.get("encounter_count", 0),
                ),
            )

        # Обновляем заголовок
        count = len(faces_list)
        self.frame.winfo_children()[0].winfo_children()[0].config(
            text=f"📁 База данных лиц ({count} записей)"
        )

    def search_faces(self):
        """Поиск лиц по запросу"""
        query = self.search_var.get().strip()

        if not query:
            self.load_faces_list()
            return

        # Выполняем поиск
        results = self.app.face_manager.face_db.search_faces(query)
        self.load_faces_list(results)

    def clear_search(self):
        """Очистка поиска"""
        self.search_var.set("")
        self.load_faces_list()

    def get_selected_face_id(self) -> str:
        """Получение ID выбранного лица"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo("Информация", "Выберите лицо из списка")
            return None

        item = self.tree.item(selection[0])
        return item["values"][0]  # ID

    def view_face(self):
        """Просмотр информации о выбранном лице"""
        face_id = self.get_selected_face_id()
        if not face_id:
            return

        face_info = self.app.face_manager.face_db.get_face_info(face_id)
        if not face_info:
            messagebox.showerror("Ошибка", "Информация о лице не найдена")
            return

        # Создаем окно просмотра
        view_window = tk.Toplevel(self.parent)
        view_window.title(f"Просмотр: {face_info['name']}")
        view_window.geometry("600x500")
        view_window.configure(bg=self.ui_config.colors["dark_bg"])
        view_window.resizable(False, False)

        # Центрируем окно
        view_window.geometry(
            "+%d+%d"
            % (self.parent.winfo_rootx() + 100, self.parent.winfo_rooty() + 100)
        )

        # Основной фрейм
        main_frame = tk.Frame(
            view_window, bg=self.ui_config.colors["dark_bg"], padx=20, pady=20
        )
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Заголовок
        tk.Label(
            main_frame,
            text=face_info["name"],
            font=("Arial", 20, "bold"),
            bg=self.ui_config.colors["dark_bg"],
            fg=self.ui_config.colors["text_primary"],
        ).pack(pady=(0, 20))

        # Изображение лица (если есть)
        if face_info.get("image_path") and os.path.exists(face_info["image_path"]):
            try:
                # Загружаем и отображаем изображение
                face_image = cv2.imread(face_info["image_path"])
                if face_image is not None:
                    rgb_image = cv2.cvtColor(face_image, cv2.COLOR_BGR2RGB)
                    pil_image = Image.fromarray(rgb_image)

                    # Масштабируем изображение
                    max_size = 300
                    pil_image.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)

                    tk_image = ImageTk.PhotoImage(pil_image)

                    image_label = tk.Label(
                        main_frame,
                        image=tk_image,
                        bg=self.ui_config.colors["card_bg"],
                        relief="solid",
                        borderwidth=1,
                    )
                    image_label.image = tk_image
                    image_label.pack(pady=(0, 20))
            except Exception as e:
                print(f"❌ Ошибка загрузки изображения: {e}")

        # Информация о лице
        info_frame = tk.Frame(main_frame, bg=self.ui_config.colors["dark_bg"])
        info_frame.pack(fill=tk.X, pady=(0, 20))

        # ID
        tk.Label(
            info_frame,
            text=f"ID: {face_info['id']}",
            font=("Arial", 11),
            bg=self.ui_config.colors["dark_bg"],
            fg=self.ui_config.colors["text_secondary"],
        ).pack(anchor=tk.W)

        # Информация
        if face_info.get("info"):
            tk.Label(
                info_frame,
                text="Информация:",
                font=("Arial", 11, "bold"),
                bg=self.ui_config.colors["dark_bg"],
                fg=self.ui_config.colors["text_primary"],
            ).pack(anchor=tk.W, pady=(10, 5))

            info_text = tk.Text(
                info_frame,
                height=5,
                width=50,
                font=("Arial", 11),
                bg=self.ui_config.colors["card_bg"],
                fg=self.ui_config.colors["text_primary"],
                relief="solid",
                borderwidth=1,
                wrap="word",
            )
            info_text.pack(fill=tk.X, pady=(0, 5))
            info_text.insert("1.0", face_info["info"])
            info_text.config(state=tk.DISABLED)

        # Статистика
        stats_frame = tk.Frame(main_frame, bg=self.ui_config.colors["dark_bg"])
        stats_frame.pack(fill=tk.X)

        tk.Label(
            stats_frame,
            text=f"Создано: {face_info.get('created_at', '')}",
            font=("Arial", 10),
            bg=self.ui_config.colors["dark_bg"],
            fg=self.ui_config.colors["text_secondary"],
        ).pack(anchor=tk.W)

        tk.Label(
            stats_frame,
            text=f"Последняя встреча: {face_info.get('last_seen', '')}",
            font=("Arial", 10),
            bg=self.ui_config.colors["dark_bg"],
            fg=self.ui_config.colors["text_secondary"],
        ).pack(anchor=tk.W, pady=(5, 0))

        tk.Label(
            stats_frame,
            text=f"Количество встреч: {face_info.get('encounter_count', 0)}",
            font=("Arial", 10, "bold"),
            bg=self.ui_config.colors["dark_bg"],
            fg=self.ui_config.colors["accent"],
        ).pack(anchor=tk.W, pady=(5, 0))

        # Кнопка Закрыть
        close_btn = tk.Button(
            main_frame,
            text="Закрыть",
            command=view_window.destroy,
            font=("Arial", 11),
            bg=self.ui_config.colors["accent"],
            fg="white",
            relief="flat",
            padx=30,
            pady=10,
            cursor="hand2",
        )
        close_btn.pack(pady=(20, 0))

    def edit_face(self):
        """Редактирование выбранного лица"""
        face_id = self.get_selected_face_id()
        if face_id:
            self.app.face_manager.edit_face_info(face_id)
            self.load_faces_list()

    def delete_face(self):
        """Удаление выбранного лица"""
        face_id = self.get_selected_face_id()
        if face_id:
            self.app.face_manager.delete_face(face_id)
            self.load_faces_list()

    def hide(self):
        """Скрывает экран"""
        if self.frame:
            self.frame.pack_forget()
