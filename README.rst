..
    SPDX-License-Identifier: LGPL-2.1-or-later

##################
systemd UKI Plugin
##################

The ``systemd-uki`` libdnf5 plugin protects installed kernel packages needed
by Unified Kernel Images (UKIs) installed in the ESP.
When DNF loads the host's system repository, the plugin calls
``io.systemd.BootControl.ListBootEntries`` on ``/run/systemd/io.systemd.BootControl``.
For each Boot Loader Specification Type #2 entry it reports the kernel
release from the UKI's ``.uname`` section.

Build and install
=================

Building requires CMake 3.24 or newer, a C++20 compiler, pkg-config, and
development files for libdnf5 and libsystemd (version 257 or newer).
Both the libdnf5 headers and the runtime library must provide
``libdnf5::rpm::PackageSack::add_bootable_kernel_releases()``.

Configuration
=============

The default configuration in ``/etc/dnf/libdnf5-plugins/00-systemd-uki.conf``
enables the plugin for the host only. It never uses host entries for an
alternate installroot. It does nothing when ``protect_running_kernel`` is
disabled.

UKI discovery requires ``systemd-bootctl.socket`` and a bootctl version
that reports ``entry.uname``.
