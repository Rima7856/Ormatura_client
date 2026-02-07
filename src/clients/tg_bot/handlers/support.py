from datetime import datetime


def suggestion(user_id: int,
               username: str,
               user_first_ser_names: str,
               text: str):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    text = f"[{timestamp}] User @{username} {user_first_ser_names} id({user_id}) ----  {text}\n"

    return text
