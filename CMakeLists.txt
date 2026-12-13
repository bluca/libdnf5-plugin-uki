cmake_minimum_required(VERSION 3.24)
project(libdnf5-plugin-uki LANGUAGES CXX)

include(GNUInstallDirs)
include(CTest)
find_package(PkgConfig REQUIRED)
pkg_check_modules(DNF5 REQUIRED IMPORTED_TARGET libdnf5)
pkg_check_modules(UKI_SYSTEMD REQUIRED IMPORTED_TARGET libsystemd>=257)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

include(CheckCXXSourceCompiles)
set(CMAKE_REQUIRED_LIBRARIES PkgConfig::DNF5)
check_cxx_source_compiles([[
    #include <libdnf5/base/base.hpp>
    int main() {
        libdnf5::Base base;
        base.get_rpm_package_sack()->add_bootable_kernel_releases({});
    }
]] HAVE_DNF5_BOOTABLE_KERNEL_RELEASES)
unset(CMAKE_REQUIRED_LIBRARIES)
if(NOT HAVE_DNF5_BOOTABLE_KERNEL_RELEASES)
    message(FATAL_ERROR "libdnf5 headers and library providing PackageSack::add_bootable_kernel_releases() are required")
endif()

add_library(systemd_uki_plugin MODULE systemd-uki.cpp boot_entries.cpp)
set_target_properties(systemd_uki_plugin PROPERTIES PREFIX "" OUTPUT_NAME "systemd-uki" CXX_VISIBILITY_PRESET hidden)
target_link_libraries(systemd_uki_plugin PRIVATE PkgConfig::DNF5 PkgConfig::UKI_SYSTEMD)

install(TARGETS systemd_uki_plugin LIBRARY DESTINATION "${CMAKE_INSTALL_LIBDIR}/libdnf5/plugins")
install(FILES "00-systemd-uki.conf" DESTINATION "${CMAKE_INSTALL_SYSCONFDIR}/dnf/libdnf5-plugins")

if(BUILD_TESTING)
    add_subdirectory(tests)
endif()
