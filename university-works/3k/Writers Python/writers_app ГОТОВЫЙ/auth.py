import hashlib
from datetime import datetime
import database

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password, password_hash):
    return hash_password(password) == password_hash

def get_password_expiry_info(last_change_date_str):
    if not last_change_date_str:
        return 10, False
    last_change = datetime.strptime(last_change_date_str, '%Y-%m-%d')
    days_passed = (datetime.now() - last_change).days
    days_remaining = 10 - days_passed

    if days_remaining <= 0:
        return 0, True
    return days_remaining, False

def authenticate(username, password):
    user = database.get_user_by_username(username)
    if not user:
        return False, "Пользователь не найден", 0

    username_db, password_hash, last_change = user

    if not verify_password(password, password_hash):
        return False, "Неверный пароль", 0

    days_remaining, is_expired = get_password_expiry_info(last_change)

    if is_expired:
        return False, "Срок действия пароля истек. Требуется смена пароля.", 0

    if days_remaining <= 5:
        return True, f"Внимание! Пароль устареет через {days_remaining} дней.", days_remaining

    return True, "Вход выполнен успешно.", days_remaining

def change_password(username, old_password, new_password, confirm_password):
    user = database.get_user_by_username(username)
    if not user:
        return False, "Пользователь не найден"
    
    username_db, password_hash, last_change = user

    if not verify_password(old_password, password_hash):
        return False, "Неверный текущий пароль"

    if len(new_password) < 6:
        return False, "Новый пароль должен содержать не менее 6 символов"

    if new_password != confirm_password:
        return False, "Новый пароль и подтверждение не совпадают"

    new_hash = hash_password(new_password)
    new_date = datetime.now().strftime('%Y-%m-%d')
    database.update_user_password(username, new_hash, new_date)

    return True, "Пароль успешно изменен"

def reset_password(username, old_password, new_password, secret_word):
    if secret_word != "qwerty123":
        return False, "Неверное кодовое слово"
    
    user = database.get_user_by_username(username)
    if not user:
        return False, "Пользователь не найден"

    username_db, password_hash, last_change = user

    if not verify_password(old_password, password_hash):
        return False, "Неверный текущий пароль"

    if len(new_password) < 6:
        return False, "Новый пароль должен содержать не менее 6 символов"

    new_hash = hash_password(new_password)
    new_date = datetime.now().strftime('%Y-%m-%d')
    database.update_user_password(username, new_hash, new_date)

    return True, "Пароль успешно изменен"
