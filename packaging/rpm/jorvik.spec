# Repackages the upstream release tarball. Building from source is not viable in
# a COPR chroot: the build needs pnpm and npm registry access, and mock has no
# network. The tarball is payload only, so the desktop entry and the icon set
# are produced here.
Name:           jorvik
Version:        1.0.38
Release:        1%{?dist}
Summary:        Chat and voice for Matrix

License:        AGPL-3.0-only
URL:            https://github.com/jorvikapp/jorvik
Source0:        %{url}/releases/download/v%{version}/Jorvik-%{version}.tar.gz
Source1:        %{url}/raw/v%{version}/apps/web/public/jorvik-icon.png
# Added after v1.0.8, so this source only resolves from v1.0.9 onward. The
# version below must be a release that carries it.
Source2:        %{url}/raw/v%{version}/apps/desktop/metainfo/app.jorvik.Jorvik.metainfo.xml

BuildRequires:  ImageMagick
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib

Requires:       gtk3
Requires:       nss
Requires:       libnotify
Requires:       libXScrnSaver
Requires:       libXtst
Requires:       at-spi2-core
Requires:       libsecret
Requires:       xdg-utils
# Electron links against ALSA; without it Jorvik doesn't start on a minimal install.
Requires:       alsa-lib
Recommends:     libappindicator-gtk3

# Upstream publishes x86_64 only.
ExclusiveArch:  x86_64

# The payload is a prebuilt Electron application; stripping or rebuilding its
# binaries breaks the ASAR integrity check.
%global __os_install_post %{nil}
%global debug_package %{nil}

# Electron bundles its own libraries. Without this the package advertises
# libffmpeg.so to the whole repository, where it could satisfy some unrelated
# package's dependency. The matching requirement is dropped too, since it is
# only ever satisfied from inside this package. System libraries are still
# detected automatically, so the real dependency list stays accurate.
%global __provides_exclude_from ^%{_prefix}/lib/jorvik/.*$
%global __requires_exclude ^libffmpeg\\.so.*$

%description
Jorvik is a Matrix client that arranges a homeserver the way a chat app should
feel: Spaces are servers, rooms are channels, and end-to-end encryption is on by
default. It is built on Matrix, an open network: an account on matrix.jorvik.app
can talk with people on other Matrix servers and works in other Matrix apps.

%prep
%setup -q -n Jorvik-%{version}

%build
# Nothing to compile; the icon set is rendered in %%install.

%install
install -d %{buildroot}%{_prefix}/lib/jorvik
cp -a . %{buildroot}%{_prefix}/lib/jorvik/

install -d %{buildroot}%{_bindir}
ln -sf %{_prefix}/lib/jorvik/jorvik %{buildroot}%{_bindir}/jorvik

# The tracked source image is 1254x1254, which is not a size hicolor declares,
# so desktops would skip it. Render the standard sizes instead.
for size in 16 24 32 48 64 128 256 512; do
    install -d %{buildroot}%{_datadir}/icons/hicolor/${size}x${size}/apps
    convert %{SOURCE1} -resize ${size}x${size} \
        %{buildroot}%{_datadir}/icons/hicolor/${size}x${size}/apps/jorvik.png
done

install -d %{buildroot}%{_datadir}/applications
cat > %{buildroot}%{_datadir}/applications/jorvik.desktop <<'DESKTOP'
[Desktop Entry]
Name=Jorvik
Comment=Chat and voice for Matrix
Exec=jorvik %U
Icon=jorvik
Terminal=false
Type=Application
Categories=Network;Chat;
StartupWMClass=jorvik
DESKTOP

install -Dm644 %{SOURCE2} \
    %{buildroot}%{_datadir}/metainfo/app.jorvik.Jorvik.metainfo.xml

# COPR's generated repo file sets no metadata_expire, so dnf looks for new
# releases only every 48 hours. dnf5 applies this override to that repository
# (and ignores it if the repository is removed), so releases show up within 6.
install -d %{buildroot}%{_datadir}/dnf5/repos.override.d
cat > %{buildroot}%{_datadir}/dnf5/repos.override.d/80-jorvik-copr.repo <<'OVERRIDE'
[copr:copr.fedorainfracloud.org:xuruh:Jorvik]
metadata_expire=6h
OVERRIDE

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/jorvik.desktop
appstream-util validate-relax --nonet \
    %{buildroot}%{_datadir}/metainfo/app.jorvik.Jorvik.metainfo.xml

