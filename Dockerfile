FROM python:3.12.10-slim

WORKDIR /app

COPY auth/auth_bot/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "-m", "auth.auth_bot.main"]

