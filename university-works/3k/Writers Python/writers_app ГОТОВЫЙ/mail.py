import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
from PIL import Image, ImageTk
import os
import shutil
from datetime import datetime
import re
import database
import auth

# ============ ПУТИ И КОНСТАНТЫ ============
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ICON_DIR = os.path.join(BASE_DIR, 'icon')
GENRES = ["рассказ", "роман", "повесть", "комедия"]

# ============ ЗАГРУЗКА ИКОНОК ============
def load_icon(filename, size=(16, 16)):
    """Загружает иконку из папки icon"""
    try:
        path = os.path.join(ICON_DIR, filename)
        if os.path.exists(path):
            img = Image.open(path)
            img = img.resize(size, Image.Resampling.LANCZOS)
            return ImageTk.PhotoImage(img)
    except Exception as e:
        print(f"Ошибка загрузки иконки {filename}: {e}")
    return None

# ============ ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ============
def save_portrait(source_path, writer_id):
    if not source_path:
        return None
    images_dir = os.path.join(BASE_DIR, 'images')
    if not os.path.exists(images_dir):
        os.makedirs(images_dir)
    ext = os.path.splitext(source_path)[1]
    new_filename = f"writer_{writer_id}_{int(datetime.now().timestamp())}{ext}"
    new_path = os.path.join('images', new_filename)
    full_new_path = os.path.join(BASE_DIR, new_path)
    shutil.copy2(source_path, full_new_path)
    return new_path

def validate_years_format(years_str):
    if not years_str:
        return True, ""
    if '-' not in years_str:
        return False, "Формат должен быть: ГГГГ-ГГГГ или ГГГГ-?"
    parts = years_str.split('-')
    if len(parts) != 2:
        return False, "Формат должен быть: ГГГГ-ГГГГ или ГГГГ-?"
    birth_str = parts[0].strip()
    death_str = parts[1].strip()
    if not birth_str or birth_str == '?':
        return False, "Год рождения должен быть указан"
    if not birth_str.isdigit():
        return False, "Год рождения должен содержать только цифры"
    if len(birth_str) != 4:
        return False, "Год должен быть 4-значным (например, 1988)"
    birth_year = int(birth_str)
    if death_str and death_str != '?':
        if not death_str.isdigit():
            return False, "Год смерти должен содержать только цифры или ?"
        if len(death_str) != 4:
            return False, "Год смерти должен быть 4-значным (например, 2005)"
        death_year = int(death_str)
        current_year = datetime.now().year
        if birth_year >= death_year:
            return False, "Год рождения должен быть меньше года смерти"
        if death_year - birth_year > 110:
            return False, "Продолжительность жизни не может превышать 110 лет"
        if death_year > current_year:
            return False, f"Год смерти не может быть в будущем (текущий год: {current_year})"
    return True, ""

def validate_russian_input(char, current_text):
    if char == '':
        return True
    if re.match(r'^[а-яА-ЯёЁ\s-]$', char):
        return True
    return False

def validate_title_input(char, current_text):
    if char == '':
        return True
    if re.match(r'^[а-яА-ЯёЁ0-9\s-]$', char):
        return True
    return False

