import os
import shutil
import sys


def merge_files(file1_path: str, file2_path: str, output_path: str) -> bool:
    """Объединяет два файла в один. Возвращает True при успехе, False при ошибке."""
    # Выходной файл не должен совпадать ни с одним входным,
    # иначе его обрежет до нуля ещё до чтения
    if output_path in (file1_path, file2_path):
        print("Ошибка: выходной файл не должен совпадать с входным", file=sys.stderr)
        return False

    # Предупреждаем, если результат перезапишет существующий файл
    if os.path.exists(output_path):
        print(f"Внимание: файл {output_path} уже существует и будет перезаписан")

    try:
        # Открываем в with: если первый файл не найден, исключение вылетит
        # до создания выходного — мусорных пустых файлов не останется
        with (
            open(file1_path, "rb") as file1,
            open(file2_path, "rb") as file2,
            open(output_path, "wb") as out_file,
        ):
            # Копируем чанками по 64 КБ — память не забивается даже на гигабайтных файлах
            shutil.copyfileobj(file1, out_file)
            shutil.copyfileobj(file2, out_file)
            out_file.flush()
            os.fsync(out_file.fileno())  # сбрасываем на диск, а не только в буфер ОС

        return True  # печать успеха — дело вызывающей стороны (main)

    except FileNotFoundError as e:
        print(f"Ошибка: не удалось открыть файл ({e.filename})", file=sys.stderr)
        _cleanup(output_path)
        return False
    except OSError as e:
        # Сюда попадают права доступа, переполненный диск и прочие сбои ОС
        print(f"Ошибка при работе с файлами: {e}", file=sys.stderr)
        _cleanup(output_path)  # не оставляем недописанный «брак» на диске
        return False


def _cleanup(output_path: str) -> None:
    """Удаляет выходной файл, если запись оборвалась на середине."""
    try:
        os.remove(output_path)
    except OSError:
        pass  # файла нет или не удалить — не критично, ошибка уже выведена


def main():
    # Пути можно передать аргументами: merge.py файл1 файл2 выход
    # Без аргументов используем значения по умолчанию
    if len(sys.argv) == 4:
        first_file, second_file, result_file = sys.argv[1], sys.argv[2], sys.argv[3]
    elif len(sys.argv) == 1:
        first_file = "часть_1.txt"
        second_file = "часть_2.txt"
        result_file = "итог.txt"
    else:
        print("Использование: merge.py <файл1> <файл2> <выход>", file=sys.stderr)
        sys.exit(1)

    ok = merge_files(first_file, second_file, result_file)

    if ok:
        print(f"Файлы успешно объединены в {result_file}!")
    # Код возврата: 0 — успех, 1 — ошибка (важно для скриптов и автотестов)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
