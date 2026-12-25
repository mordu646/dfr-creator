Name:           dfr-creator
Version:        0.6.0
Release:        1%{?dist}
Summary:        Create Touch Bar icons for tiny-dfr

License:        MIT
URL:            https://github.com/mordu646/dfr-creator
# Built from the git checkout by .copr/Makefile
Source0:        %{name}-%{version}.tar.gz

BuildArch:      noarch

BuildRequires:  python3-devel
BuildRequires:  desktop-file-utils
# Runtime dependencies: needed for the import check, and the build fails
# on Fedora releases that do not provide them.
BuildRequires:  python3-gobject
# cairo-1.0.typelib, loaded by GTK
BuildRequires:  gobject-introspection
BuildRequires:  gtk4
BuildRequires:  libadwaita
BuildRequires:  librsvg2-tools
BuildRequires:  potrace
BuildRequires:  tiny-dfr

Requires:       python3-gobject
Requires:       gobject-introspection
Requires:       gtk4
Requires:       libadwaita
Requires:       librsvg2-tools
Requires:       potrace
Requires:       fontconfig
Requires:       hicolor-icon-theme
Requires:       /usr/bin/pkexec
Requires:       tiny-dfr

%description
DFR Creator turns images, text and Nerd Font glyphs into white SVG icons for
the MacBook Touch Bar daemon tiny-dfr. It also includes a visual layout editor
and can restore backups of the tiny-dfr configuration.

%prep
%autosetup

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l dfr_studio
install -Dpm 0755 helper/dfr-studio-helper %{buildroot}%{_libexecdir}/dfr-studio-helper
install -Dpm 0644 data/dfr-creator.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/dfr-creator.svg
desktop-file-install --dir=%{buildroot}%{_datadir}/applications data/dfr-creator.desktop

%check
%pyproject_check_import -e dfr_studio.__main__

%files -f %{pyproject_files}
%doc README.md README.de.md
%{_bindir}/dfr-creator
%{_libexecdir}/dfr-studio-helper
%{_datadir}/applications/dfr-creator.desktop
%{_datadir}/icons/hicolor/scalable/apps/dfr-creator.svg

%changelog
* Fri Dec 25 2026 mordu <306886038+mordu646@users.noreply.github.com> - 0.6.0-1
- Add test mode: try a layout on the Touch Bar for 10 seconds before keeping it
- Move the layout editor into its own tab

* Fri Dec 25 2026 mordu <306886038+mordu646@users.noreply.github.com> - 0.5.0-1
- Add icon gallery: search, rename, export and delete installed icons

* Thu Dec 24 2026 mordu <306886038+mordu646@users.noreply.github.com> - 0.4.0-1
- First RPM package
- Drag and drop, paste with Ctrl+V and multiple files at once