# ============ ОКНО ДОБАВЛЕНИЯ/РЕДАКТИРОВАНИЯ ПИСАТЕЛЯ ============
class WriterFormWindow:
    def __init__(self, parent, writer_id=None, on_save_callback=None):
        self.parent = parent
        self.writer_id = writer_id
        self.on_save_callback = on_save_callback
        self.portrait_path = None
        self.writer_data = None
        
        # Загрузка иконок
        self.icon_save = load_icon('save.png')
        self.icon_image = load_icon('image.png')
        
        self.window = tk.Toplevel(parent)
        self.window.title("Добавление писателя" if writer_id is None else "Редактирование писателя")
        self.window.geometry("600x650")
        self.window.resizable(False, False)
        
        if writer_id:
            self.load_writer_data()
        self.create_widgets()

    def load_writer_data(self):
        self.writer_data = database.get_writer_by_id(self.writer_id)

    def create_widgets(self):
        tk.Label(self.window, text="ФИО писателя:*").pack(pady=(10, 0))
        vcmd_fio = (self.window.register(validate_russian_input), '%S', '%P')
        self.full_name_entry = tk.Entry(self.window, width=50, validate='key', validatecommand=vcmd_fio)
        self.full_name_entry.pack(pady=5)
        
        tk.Label(self.window, text="Годы жизни (например: 1799-1837 или 1821-?):").pack(pady=(10, 0))
        self.years_entry = tk.Entry(self.window, width=30)
        self.years_entry.pack(pady=5)
        
        tk.Label(self.window, text="Биография:").pack(pady=(10, 0))
        self.biography_text = scrolledtext.ScrolledText(self.window, width=70, height=10)
        self.biography_text.pack(pady=5)
        
        tk.Label(self.window, text="Портрет:").pack(pady=(10, 0))
        frame_portrait = tk.Frame(self.window)
        frame_portrait.pack(pady=5)
        self.portrait_path_var = tk.StringVar()
        self.portrait_path_var.set("Файл не выбран")
        tk.Label(frame_portrait, textvariable=self.portrait_path_var, width=40, relief=tk.SUNKEN).pack(side=tk.LEFT, padx=5)
        tk.Button(frame_portrait, text="Выбрать файл", image=self.icon_image, compound=tk.LEFT, command=self.choose_portrait).pack(side=tk.LEFT, padx=5)
        
        frame_buttons = tk.Frame(self.window)
        frame_buttons.pack(pady=20)
        tk.Button(frame_buttons, text="Сохранить", image=self.icon_save, compound=tk.LEFT, command=self.save_writer, bg="green", fg="white").pack(side=tk.LEFT, padx=10)
        tk.Button(frame_buttons, text="Отмена", command=self.window.destroy).pack(side=tk.LEFT, padx=10)
        
        if hasattr(self, 'writer_data') and self.writer_data:
            self.full_name_entry.insert(0, self.writer_data[1] or "")
            birth = self.writer_data[2] or "?"
            death = self.writer_data[3] or "?"
            if death == "?":
                self.years_entry.insert(0, f"{birth}-?")
            else:
                self.years_entry.insert(0, f"{birth}-{death}")
            self.biography_text.insert(1.0, self.writer_data[4] or "")
            if self.writer_data[5]:
                self.portrait_path_var.set(self.writer_data[5])
                self.portrait_path = self.writer_data[5]

    def choose_portrait(self):
        file_path = filedialog.askopenfilename(
            title="Выберите портрет писателя",
            filetypes=[("Изображения", "*.jpg *.jpeg *.png *.gif")]
        )
        if file_path:
            self.portrait_path = file_path
            self.portrait_path_var.set(os.path.basename(file_path))

    def save_writer(self):
        full_name = self.full_name_entry.get().strip()
        years_str = self.years_entry.get().strip()
        biography = self.biography_text.get(1.0, tk.END).strip()
        
        if not full_name:
            messagebox.showerror("Ошибка", "ФИО писателя обязательно для заполнения")
            return
        
        is_valid, error_message = validate_years_format(years_str)
        if not is_valid:
            messagebox.showerror("Ошибка", error_message)
            return
        
        birth_year_int = None
        death_year_int = None
        if years_str:
            if '-' in years_str:
                parts = years_str.split('-')
                if parts[0] and parts[0] != '?':
                    try:
                        birth_year_int = int(parts[0])
                    except ValueError:
                        messagebox.showerror("Ошибка", "Год рождения должен быть числом")
                        return
                if len(parts) > 1 and parts[1] and parts[1] != '?':
                    try:
                        death_year_int = int(parts[1])
                    except ValueError:
                        messagebox.showerror("Ошибка", "Год смерти должен быть числом")
                        return
            else:
                if years_str != '?':
                    try:
                        birth_year_int = int(years_str)
                    except ValueError:
                        messagebox.showerror("Ошибка", "Годы жизни должны быть в формате: 1799-1837 или 1821-?")
                        return
        
        if self.writer_id is None:
            writer_id = database.add_writer(full_name, birth_year_int, death_year_int, biography, self.portrait_path)
            if self.portrait_path:
                new_path = save_portrait(self.portrait_path, writer_id)
                database.update_writer(writer_id, full_name, birth_year_int, death_year_int, biography, new_path)
            messagebox.showinfo("Успех", "Писатель добавлен")
        else:
            database.update_writer(self.writer_id, full_name, birth_year_int, death_year_int, biography, self.portrait_path)
            messagebox.showinfo("Успех", "Информация обновлена")
        
        self.window.destroy()
        if self.on_save_callback:
            self.on_save_callback()

