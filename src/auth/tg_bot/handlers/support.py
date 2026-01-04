from datetime import datetime


def save_suggestion(user_id: int,
                    username: str,
                    user_first_ser_names: str,
                    text: str,
                    filename: str = "DATABASE_TG_BOT/questions_from_id_user"):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(filename, "a", encoding="utf-8") as file:
        file.write(f"[{timestamp}] User @{username} {user_first_ser_names} id({user_id}) ----  {text}\n")
