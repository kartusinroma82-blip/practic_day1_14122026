#include <iostream>   // консольный ввод-вывод (cout, cerr)
#include <fstream>    // работа с файлами (ifstream, ofstream)
#include <string>     // тип std::string для имён файлов

#ifdef _WIN32
#include <windows.h>  // SetConsoleCP / SetConsoleOutputCP для Windows
#endif

// Объединяет два файла в один (конкатенация содержимого).
// file1Path  — путь к первому файлу
// file2Path  — путь ко второму файлу
// outputPath — путь к итоговому файлу
// Возвращает true, если всё прошло успешно, false — при ошибке.
bool mergeFiles(const std::string& file1Path, const std::string& file2Path, const std::string& outputPath) {
    // Открываем оба входных файла в бинарном режиме
    // (чтобы не зависеть от преобразований переводов строк)
    std::ifstream file1(file1Path, std::ios::binary);
    std::ifstream file2(file2Path, std::ios::binary);
    std::ofstream outFile(outputPath, std::ios::binary);

    // Проверяем, что каждый файл открылся, иначе сообщаем и выходим
    if (!file1.is_open()) {
        std::cerr << "Ошибка: не удалось открыть первый файл (" << file1Path << ")\n";
        return false;
    }
    if (!file2.is_open()) {
        std::cerr << "Ошибка: не удалось открыть второй файл (" << file2Path << ")\n";
        return false;
    }
    if (!outFile.is_open()) {
        std::cerr << "Ошибка: не удалось создать выходной файл (" << outputPath << ")\n";
        return false;
    }

    // rdbuf() отдаёт внутренний буфер потока — так содержимое файла
    // целиком «переливается» в выходной: сначала первый, потом второй
    outFile << file1.rdbuf() << file2.rdbuf();

    // Сообщаем об успешном завершении
    std::cout << "Файлы успешно объединены в " << outputPath << "!\n";
    return true;
}

int main() {
    // Русский текст в сообщениях: настраиваем кодировку консоли
    setlocale(LC_ALL, "Russian");
#ifdef _WIN32
    SetConsoleCP(65001);         // входная кодировка — UTF-8
    SetConsoleOutputCP(65001);   // выходная кодировка — UTF-8
#endif

    // Имена файлов: два исходника и результат
    std::string firstFile = "часть_1.txt";
    std::string secondFile = "часть_2.txt";
    std::string resultFile = "итог.txt";

    // Выполняем объединение (результат пока не проверяем)
    mergeFiles(firstFile, secondFile, resultFile);

    return 0;
}