# ============ ОКНО ДЕТАЛЬНОЙ ИНФОРМАЦИИ О ПИСАТЕЛЕ ============
class WriterDetailWindow:
    def __init__(self, parent, writer_id, is_admin_user):
        self.parent = parent
        self.writer_id = writer_id
        self.is_admin = is_admin_user
        self.books = []
        self.writer = None
        self.photo = None  # ← ВАЖНО: сохраняем ссылку на изображение, потому что изображение постоянно пропадает!!!!!
        
        # Загрузка иконок
        self.icon_edit = load_icon('pencil.png')
        self.icon_delete = load_icon('musor.png')
        self.icon_add = load_icon('plus.png')
        self.icon_books = load_icon('stack-of-books.png')
        
        self.window = tk.Toplevel(parent)
        self.window.title("Информация о писателе")
        self.window.geometry("850x650")
        
        self.load_data()
        self.create_widgets()

    def load_data(self):
        self.writer = database.get_writer_by_id(self.writer_id)
        self.books = database.get_books_by_writer(self.writer_id)

    def create_widgets(self):
        if not self.writer:
            return
        
        top_frame = tk.Frame(self.window)
        top_frame.pack(fill=tk.X, padx=10, pady=10)
        
        left_frame = tk.Frame(top_frame)
        left_frame.pack(side=tk.LEFT, padx=10)
        
        # Загрузка портрета с абсолютным путем
        portrait_full_path = self.writer[5]
        if portrait_full_path:
            portrait_full_path = os.path.join(BASE_DIR, portrait_full_path)
        
        if portrait_full_path and os.path.exists(portrait_full_path):
            try:
                img = Image.open(portrait_full_path)
                img = img.resize((200, 250), Image.Resampling.LANCZOS)
                self.photo = ImageTk.PhotoImage(img)
                
                #сохраняем ссылку чтобы сборщик мусора не удалил
                self.portrait_label = tk.Label(left_frame, image=self.photo)
                self.portrait_label.image = self.photo  # ← Это исправляет проблему с гостем!
                self.portrait_label.pack()
            except Exception as e:
                print(f"Ошибка загрузки портрета: {e}")
                tk.Label(left_frame, text="[Портрет не загружен]", width=30, height=15, relief=tk.SUNKEN).pack()
        else:
            tk.Label(left_frame, text="[Нет портрета]", width=30, height=15, relief=tk.SUNKEN).pack()
        
        right_frame = tk.Frame(top_frame)
        right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)
        
        tk.Label(right_frame, text=self.writer[1], font=("Arial", 16, "bold")).pack(anchor=tk.W)
        years = f"{self.writer[2] or '?'} - {self.writer[3] or '?'}"
        tk.Label(right_frame, text=f"Годы жизни: {years}", font=("Arial", 10)).pack(anchor=tk.W, pady=2)
        
        tk.Label(right_frame, text="Биография:", font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=(10, 0))
        bio_text = tk.Text(right_frame, height=8, wrap=tk.WORD, state=tk.NORMAL)
        bio_text.insert(1.0, self.writer[4] or "Нет информации")
        bio_text.config(state=tk.DISABLED)
        bio_text.pack(fill=tk.BOTH, expand=True, pady=5)
        
        if self.is_admin:
            btn_frame = tk.Frame(right_frame)
            btn_frame.pack(pady=10)
            tk.Button(btn_frame, text="Редактировать", image=self.icon_edit, compound=tk.LEFT, command=self.edit_writer).pack(side=tk.LEFT, padx=5)
            tk.Button(btn_frame, text="Удалить", image=self.icon_delete, compound=tk.LEFT, command=self.delete_writer, bg="red", fg="white").pack(side=tk.LEFT, padx=5)
        
        bottom_frame = tk.Frame(self.window)
        bottom_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        books_header = tk.Frame(bottom_frame)
        books_header.pack(fill=tk.X)
        tk.Label(books_header, text="Произведения:", font=("Arial", 12, "bold"), image=self.icon_books, compound=tk.LEFT).pack(side=tk.LEFT)
        if self.is_admin:
            tk.Button(books_header, text="+ Добавить произведение", image=self.icon_add, compound=tk.LEFT, command=self.add_book, bg="green", fg="white").pack(side=tk.RIGHT)
        
        columns = ("Название", "Год", "Жанр")
        self.books_tree = ttk.Treeview(bottom_frame, columns=columns, show="headings", height=10)
        self.books_tree.heading("Название", text="Название")
        self.books_tree.heading("Год", text="Год")
        self.books_tree.heading("Жанр", text="Жанр")
        self.books_tree.column("Название", width=400)
        self.books_tree.column("Год", width=80)
        self.books_tree.column("Жанр", width=200)
        
        scrollbar = ttk.Scrollbar(bottom_frame, orient=tk.VERTICAL, command=self.books_tree.yview)
        self.books_tree.configure(yscrollcommand=scrollbar.set)
        self.books_tree.pack(fill=tk.BOTH, expand=True, pady=5)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        if self.is_admin:
            book_btn_frame = tk.Frame(bottom_frame)
            book_btn_frame.pack(pady=5)
            tk.Button(book_btn_frame, text="Удалить", image=self.icon_delete, compound=tk.LEFT, command=self.delete_book, bg="red", fg="white").pack(side=tk.LEFT, padx=5)
        
        self.refresh_books_table()

    def refresh_books_table(self):
        for item in self.books_tree.get_children():
            self.books_tree.delete(item)
        self.books = database.get_books_by_writer(self.writer_id)
        for book in self.books:
            self.books_tree.insert("", tk.END, values=(book[1], book[2] or "-", book[3] or "-"), tags=(book[0],))

    def edit_writer(self):
        def refresh():
            self.load_data()
            for widget in self.window.winfo_children():
                widget.destroy()
            self.create_widgets()
        WriterFormWindow(self.window, self.writer_id, refresh)

    def delete_writer(self):
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить писателя и все его произведения?"):
            if self.writer[5]:
                portrait_path = os.path.join(BASE_DIR, self.writer[5])
                if os.path.exists(portrait_path):
                    try:
                        os.remove(portrait_path)
                    except:
                        pass
            database.delete_writer(self.writer_id)
            messagebox.showinfo("Успех", "Писатель удален")
            self.window.destroy()
            if hasattr(self.parent, 'refresh_list'):
                self.parent.refresh_list()

    def add_book(self):
        BookFormWindow(self.window, self.writer_id, self.refresh_books_table, self.writer)

    def delete_book(self):
        selected = self.books_tree.selection()
        if not selected:
            messagebox.showerror("Ошибка", "Выберите произведение")
            return
        if messagebox.askyesno("Подтверждение", "Удалить произведение?"):
            book_id = self.books_tree.item(selected[0], "tags")[0]
            database.delete_book(book_id)
            messagebox.showinfo("Успех", "Произведение удалено")
            self.refresh_books_table()

