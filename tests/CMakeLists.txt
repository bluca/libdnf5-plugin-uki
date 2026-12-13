find_package(Python3 REQUIRED COMPONENTS Interpreter)
add_executable(test_uki_client client.cpp ../boot_entries.cpp)
target_link_libraries(test_uki_client PRIVATE PkgConfig::UKI_SYSTEMD)
add_test(NAME test_systemd_uki
    COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/test_uki.py $<TARGET_FILE:test_uki_client>)
set_tests_properties(test_systemd_uki PROPERTIES TIMEOUT 30)
