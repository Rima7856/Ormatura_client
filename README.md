<div align="center">

# 🌟 Вас приветствет клиент Ormatura. Современный мессенджер для россиян
</div>

## 🛠️ Разработка и быстрый старт


```bash
# Создание окружения
python -m venv venv

# Активация окружения
venv\Scripts\activate  

# Зависимости бота
cd auth/auth_bot 
pip install -r requirements.txt

# Запуск бота (из домашней директории (cd ..)x2 после того шага)
python -m auth.auth_bot.main

# Для отлючения бота надо нажать Ctrl+C
^C

# Если терминал завис,то в другом окне терминала пишем
tasklist | findstr python 
# п.1

taskkill /PID {здесь номер второго столбца перед Console} /F
# Пример  taskkill /PID 27252 /F
# п.2
# Проверить, закончились процессы (п.1), если нет - п.2
 
taskkill /F /IM python.exe
# Все сессии в терминале
```
<div align="center">
Ошибки от пользователей: databases/questions_from_id_user



**Разработано [Rima7856](https://github.com/Rima7856), [Mathew](https://github.com/matvejg23854-afk)** 👩‍💻

</div>