# ============ ОКНО ДОБАВЛЕНИЯ/РЕДАКТИРОВАНИЯ ПРОИЗВЕДЕНИЯ ============
class BookFormWindow:
    def __init__(self, parent, writer_id, on_save_callback, writer_data, book_id=None):
        self.parent = parent
        self.writer_id = writer_id
        self.writer_data = writer_data
        self.book_id = book_id
        self.on_save_callback = on_save_callback
        self.book_data = None
        
        # Загрузка иконки
        self.icon_save = load_icon('save.png')
        
        self.window = tk.Toplevel(parent)
        self.window.title("Добавление произведения" if book_id is None else "Редактирование произведения")
        self.window.geometry("450x400")
        self.window.resizable(False, False)
        
        if book_id:
            self.load_book_data()
        self.create_widgets()

    def load_book_data(self):
        books = database.get_books_by_writer(self.writer_id)
        for book in books:
            if book[0] == self.book_id:
                self.book_data = book
                return

    def create_widgets(self):
        tk.Label(self.window, text="Название произведения:*").pack(pady=(20, 0))
        vcmd_title = (self.window.register(validate_title_input), '%S', '%P')
        self.title_entry = tk.Entry(self.window, width=50, validate='key', validatecommand=vcmd_title)
        self.title_entry.pack(pady=5)
        
        tk.Label(self.window, text="Год написания (только цифры):").pack(pady=(10, 0))
        vcmd_year = (self.window.register(lambda c, t: c.isdigit() or c == ''), '%S', '%P')
        self.year_entry = tk.Entry(self.window, width=20, validate='key', validatecommand=vcmd_year)
        self.year_entry.pack(pady=5)
        
        tk.Label(self.window, text="Жанр:").pack(pady=(10, 0))
        self.genre_combobox = ttk.Combobox(self.window, values=GENRES, width=30, state="readonly")
        self.genre_combobox.pack(pady=5)
        
        frame_buttons = tk.Frame(self.window)
        frame_buttons.pack(pady=20)
        tk.Button(frame_buttons, text="Сохранить", image=self.icon_save, compound=tk.LEFT, command=self.save_book, bg="green", fg="white").pack(side=tk.LEFT, padx=10)
        tk.Button(frame_buttons, text="Отмена", command=self.window.destroy).pack(side=tk.LEFT, padx=10)
        
        if self.book_data:
            self.title_entry.insert(0, self.book_data[1] or "")
            if self.book_data[2]:
                self.year_entry.insert(0, str(self.book_data[2]))
            if self.book_data[3]:
                self.genre_combobox.set(self.book_data[3])

    def save_book(self):
        title = self.title_entry.get().strip()
        year = self.year_entry.get().strip()
        genre = self.genre_combobox.get().strip()
        
        if not title:
            messagebox.showerror("Ошибка", "Название произведения обязательно")
            return
        
        if not genre:
            messagebox.showerror("Ошибка", "Жанр обязателен для выбора")
            return
        
        year_int = None
        if year:
            try:
                year_int = int(year)
                if year_int < -3000 or year_int > 2030:
                    messagebox.showerror("Ошибка", "Год должен быть от -3000 до 2026")
                    return
            except ValueError:
                messagebox.showerror("Ошибка", "Год должен быть числом")
                return
        
        if self.writer_data:
            birth_year = self.writer_data[2]
            death_year = self.writer_data[3]
            
            if year_int:
                if birth_year and year_int < birth_year:
                    messagebox.showerror("Ошибка", f"Год произведения ({year_int}) не может быть раньше года рождения писателя ({birth_year})")
                    return
                
                if death_year and year_int > death_year:
                    messagebox.showerror("Ошибка", f"Год произведения ({year_int}) не может быть позже года смерти писателя ({death_year})")
                    return
        
        if self.book_id is None:
            database.add_book(self.writer_id, title, year_int, genre)
            messagebox.showinfo("Успех", "Произведение добавлено")
        else:
            database.update_book(self.book_id, title, year_int, genre)
            messagebox.showinfo("Успех", "Произведение обновлено")
        
        self.window.destroy()
        if self.on_save_callback:
            self.on_save_callback()

