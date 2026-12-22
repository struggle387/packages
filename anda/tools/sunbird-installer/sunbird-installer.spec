# Sunbird compares this script's CRC with upstream when checking for updates.
%global __brp_mangle_shebangs_exclude_from ^%{_bindir}/sunbird-installer-existing$

Name:           sunbird-installer
Version:        0.8.7
Release:        1%{?dist}
Summary:        Command-line installer for Sunbird and Discord Phoenix
Packager:       struggle387 <github.struggle387@passmail.net>

License:        EUPL-1.2
URL:            https://github.com/sunbird-tools/sunbird
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/sunbird-%{version}.tar.gz

# Upstream only publishes Linux loaders for these architectures.
BuildArch:      noarch
ExclusiveArch:  x86_64 aarch64 noarch
BuildRequires:  desktop-file-utils
BuildRequires:  diffutils
BuildRequires:  gzip
BuildRequires:  libxml2
BuildRequires:  sed
Requires:       hicolor-icon-theme
Requires:       /usr/bin/awk
Requires:       /usr/bin/brotli
Requires:       /usr/bin/curl
Requires:       coreutils
Requires:       findutils
Requires:       grep
Requires:       gzip
Requires:       sed
Requires:       tar

%description
Sunbird adds plugins and themes to Discord Phoenix.
Run sunbird-installer as a regular user to download Discord Phoenix and
set up Sunbird, or sunbird-installer-existing to use an existing Phoenix
installation. The launcher, desktop entries and loader are installed in
the user's home directory and managed separately from this package.

%prep
%autosetup -n sunbird-%{version}

%build
# Extract the same icon that the upstream installer uses for both shortcuts.
sed -n '/^<svg /,/^<\/svg>$/p' scripts/sunbird-linux.sh > tools.sunbird.Sunbird.svg

%install
install -Dm0755 scripts/install-discord.sh %{buildroot}%{_bindir}/%{name}
install -Dm0755 scripts/sunbird-linux.sh %{buildroot}%{_bindir}/%{name}-existing
install -Dm0644 tools.sunbird.Sunbird.svg -t %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/

%check
sh -n %{buildroot}%{_bindir}/%{name}
sh -n %{buildroot}%{_bindir}/%{name}-existing
cmp scripts/sunbird-linux.sh %{buildroot}%{_bindir}/%{name}-existing
icon=%{buildroot}%{_datadir}/icons/hicolor/scalable/apps/tools.sunbird.Sunbird.svg
xmllint --nonet --noout "$icon"

# Generate the menu entries offline without touching the builder's profile.
export HOME="$PWD/test-home"
export XDG_DATA_HOME="$HOME/.local/share"
%{buildroot}%{_bindir}/%{name}-existing --launcher-only /usr/bin/true
sh -n "$XDG_DATA_HOME/sunbird/sunbird"
cmp "$icon" "$XDG_DATA_HOME/icons/hicolor/scalable/apps/tools.sunbird.Sunbird.svg"
for entry in sunbird sunbird-gate-only; do
    desktop="$XDG_DATA_HOME/applications/$entry.desktop"
    desktop-file-validate "$desktop"
    grep -qx 'Icon=tools[.]sunbird[.]Sunbird' "$desktop"
done

%post
if [ "$1" -eq 1 ]; then
    echo "Sunbird setup is required. Run sunbird-installer in a terminal as your regular user (without sudo)."
    echo "Already have Discord Phoenix? Run sunbird-installer-existing instead."
fi

%files
%license LICENSE
%doc README.md
%{_bindir}/%{name}
%{_bindir}/%{name}-existing
%{_datadir}/icons/hicolor/scalable/apps/tools.sunbird.Sunbird.svg

%changelog
* Tue Dec 22 2026 struggle387 <github.struggle387@passmail.net> - 0.8.7-1
- Initial Terra package
