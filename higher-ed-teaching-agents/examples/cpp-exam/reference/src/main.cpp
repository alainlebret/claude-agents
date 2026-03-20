#include <fstream>
#include <iostream>
#include <string>

int main(int argc, char** argv) {
    if (argc < 2) {
        std::cerr << "Usage: cpp_exam_ref <logfile>" << std::endl;
        return 2;
    }

    std::ifstream in(argv[1]);
    if (!in) {
        std::cerr << "Cannot open file: " << argv[1] << std::endl;
        return 2;
    }

    std::size_t valid_lines = 0;
    std::string line;
    while (std::getline(in, line)) {
        if (line.find(':') != std::string::npos) {
            ++valid_lines;
        }
    }

    std::cout << "valid_lines=" << valid_lines << std::endl;
    return 0;
}
