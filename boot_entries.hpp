// SPDX-License-Identifier: LGPL-2.1-or-later

#ifndef LIBDNF5_PLUGINS_SYSTEMD_UKI_BOOT_ENTRIES_HPP
#define LIBDNF5_PLUGINS_SYSTEMD_UKI_BOOT_ENTRIES_HPP

#include <string>
#include <vector>

namespace dnf5_uki {

std::vector<std::string> read_kernel_releases(const char * socket_path);

}  // namespace dnf5_uki

#endif
