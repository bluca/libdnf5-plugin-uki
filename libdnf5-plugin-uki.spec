Name:           libdnf5-plugin-uki
Version:        0.0.1
Release:        %autorelease
Summary:        DNF5 plugin to protect kernels used by Unified Kernel Images

License:        LGPL-2.1-or-later
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  cmake >= 3.24
BuildRequires:  gcc-c++
BuildRequires:  pkgconf-pkg-config
# libdnf5 must provide PackageSack::add_bootable_kernel_releases().
BuildRequires:  pkgconfig(libdnf5)
BuildRequires:  pkgconfig(libsystemd) >= 257
BuildRequires:  python3
BuildRequires:  systemd-rpm-macros
Recommends:     %{_unitdir}/systemd-bootctl.socket

%description
This libdnf5 plugin uses bootctl's Varlink interface to report kernel
releases embedded in installed Unified Kernel Images. Their kernel packages
are kept in addition to those protected by DNF's normal retention policy.

%prep
%autosetup

%build
%cmake -DCMAKE_INSTALL_LIBDIR=%{_libdir} -DCMAKE_INSTALL_SYSCONFDIR=%{_sysconfdir}
%cmake_build

%install
%cmake_install

%check
%ctest

%files
%license LICENSE
%doc README.rst
%{_libdir}/libdnf5/plugins/systemd-uki.so
%config(noreplace) %{_sysconfdir}/dnf/libdnf5-plugins/00-systemd-uki.conf

%changelog
%autochangelog
