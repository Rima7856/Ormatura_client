<div align="center">

# 🌟 Вас приветствет клиент Ormatura. Современный мессенджер для россиян

### Перед началом обязательно заполните файл .env в корне проекта!
</div>

## 🛠️ Быстрый старт (локально!!!)

```bash
# Создание образа
docker build -t ormatura_client_image .

# Запуск контейнера на Linux 
docker run -d \
  --name ormatura_client_bot \
  --network host \
  -v "$PWD/DATABASE_TG_BOT:/app/DATABASE_TG_BOT" \
  --restart unless-stopped \
  --env-file .env \
  ormatura_client_image


# Остановка контейнера
docker stop ormatura_client_bot 

# Удаление контейнера
docker rm -f ormatura_client_bot

# Удаление образа
docker rmi ormatura_client_image
 
 
# Перезапукс контейнера
docker start ormatura_client_bot

# Запуск контейнера на Windows (где -v - надо прописать путь к БД)
docker run -d `
  --name ormatura_client_bot `
  --network host `
  -p 8000:8000 `
  -v "${PWD}\DATABASE_TG_BOT:/app/DATABASE_TG_BOT" `
  --restart unless-stopped `
  --env-file .env `

  ormatura_client_image
```



## 📊 Компоненты системы

| Компонент | Технологии                              | Назначение                         |
|-----------|-----------------------------------------|------------------------------------|
| **📱 Client** | Kotlin, Android SDK, Aiogram, Python    | Мобильное приложение, Telegram-авторизация |
| **🖥️ Server** | FastAPI                                 | Backend API                        |
| **🗄️ Database** | SQLalchemy: SQLlite(начало), PostgreSQL | Хранение данных                    |

---

<div align="center">


Логи: /src/core/logs/ (all.log, errors.log)


**Разработано [Ogle](https://github.com/Rima7856), [Mathew](https://github.com/matvejg23854-afk)** 👩‍💻

</div>