%files
%license %{_prefix}/lib/jorvik/LICENSE.electron.txt
%{_prefix}/lib/jorvik/
%{_bindir}/jorvik
%{_datadir}/applications/jorvik.desktop
%{_datadir}/icons/hicolor/*/apps/jorvik.png
%{_datadir}/metainfo/app.jorvik.Jorvik.metainfo.xml
%{_datadir}/dnf5/repos.override.d/80-jorvik-copr.repo

%changelog
* Mon Nov 30 2026 Jorvik contributors <admin@jorvik.app> - 1.0.38-1
- Update to 1.0.38

* Sat Nov 28 2026 Jorvik contributors <admin@jorvik.app> - 1.0.37-1
- Update to 1.0.37

* Sun Nov 22 2026 Jorvik contributors <admin@jorvik.app> - 1.0.36-1
- Update to 1.0.36

* Fri Nov 20 2026 Jorvik contributors <admin@jorvik.app> - 1.0.35-1
- Update to 1.0.35

* Thu Nov 19 2026 Jorvik contributors <admin@jorvik.app> - 1.0.34-1
- Update to 1.0.34

* Sun Nov 15 2026 Jorvik contributors <admin@jorvik.app> - 1.0.33-1
- Update to 1.0.33

* Sat Nov 14 2026 Jorvik contributors <admin@jorvik.app> - 1.0.32-1
- Update to 1.0.32

* Fri Nov 06 2026 Jorvik contributors <admin@jorvik.app> - 1.0.31-1
- Update to 1.0.31

* Fri Nov 06 2026 Jorvik contributors <admin@jorvik.app> - 1.0.30-1
- Update to 1.0.30

* Tue Oct 27 2026 Jorvik contributors <admin@jorvik.app> - 1.0.29-1
- Update to 1.0.29

* Sun Oct 25 2026 Jorvik contributors <admin@jorvik.app> - 1.0.28-1
- Update to 1.0.28

* Fri Oct 23 2026 Jorvik contributors <admin@jorvik.app> - 1.0.27-1
- Update to 1.0.27

* Fri Oct 23 2026 Jorvik contributors <admin@jorvik.app> - 1.0.26-1
- Update to 1.0.26

* Fri Oct 23 2026 Jorvik contributors <admin@jorvik.app> - 1.0.25-1
- Update to 1.0.25

* Thu Oct 22 2026 Jorvik contributors <admin@jorvik.app> - 1.0.24-1
- Update to 1.0.24
- Require alsa-lib, which Jorvik needs to start

* Mon Oct 12 2026 Jorvik contributors <admin@jorvik.app> - 1.0.23-1
- Update to 1.0.23

* Sun Oct 11 2026 Jorvik contributors <admin@jorvik.app> - 1.0.22-1
- Update to 1.0.22

* Sat Oct 10 2026 Jorvik contributors <admin@jorvik.app> - 1.0.21-1
- Update to 1.0.21

* Fri Oct 09 2026 Jorvik contributors <admin@jorvik.app> - 1.0.20-1
- Update to 1.0.20

* Fri Oct 09 2026 Jorvik contributors <admin@jorvik.app> - 1.0.19-1
- Update to 1.0.19

* Sun Oct 04 2026 Jorvik contributors <admin@jorvik.app> - 1.0.18-1
- Update to 1.0.18

* Sun Oct 04 2026 Jorvik contributors <admin@jorvik.app> - 1.0.17-1
- Update to 1.0.17

* Thu Oct 01 2026 Jorvik contributors <admin@jorvik.app> - 1.0.16-1
- Update to 1.0.16

* Wed Sep 30 2026 Jorvik contributors <admin@jorvik.app> - 1.0.15-2
- Check the COPR repository for new releases every 6 hours instead of 48

* Wed Sep 30 2026 Jorvik contributors <admin@jorvik.app> - 1.0.15-1
- Update to 1.0.15

* Wed Sep 30 2026 Jorvik contributors <admin@jorvik.app> - 1.0.14-1
- Update to 1.0.14

* Fri Sep 25 2026 Jorvik contributors <admin@jorvik.app> - 1.0.13-1
- Update to 1.0.13

* Fri Sep 25 2026 Jorvik contributors <admin@jorvik.app> - 1.0.12-1
- Update to 1.0.12

* Thu Sep 24 2026 Jorvik contributors <admin@jorvik.app> - 1.0.11-1
- Update to 1.0.11

* Wed Sep 23 2026 Jorvik contributors <admin@jorvik.app> - 1.0.10-1
- Update to 1.0.10

* Wed Sep 23 2026 Jorvik contributors <admin@jorvik.app> - 1.0.9-1
- Update to 1.0.9

* Wed Sep 23 2026 Jorvik contributors <admin@jorvik.app> - 1.0.8-1
- Initial COPR package
