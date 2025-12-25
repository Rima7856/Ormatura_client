<div align="center">

# 🌟 Вас приветствет клиент Ormatura. Современный мессенджер для россиян
</div>

## 🛠️ Разработка и быстрый старт


```bash
# Создание окружения
python -m venv venv
python3.12 -m venv .venv

# Активация окружения Windows
venv\Scripts\activate  
# Активация окружения Linux
source venv/bin/activate

# Зависимости бота
cd auth/auth_bot # (на линукс лучше поэтапно: cd auth cd auth_bot )
pip install -r requirements/requirements.txt

# Запуск бота (из домашней директории (cd ..)x2 после того шага)
python -m auth.auth_bot.main
# Если не хотим смотреть на работу терминала на Linux - в конце добавляем через пробел & для выхода из терминала - Ctrl+C


# Для отлючения бота надо нажать Ctrl+C
^C

# Если терминал завис,то в другом окне терминала пишем
tasklist | findstr python # Windows
ps aux | grep python # Linux
# п.1

taskkill /PID {здесь номер второго столбца перед Console} /F
# Пример  taskkill /PID 27252 /F
# п.2
# Проверить, закончились процессы (п.1), если нет - п.2
 
taskkill /F /IM python.exe # Windows
pkill python # Linux (x2) !!!
# Все сессии в терминале
```
<div align="center">


**Разработано [Rima7856](https://github.com/Rima7856), [Mathew](https://github.com/matvejg23854-afk)** 👩‍💻

</div>