cmake_minimum_required(VERSION 3.14)
project(verifai_engine)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(Python3 REQUIRED COMPONENTS Interpreter Development)
find_package(pybind11 REQUIRED CONFIG)

add_library(verifai_engine MODULE
    engine/src/hash_engine.cpp
    engine/src/bindings.cpp
)

target_include_directories(verifai_engine PRIVATE
    engine/include
    ${Python3_INCLUDE_DIRS}
)

target_link_libraries(verifai_engine PRIVATE
    ${Python3_LIBRARIES}
    pybind11::module
)

set_target_properties(verifai_engine PROPERTIES
    PREFIX ""
    SUFFIX ".so"
    RUNTIME_OUTPUT_DIRECTORY "${CMAKE_SOURCE_DIR}/python"
    LIBRARY_OUTPUT_DIRECTORY "${CMAKE_SOURCE_DIR}/python"
)
