// Copyright Contributors to the DNF5 project.
// SPDX-License-Identifier: LGPL-2.1-or-later

#include "../boot_entries.hpp"

#include <iostream>
#include <system_error>

int main(int argc, char ** argv) try {
    if (argc != 2) {
        std::cerr << "Usage: " << argv[0] << " SOCKET\n";
        return 2;
    }
    for (const auto & release : dnf5_uki::read_kernel_releases(argv[1])) {
        std::cout << release << '\n';
    }
    return 0;
} catch (const std::system_error & ex) {
    std::cerr << ex.what() << '\n';
    return 1;
}
