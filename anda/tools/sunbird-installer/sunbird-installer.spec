%global appid tools.sunbird.Installer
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
Source1:        sunbird.desktop
Source2:        sunbird-installer-menu
Source3:        %{appid}.metainfo.xml
Patch0:         use-packaged-installer.patch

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
Requires(preun): /usr/bin/setpriv

%description
Sunbird adds plugins and themes to Discord Phoenix.
Run sunbird-installer as a regular user to download Discord Phoenix and
set up Sunbird, or sunbird-installer-existing to use an existing Phoenix
installation. The launcher, desktop entries and loader are installed in
the user's home directory and managed separately from this package.

%prep
%autosetup -p1 -n sunbird-%{version}

%build
# Extract the same icon that the upstream installer uses for both shortcuts.
sed -n '/^<svg /,/^<\/svg>$/p' scripts/sunbird-linux.sh > tools.sunbird.Sunbird.svg

%install
install -Dm0755 scripts/install-discord.sh %{buildroot}%{_bindir}/%{name}
install -Dm0755 scripts/sunbird-linux.sh %{buildroot}%{_bindir}/%{name}-existing
install -Dm0644 tools.sunbird.Sunbird.svg -t %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/
desktop-file-install --dir=%{buildroot}%{_datadir}/applications %{SOURCE1}
install -Dm0755 %{SOURCE2} %{buildroot}%{_libexecdir}/%{name}-menu
install -Dm0644 %{SOURCE3} -t %{buildroot}%{_metainfodir}/

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/sunbird.desktop
sh -n %{buildroot}%{_libexecdir}/%{name}-menu
sh -n %{buildroot}%{_bindir}/%{name}
sh -n %{buildroot}%{_bindir}/%{name}-existing
cmp scripts/sunbird-linux.sh %{buildroot}%{_bindir}/%{name}-existing
xmllint --nonet --noout tools.sunbird.Sunbird.svg

%post
if [ "$1" -eq 1 ]; then
    echo "Open Sunbird Installer from your applications menu or run sunbird-installer without sudo."
    echo "Already have Discord Phoenix? Run sunbird-installer-existing instead."
fi

%preun
# Only on final removal. Never run the network installer as root or scan homes.
[ "$1" -eq 0 ] || exit 0
uid=${SUDO_UID:-$(cat /proc/self/loginuid 2>/dev/null)}
case "$uid" in
    ''|*[!0-9]*|0*|4294967295) echo "No invoking user identified. Skipping Sunbird cleanup."; exit 0 ;;
esac
gid=$(id -g "$uid") || exit 0
/usr/bin/setpriv --reuid "$uid" --regid "$gid" --clear-groups --reset-env --no-new-privs /bin/sh -e <<'CLEANUP' || echo "Sunbird cleanup was incomplete."
[ "$(id -u)" -ne 0 ] && [ -n "$HOME" ] && [ "$HOME" != / ] || exit 0
data="$HOME/.local/share"
launcher="$data/sunbird/sunbird"
phoenix="$HOME/.local/opt/discord-phoenix"
[ -f "$launcher" ] && [ ! -L "$launcher" ] || exit 0
grep -Fqx "home='$data/sunbird'" "$launcher" || exit 0

# Never follow a custom launcher target or remove an independently installed client.
if [ ! -L "$phoenix" ] && [ ! -L "$phoenix/.install-discord" ] &&
   grep -Eq '^[0-9]+([.][0-9]+)+$' "$phoenix/.install-discord" 2>/dev/null &&
   grep -Fqx -e "discord='$phoenix/bin/discord-phoenix'" -e "discord='$phoenix/bin/DiscordDevelopment'" "$launcher"; then
    rm -rf -- "$phoenix"
fi
for entry in "$data/applications/sunbird.desktop" "$data/applications/sunbird-gate-only.desktop" \
             "$data/applications/com.discord.libdiscord.desktop" "$HOME/.config/autostart/sunbird.desktop"; do
    if [ -f "$entry" ] && grep -Fqs "$launcher" "$entry"; then
        rm -f -- "$entry"
    fi
done
if [ "$(readlink "$HOME/.local/bin/sunbird")" = "$launcher" ]; then
    rm -f -- "$HOME/.local/bin/sunbird"
fi
rm -f -- "$data/icons/hicolor/scalable/apps/tools.sunbird.Sunbird.svg"
rm -rf -- "$data/sunbird"
CLEANUP

%files
%license LICENSE
%doc README.md
%{_bindir}/%{name}
%{_bindir}/%{name}-existing
%{_libexecdir}/%{name}-menu
%{_datadir}/applications/sunbird.desktop
%{_metainfodir}/%{appid}.metainfo.xml
%{_datadir}/icons/hicolor/scalable/apps/tools.sunbird.Sunbird.svg

%changelog
* Tue Dec 22 2026 struggle387 <github.struggle387@passmail.net> - 0.8.7-1
- Initial Terra package
