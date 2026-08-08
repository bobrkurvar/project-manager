import argparse
import shutil
import sys
import venv
from pathlib import Path


def touch_init(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "__init__.py").touch(exist_ok=True)


def copy_file(src: Path, dst: Path) -> None:
    # Добавлена проверка, на случай если какого-то шаблона пока нет
    if not src.exists():
        print(f"[-] Предупреждение: Шаблон {src.name} не найден, пропускаем.")
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def create_venv(project_dir: Path) -> None:
    venv_dir = project_dir / ".venv"
    print(f"[~] Создание виртуального окружения в {venv_dir.name} (это займет пару секунд)...")

    # Используем встроенный модуль venv.
    # with_pip=True гарантирует, что в окружении сразу будет pip
    venv.create(venv_dir, with_pip=True)
    print("[+] Виртуальное окружение создано.")


def bootstrap_project(project_root: Path) -> None:
    base_dir = Path(__file__).parent
    templates_dir = base_dir / "templates"

    files_map = {
        templates_dir / "generic_repo.py": project_root / "adapters" / "generic_repo.py",
        templates_dir / "dbProvider.py": project_root / "adapters" / "db_provider.py",
        templates_dir / "deps.py": project_root / "adapters" / "deps.py",
        templates_dir / "models.py": project_root / "db" / "models.py",
        templates_dir / "exceptions.py": project_root / "domain" / "exceptions.py",
        templates_dir / "logger.py": project_root / "core" / "logger.py",
        templates_dir / "config.py": project_root / "core" / "config.py",
        templates_dir / "core_init.py": project_root / "core" / "__init__.py",
        templates_dir / ".env": project_root / ".env",
        templates_dir / "gitignore": project_root / ".gitignore",
        templates_dir / "web.py": project_root / "adapters" / "web.py",
    }

    # конфигурация
    api = input("Fastapi приложение(y/n): ").strip().lower()
    bot = input("Бот(y/n): ").strip().lower()
    if api == "y":
        files_map[templates_dir / "main_app.py"] = project_root / "main_app.py"
    if bot == "y":
        files_map[templates_dir / "main_bot.py"] = project_root / "main_bot.py"


    print(f"[~] Генерация структуры проекта в {project_root}...")

    for package_dir in ("adapters", "db", "domain", "core"):
        touch_init(project_root / package_dir)

    for src, dst in files_map.items():
        copy_file(src, dst)

    print("[+] Файлы шаблонов скопированы.")


def main():
    # Настраиваем CLI интерфейс
    parser = argparse.ArgumentParser(description="Утилита для быстрой генерации Python проектов.")
    parser.add_argument("name", nargs="?", help="Имя нового проекта")
    parser.add_argument("path", nargs="?", help="Путь, где создать проект (по умолчанию текущая папка)", default=".")

    args = parser.parse_args()

    # 1. Интерактивный запрос имени, если не передано в аргументах
    project_name = args.name
    if not project_name:
        project_name = input("Введите имя проекта: ").strip()
        if not project_name:
            print("Ошибка: Имя проекта не может быть пустым.")
            sys.exit(1)

    # 2. Интерактивный запрос пути
    target_path_str = args.path
    if target_path_str == ".":
        current_cwd = Path.cwd()
        path_input = input(f"Введите путь (Enter для создания в {current_cwd}): ").strip()
        if path_input:
            target_path_str = path_input
    # Формируем итоговый путь: целевая_папка / имя_проекта
    base_target_path = Path(target_path_str).resolve()
    project_dir = base_target_path / project_name

    # Защита от перезаписи существующих файлов
    if project_dir.exists() and any(project_dir.iterdir()):
        print(f"\n[!] Внимание: Папка {project_dir} уже существует и не пуста!")
        ans = input("Продолжить генерацию в эту папку? (y/n): ").strip().lower()
        if ans != 'y':
            print("Отмена.")
            sys.exit(0)

    print("\n" + "=" * 40)

    # 3. Создаем корневую папку проекта
    project_dir.mkdir(parents=True, exist_ok=True)

    # 4. Создаем venv
    create_venv(project_dir)

    # 5. Генерируем структуру
    bootstrap_project(project_dir)

    print("=" * 40)
    print(f"\nГотово! Проект '{project_name}' успешно инициализирован.")

    # Красиво выводим команду для перехода в папку
    rel_path = project_dir.relative_to(Path.cwd()) if project_dir.is_relative_to(Path.cwd()) else project_dir
    print(f"Ваши дальнейшие действия:\n  cd {rel_path}\n  .venv\\Scripts\\activate")


if __name__ == "__main__":
    main()