# ============ ОКНО СМЕНЫ ПАРОЛЯ ============
class ChangePasswordWindow:
    def __init__(self, parent, username):
        self.parent = parent
        self.username = username
        
        # Загрузка иконки
        self.icon_key = load_icon('key-chain.png')
        
        self.window = tk.Toplevel(parent)
        self.window.title("Смена пароля")
        self.window.geometry("400x320")
        self.window.resizable(False, False)
        
        self.create_widgets()

    def create_widgets(self):
        tk.Label(self.window, text="Старый пароль:").pack(pady=(20, 0))
        self.old_password_entry = tk.Entry(self.window, width=30)
        self.old_password_entry.pack(pady=5)
        
        tk.Label(self.window, text="Кодовое слово:").pack(pady=(10, 0))
        self.secret_entry = tk.Entry(self.window, width=30)
        self.secret_entry.pack(pady=5)
        
        tk.Label(self.window, text="Новый пароль (мин. 6 символов):").pack(pady=(10, 0))
        self.new_password_entry = tk.Entry(self.window, width=30)
        self.new_password_entry.pack(pady=5)
        
        frame_buttons = tk.Frame(self.window)
        frame_buttons.pack(pady=20)
        tk.Button(frame_buttons, text="Сменить пароль", image=self.icon_key, compound=tk.LEFT, command=self.change_password, bg="orange").pack(side=tk.LEFT, padx=10)
        tk.Button(frame_buttons, text="Отмена", command=self.window.destroy).pack(side=tk.LEFT, padx=10)

    def change_password(self):
        old_password = self.old_password_entry.get()
        secret_word = self.secret_entry.get()
        new_password = self.new_password_entry.get()
        
        success, message = auth.reset_password(self.username, old_password, new_password, secret_word)
        
        if success:
            messagebox.showinfo("Успех", message)
            self.window.destroy()
        else:
            messagebox.showerror("Ошибка", message)

