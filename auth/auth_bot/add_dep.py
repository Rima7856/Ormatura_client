# python add_dep.py {name_framework}

import sys
import subprocess
import requests
import re
from pathlib import Path

REQ_FILE = Path("requirements.txt")


def parse_package(pkg: str):
    """
    httpx==0.26.0 -> (httpx, ==0.26.0)
    fastapi -> (fastapi, "")
    """
    match = re.match(r"^([a-zA-Z0-9_.-]+)(.*)$", pkg)
    if not match:
        raise ValueError("Некорректное имя пакета")
    return match.group(1), match.group(2)


def fetch_description(package: str) -> str:
    url = f"https://pypi.org/pypi/{package}/json"
    try:
        r = requests.get(url, timeout=5)
        r.raise_for_status()
        summary = r.json()["info"]["summary"]
        return summary or "no description"
    except Exception:
        return "description not found"


def install_package(pkg: str):
    subprocess.run(
        [sys.executable, "-m", "pip", "install", pkg],
        check=True
    )


def already_in_requirements(pkg_name: str) -> bool:
    if not REQ_FILE.exists():
        return False

    for line in REQ_FILE.read_text().splitlines():
        if line.strip().startswith(pkg_name):
            return True
    return False


def add_to_requirements(pkg: str, description: str):
    with REQ_FILE.open("a", encoding="utf-8") as f:
        f.write(f"\n{pkg}  # {description}\n")


def main():
    if len(sys.argv) != 2:
        print("Использование: python add_dep.py <package>[==version]")
        sys.exit(1)

    pkg = sys.argv[1]
    name, _ = parse_package(pkg)

    print(f"📦 Installing {pkg}...")
    install_package(pkg)

    if already_in_requirements(name):
        print("⚠ Уже есть в requirements.txt")
        return

    desc = fetch_description(name)
    add_to_requirements(pkg, desc)

    print("✅ Добавлено в requirements.txt")


if __name__ == "__main__":
    main()
