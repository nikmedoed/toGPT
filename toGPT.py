#!/usr/bin/env python3
import argparse
import os
import sys
import pyperclip

__version__ = "0.2.0"

exclude = {
    "__pycache__",
    "node_modules",
    ".git",
    ".idea",
    ".vscode",
    "package-lock.json",
    ".gitignore",
    "Cargo.lock",
    "target",
    ".venv",
    "build",
    "dist",
}

def generate_directory_structure(paths):
    # Собираем все пути файлов и директорий для корректного определения общего префикса
    all_paths = []
    for path in paths:
        if os.path.isfile(path):
            all_paths.append(os.path.abspath(path))
        elif os.path.isdir(path):
            for root, dirs, files in os.walk(path):
                dirs[:] = [d for d in dirs if d not in exclude]
                all_paths.append(os.path.abspath(root))
                for file_name in files:
                    if file_name not in exclude:
                        file_path = os.path.join(root, file_name)
                        all_paths.append(os.path.abspath(file_path))
        else:
            continue  # Игнорируем пути, которые не существуют

    if not all_paths:
        print("Не найдено допустимых файлов или директорий.")
        return ""

    common_prefix = os.path.commonpath(all_paths)
    structure = []

    # Используем набор для отслеживания уже добавленных директорий и файлов
    added_paths = set()

    for path in sorted(all_paths):
        relative_path = os.path.relpath(path, common_prefix)
        parts = relative_path.split(os.sep)
        for i in range(len(parts)):
            sub_path = os.sep.join(parts[:i+1])
            if sub_path not in added_paths:
                indent = ' ' * 4 * i
                full_sub_path = os.path.join(common_prefix, sub_path)
                if os.path.isdir(full_sub_path):
                    structure.append(f"{indent}|-- {parts[i]}/")
                else:
                    structure.append(f"{indent}|-- {parts[i]}")
                added_paths.add(sub_path)

    return "\n".join(structure)

def read_files(paths):
    # Чтение файлов по заданным путям
    all_files = []
    for path in paths:
        if os.path.isfile(path):
            all_files.append(os.path.abspath(path))
        elif os.path.isdir(path):
            for root, dirs, files in os.walk(path):
                dirs[:] = [d for d in dirs if d not in exclude]
                for file_name in files:
                    if file_name not in exclude:
                        file_path = os.path.join(root, file_name)
                        all_files.append(os.path.abspath(file_path))
        else:
            continue  # Игнорируем несуществующие пути

    if not all_files:
        print("Не найдено допустимых файлов.")
        return ""

    common_prefix = os.path.commonpath(all_files)
    result = []

    for file_path in sorted(all_files):
        result.append(read_single_file(file_path, common_prefix))

    return "\n\n".join(result)

def _read_file_with_fallback(file_path):
    """Read file trying several encodings."""
    encodings = ["utf-8", "utf-8-sig", "utf-16", "cp1251"]
    for enc in encodings:
        try:
            with open(file_path, "r", encoding=enc) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
        except Exception:
            # Other errors (e.g., file not found) should propagate
            raise

    # As a last resort read as bytes and decode replacing errors
    with open(file_path, "rb") as f:
        data = f.read()
    return data.decode("utf-8", errors="replace")


def read_single_file(file_path, common_prefix):
    try:
        content = _read_file_with_fallback(file_path)
    except Exception as e:
        content = f"Ошибка чтения файла: {e}"

    relative_path = os.path.relpath(file_path, common_prefix)
    separator = "=" * 10 + f" {relative_path} " + "=" * 10
    return f"{separator}\n{content}"

def build_parser():
    parser = argparse.ArgumentParser(
        prog="togpt",
        description=(
            "Copy a directory tree and file contents to the clipboard for use "
            "with an LLM."
        ),
    )
    output = parser.add_mutually_exclusive_group()
    output.add_argument(
        "-s", "--structure", action="store_true", help="copy only the directory tree"
    )
    output.add_argument(
        "-c", "--content", action="store_true", help="copy only file contents"
    )
    parser.add_argument(
        "--stdout",
        action="store_true",
        help="write the result to standard output instead of the clipboard",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    parser.add_argument("paths", nargs="+", help="files or directories to process")
    return parser


def deliver_output(content, message, use_stdout=False):
    if use_stdout:
        print(content)
        return 0

    try:
        pyperclip.copy(content)
    except pyperclip.PyperclipException as exc:
        print("Не удалось получить доступ к системному буферу обмена.", file=sys.stderr)
        if sys.platform.startswith("linux"):
            print(
                "Для Wayland установите wl-clipboard, для X11 — xclip или xsel. "
                "Либо повторите команду с --stdout.",
                file=sys.stderr,
            )
        else:
            print("Повторите команду с --stdout.", file=sys.stderr)
        print(f"Подробности: {exc}", file=sys.stderr)
        return 2

    print(message)
    return 0


def main(argv=None):
    args = build_parser().parse_args(argv)
    paths = args.paths

    if args.structure:
        directory_structure = generate_directory_structure(paths)
        if not directory_structure:
            return 1
        return deliver_output(
            directory_structure,
            "Структура директорий скопирована в буфер обмена.",
            args.stdout,
        )
    elif args.content:
        formatted_content = read_files(paths)
        if not formatted_content:
            return 1
        return deliver_output(
            formatted_content,
            "Содержимое файлов скопировано в буфер обмена.",
            args.stdout,
        )
    else:
        directory_structure = generate_directory_structure(paths)
        formatted_content = read_files(paths)
        if not directory_structure or not formatted_content:
            return 1
        final_output = f"# СТРУКТУРА СВЯЗАННЫХ ФАЙЛОВ:\n{directory_structure}\n\nСОДЕРЖИМОЕ ФАЙЛОВ:\n{formatted_content}"
        return deliver_output(
            final_output,
            "Содержимое структуры директорий и файлов скопировано в буфер обмена.",
            args.stdout,
        )

if __name__ == "__main__":
    raise SystemExit(main())
