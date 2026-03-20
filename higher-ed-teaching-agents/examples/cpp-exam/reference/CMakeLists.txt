cmake_minimum_required(VERSION 3.16)
project(cpp_exam_ref LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_executable(cpp_exam_ref src/main.cpp)

if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
  target_compile_options(cpp_exam_ref PRIVATE -Wall -Wextra -Wpedantic)
endif()

enable_testing()
add_test(NAME smoke COMMAND cpp_exam_ref)
set_tests_properties(smoke PROPERTIES PASS_REGULAR_EXPRESSION "Usage: cpp_exam_ref")
