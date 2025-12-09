"""
Модуль для управления сохраненными лицами
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import List, Dict, Optional

from face_database import get_face_database
from face_info_dialog import FaceInfoDialog


class FaceManager:
    """Класс для управления лицами в приложении"""

    def __init__(self, app):
        self.app = app
        self.face_db = get_face_database()
        self.current_face_names = {}

    def recognize_and_draw_faces(self, frame, faces):
        """Распознавание лиц и рисование с именами"""
        self.current_face_names = self.app.face_detector.recognize_faces_in_frame(
            frame, self.face_db
        )

        frame_with_faces = self.app.face_detector.draw_faces_with_names(
            frame, faces, self.current_face_names
        )

        return frame_with_faces

    def save_unknown_face(self, face_index: int, face_image):
        """Сохранение неизвестного лица"""
        dialog = FaceInfoDialog(
            self.app.root, self.app.ui_config, face_image=face_image
        )

        result = dialog.show()

        if result:
            name = result["name"]
            info = result["info"]

            face_id = self.face_db.add_face(face_image, name, info)

            messagebox.showinfo("Успех", f"Лицо '{name}' сохранено (ID: {face_id})")

            if face_index in self.current_face_names:
                self.current_face_names[face_index] = name

            return True

        return False

    def get_face_list(self) -> List[Dict]:
        """Получение списка всех сохраненных лиц"""
        return self.face_db.get_all_faces()

    def edit_face_info(self, face_id: str):
        """Редактирование информации о лице"""
        face_info = self.face_db.get_face_info(face_id)
        if not face_info:
            messagebox.showerror("Ошибка", f"Лицо с ID {face_id} не найдено")
            return

        face_image = None
        if face_info.get("image_path"):
            import cv2

            try:
                face_image = cv2.imread(face_info["image_path"])
            except:
                pass

        dialog = FaceInfoDialog(
            self.app.root,
            self.app.ui_config,
            face_image=face_image,
            existing_name=face_info["name"],
            existing_info=face_info.get("info", ""),
        )

        result = dialog.show()

        if result:
            self.face_db.update_face_info(
                face_id, name=result["name"], info=result["info"]
            )

            messagebox.showinfo(
                "Успех", f"Информация о лице '{result['name']}' обновлена"
            )

    def delete_face(self, face_id: str):
        """Удаление лица из базы данных"""
        face_info = self.face_db.get_face_info(face_id)
        if not face_info:
            messagebox.showerror("Ошибка", f"Лицо с ID {face_id} не найдено")
            return

        name = face_info["name"]

        confirm = messagebox.askyesno(
            "Подтверждение", f"Удалить лицо '{name}'?\nЭта операция необратима."
        )

        if confirm:
            self.face_db.delete_face(face_id)
            messagebox.showinfo("Успех", f"Лицо '{name}' удалено")
