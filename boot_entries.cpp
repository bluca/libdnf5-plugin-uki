// SPDX-License-Identifier: LGPL-2.1-or-later

#include "boot_entries.hpp"

#include <systemd/sd-varlink.h>

#include <cerrno>
#include <memory>
#include <set>
#include <string_view>
#include <system_error>

namespace dnf5_uki {

std::vector<std::string> read_kernel_releases(const char * socket_path) {
    sd_varlink * link{};
    int rc = sd_varlink_connect_address(&link, socket_path);
    if (rc == -ENOENT) {
        return {};
    }
    if (rc < 0) {
        throw std::system_error(-rc, std::generic_category(), socket_path);
    }
    std::unique_ptr<sd_varlink, decltype(&sd_varlink_unref)> connection{link, sd_varlink_unref};

    constexpr const char * method = "io.systemd.BootControl.ListBootEntries";
    sd_json_variant * replies{};
    const char * error{};
    rc = sd_varlink_collect(link, method, nullptr, &replies, &error);
    if (rc < 0) {
        throw std::system_error(-rc, std::generic_category(), method);
    }
    if (error) {
        if (std::string_view(error) == "io.systemd.BootControl.NoSuchBootEntry") {
            return {};
        }
        throw std::system_error(-sd_varlink_error_to_errno(error, replies), std::generic_category(), error);
    }

    std::set<std::string> releases;
    for (size_t i = 0; i < sd_json_variant_elements(replies); ++i) {
        auto * entry = sd_json_variant_by_key(sd_json_variant_by_index(replies, i), "entry");
        const char * type = sd_json_variant_string(sd_json_variant_by_key(entry, "type"));
        if (!type) {
            throw std::system_error(EBADMSG, std::generic_category(), "bootctl entry missing type");
        }
        if (std::string_view(type) != "type2") {
            continue;
        }
        auto * uname = sd_json_variant_by_key(entry, "uname");
        if (!uname || sd_json_variant_is_null(uname)) {
            continue;
        }
        const char * release = sd_json_variant_string(uname);
        if (!release) {
            throw std::system_error(EBADMSG, std::generic_category(), "invalid bootctl entry uname");
        }
        if (*release) {
            releases.emplace(release);
        }
    }
    return {releases.begin(), releases.end()};
}

}  // namespace dnf5_uki