# ============ ОКНО "О ПРОГРАММЕ" ============
class AboutWindow:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("О программе")
        self.window.geometry("450x400")
        self.window.resizable(False, False)
        
        # Загрузка иконки
        self.icon_info = load_icon('information.png', size=(48, 48))
        
        self.create_widgets()

    def create_widgets(self):
        if self.icon_info:
            tk.Label(self.window, image=self.icon_info).pack(pady=20)
        
        text = """
Информационная система «Писатели»
Версия 4.0

Разработано в рамках курсовой работы
по дисциплине «Программная инженерия»

--------------------------------------------------

Разработчик: Шовдра Александр Олегович
Группа: 23-ВТ-1
Курс: 3
Год: 2026

--------------------------------------------------

Функции системы:
• Просмотр списка писателей
• Фильтрация по названию и жанру
• Добавление/редактирование/удаление
• Управление произведениями писателей.
• Авторизация и смена пароля.
        """
        
        tk.Label(self.window, text=text, justify=tk.LEFT, font=("Courier", 10)).pack(pady=20)
        tk.Button(self.window, text="Закрыть", command=self.window.destroy).pack(pady=10)

# ============ ГЛАВНОЕ ОКНО ============
class MainWindow:
    def __init__(self, parent, username, is_admin_user, return_to_login_callback):
        self.parent = parent
        self.username = username
        self.is_admin = is_admin_user
        self.return_to_login_callback = return_to_login_callback
        self.current_filter_title = ""
        self.current_filter_genre = ""
        
        # Загрузка иконок
        self.icon_eye = load_icon('eye.png')
        self.icon_add = load_icon('plus.png')
        self.icon_key = load_icon('key-chain.png')
        self.icon_back = load_icon('back-arrow.png')
        
        self.window = tk.Toplevel(parent)
        self.window.title("Информационная система «Писатели»")
        self.window.geometry("850x550")
        
        self.create_widgets()
        self.refresh_list()

    def create_widgets(self):
        filter_frame = tk.LabelFrame(self.window, text="Фильтрация по произведениям", padx=5, pady=5)
        filter_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(filter_frame, text="Название произведения:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.title_filter_entry = tk.Entry(filter_frame, width=30)
        self.title_filter_entry.grid(row=0, column=1, padx=5, pady=5)
        self.title_filter_entry.bind('<KeyRelease>', lambda e: self.apply_filters())
        
        tk.Label(filter_frame, text="Жанр:").grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)
        self.genre_filter_combobox = ttk.Combobox(filter_frame, values=[""] + GENRES, width=20, state="readonly")
        self.genre_filter_combobox.grid(row=0, column=3, padx=5, pady=5)
        self.genre_filter_combobox.bind('<<ComboboxSelected>>', lambda e: self.apply_filters())
        
        main_frame = tk.Frame(self.window)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        columns = ("ФИО", "Годы жизни")
        self.writers_tree = ttk.Treeview(main_frame, columns=columns, show="headings", height=15)
        self.writers_tree.heading("ФИО", text="Писатель")
        self.writers_tree.heading("Годы жизни", text="Годы жизни")
        self.writers_tree.column("ФИО", width=450)
        self.writers_tree.column("Годы жизни", width=200)
        
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.writers_tree.yview)
        self.writers_tree.configure(yscrollcommand=scrollbar.set)
        self.writers_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.writers_tree.bind('<Double-Button-1>', self.show_writer_detail)
        
        button_frame = tk.Frame(self.window)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Button(button_frame, text="Подробнее", image=self.icon_eye, compound=tk.LEFT, command=self.show_writer_detail).pack(side=tk.LEFT, padx=5)
        
        if self.is_admin:
            tk.Button(button_frame, text="Добавить писателя", image=self.icon_add, compound=tk.LEFT, command=self.add_writer, bg="green", fg="white").pack(side=tk.LEFT, padx=5)
            tk.Button(button_frame, text="Сменить пароль", image=self.icon_key, compound=tk.LEFT, command=self.change_password, bg="orange").pack(side=tk.LEFT, padx=5)
        
        tk.Button(button_frame, text="Назад", image=self.icon_back, compound=tk.LEFT, command=self.go_back, bg="gray", fg="white").pack(side=tk.RIGHT, padx=5)

    def apply_filters(self):
        self.current_filter_title = self.title_filter_entry.get().strip()
        self.current_filter_genre = self.genre_filter_combobox.get().strip()
        self.refresh_list()

    def refresh_list(self):
        for item in self.writers_tree.get_children():
            self.writers_tree.delete(item)
        
        if self.current_filter_title or self.current_filter_genre:
            writers = database.search_writers_by_filters(self.current_filter_title, self.current_filter_genre)
        else:
            writers = database.get_all_writers()
        
        for writer in writers:
            years = f"{writer[2] or '?'} - {writer[3] or '?'}"
            self.writers_tree.insert("", tk.END, values=(writer[1], years), tags=(writer[0],))

    def show_writer_detail(self, event=None):
        selected = self.writers_tree.selection()
        if not selected:
            messagebox.showerror("Ошибка", "Выберите писателя")
            return
        writer_id = self.writers_tree.item(selected[0], "tags")[0]
        WriterDetailWindow(self.window, writer_id, self.is_admin)

    def add_writer(self):
        WriterFormWindow(self.window, None, self.refresh_list)

    def change_password(self):
        ChangePasswordWindow(self.window, self.username)

    def go_back(self):
        self.window.destroy()
        self.parent.deiconify()
        self.return_to_login_callback()

# ============ГЛАВНОЕ МЕНЮ============
class LoginWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Вход в систему")
        self.root.geometry("400x350")
        self.root.resizable(False, False)
        
        self.create_widgets()
        database.init_db()

    def create_widgets(self):
        tk.Label(self.root, text="Информационная система «Писатели»", font=("Arial", 14, "bold")).pack(pady=20)
        
        tk.Button(self.root, text="Войти как Администратор", command=self.login_admin, 
                  bg="blue", fg="white", width=30, height=2).pack(pady=10)
        
        tk.Button(self.root, text="Войти как Гость", command=self.login_guest, 
                  bg="green", fg="white", width=30, height=2).pack(pady=10)
        
        tk.Button(self.root, text="Информация о создателе", command=self.show_about, 
                  bg="gray", fg="white", width=30, height=2).pack(pady=10)

    def login_admin(self):
        self.admin_password_window = tk.Toplevel(self.root)
        self.admin_password_window.title("Вход для администратора")
        self.admin_password_window.geometry("300x150")
        self.admin_password_window.resizable(False, False)
        
        tk.Label(self.admin_password_window, text="Введите пароль:").pack(pady=10)
        self.admin_password_entry = tk.Entry(self.admin_password_window, width=30)
        self.admin_password_entry.pack(pady=5)
        
        tk.Button(self.admin_password_window, text="Вход", command=self.check_admin_password).pack(pady=10)
        self.admin_password_entry.bind('<Return>', lambda e: self.check_admin_password())

    def check_admin_password(self):
        password = self.admin_password_entry.get()
        success, message, days_remaining = auth.authenticate("admin", password)
        
        if success:
            if days_remaining <= 5 and days_remaining > 0:
                messagebox.showwarning("Внимание", message)
            self.admin_password_window.destroy()
            self.root.withdraw()
            MainWindow(self.root, "admin", True, self.show_login)
        else:
            messagebox.showerror("Ошибка", message)

    def login_guest(self):
        self.root.withdraw()
        MainWindow(self.root, "guest", False, self.show_login)

    def show_about(self):
        AboutWindow(self.root)

    def show_login(self):
        self.root.deiconify()

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = LoginWindow()
    app.run()
