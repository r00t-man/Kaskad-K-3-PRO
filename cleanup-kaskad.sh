#!/usr/bin/env bash
# Kaskad K-3 PRO: полное удаление продукта без переустановки ОС.
# Использование: sudo bash cleanup-kaskad.sh [--yes] [--remove-packages] [--remove-sources]
# ОС, SSH, сеть, другие службы и сертификаты Let's Encrypt остаются; клон /opt/kaskad-srv — по умолчанию тоже.
set -u

say() { printf '%s\n' "$*"; }
die() { printf 'ОШИБКА: %s\n' "$*" >&2; exit 1; }

YES=0
REMOVE_PKGS=0
REMOVE_SOURCES=0

while [ $# -gt 0 ]; do
    case "$1" in
        -y|--yes) YES=1 ;;
        --remove-packages) REMOVE_PKGS=1 ;;
        --remove-sources) REMOVE_SOURCES=1 ;;
        -h|--help)
            cat <<'HELP'
Использование: sudo bash cleanup-kaskad.sh [--yes] [--remove-packages] [--remove-sources]

Удаляет Kaskad K-3 PRO: службы, таймеры, сетевые и firewall-правила, /opt/kaskad,
/etc/kaskad, /var/lib/kaskad, логи, gokaskad/kaskadctl/kaskad-mcp, MCP-ключи, бэкапы,
шлюз, веб-панель, настройки сайта-маскировки, ускорение ядра и ядра AmneziaWG.

  --yes              без вопроса подтверждения
  --remove-packages  также удалить системные пакеты, которые ставил Kaskad
                     (может затронуть другие службы)
  --remove-sources   также удалить исходники /opt/kaskad-pro и /opt/gokaskad

ОС, SSH, сеть, другие службы и сертификаты в /etc/letsencrypt остаются.
HELP
            exit 0 ;;
        *) die "Неизвестный параметр: $1 (см. --help)" ;;
    esac
    shift
done

[ "$(id -u)" -eq 0 ] || die "Запустите от root: sudo bash cleanup-kaskad.sh"

say "Kaskad K-3 PRO — полная очистка продукта (ОС не переустанавливается)."
say "Будет удалено: службы и таймеры Kaskad, правила, /opt/kaskad, /etc/kaskad, /var/lib/kaskad,"
say "логи, gokaskad/kaskadctl/kaskad-mcp, MCP-ключи, бэкапы, шлюз, панель, сайт и ядра."
[ "$REMOVE_PKGS" = 1 ] && say "Дополнительно: системные пакеты, которые ставил Kaskad."
[ "$REMOVE_SOURCES" = 1 ] && say "Дополнительно: исходники /opt/kaskad-pro и /opt/gokaskad."
say "Останется: ОС, SSH, сеть, другие службы, /etc/letsencrypt."

if [ "$YES" != 1 ]; then
    if [ -r /dev/tty ]; then
        printf 'Введите DELETE или УДАЛИТЬ для продолжения: '
        read -r ans </dev/tty || ans=""
    else
        die "Нет терминала для подтверждения; запустите с --yes."
    fi
    case "$ans" in
        DELETE|УДАЛИТЬ) ;;
        *) say "Отменено."; exit 0 ;;
    esac
fi

# Если установленный gokaskad уже умеет --uninstall-all — используем его; иначе скачаем текущий
# установщик из публичного зеркала. Так очистка работает и на старых узлах.
UNINST=""
for c in /usr/local/bin/gokaskad /opt/kaskad/bin/gokaskad; do
    if [ -x "$c" ] && grep -q -- '--uninstall-all' "$c" 2>/dev/null; then
        UNINST="$c"
        break
    fi
done

run_uninstall() {
    local target="$1" mode="$2"
    if [ "$mode" = file ]; then
        K3_UNINSTALL_FORCE=1 K3_UNINSTALL_PKGS="$REMOVE_PKGS" bash "$target" --uninstall-all
    else
        K3_UNINSTALL_FORCE=1 K3_UNINSTALL_PKGS="$REMOVE_PKGS" "$target" --uninstall-all
    fi
}

rc=0
if [ -n "$UNINST" ]; then
    say "Использую установленный uninstaller: $UNINST"
    run_uninstall "$UNINST" cmd
    rc=$?
else
    command -v curl >/dev/null 2>&1 || die "В установленном gokaskad нет --uninstall-all, а curl не найден. Используйте: gokaskad → 15."
    tmp="$(mktemp)" || die "mktemp не сработал"
    trap 'rm -f "$tmp"' EXIT
    say "В установленном gokaskad нет --uninstall-all; скачиваю текущий uninstaller…"
    curl -fsSL --proto-redir =https \
        https://raw.githubusercontent.com/r00t-man/Kaskad-K-3-PRO/main/offline-bundle/kaskad-pro-dev/install.sh \
        -o "$tmp" || die "Не удалось скачать текущий установщик."
    bash -n "$tmp" || die "Скачанный установщик повреждён."
    run_uninstall "$tmp" file
    rc=$?
fi

[ "$rc" -eq 0 ] || die "Uninstaller завершился с кодом $rc; остальное не трогал."

if [ "$REMOVE_SOURCES" = 1 ]; then
    for d in /opt/kaskad-pro /opt/gokaskad; do
        if [ -e "$d" ]; then
            say "Удаляю исходники: $d"
            rm -rf -- "$d"
        fi
    done
fi

leftovers=""
for p in /opt/kaskad /etc/kaskad /var/lib/kaskad /usr/local/bin/gokaskad /usr/local/bin/kaskadctl /usr/local/bin/kaskad-mcp; do
    [ -e "$p" ] && leftovers="${leftovers}${leftovers:+ }$p"
done

if [ -n "$leftovers" ]; then
    say "ВНИМАНИЕ: остались следы продукта: $leftovers"
    say "Проверьте их вручную: штатный uninstaller сообщил о неполном удалении."
    exit 1
fi

say
say "Kaskad K-3 PRO удалён. ОС, SSH, сеть и другие службы на месте."
[ "$REMOVE_PKGS" = 0 ] && say "Системные пакеты Kaskad оставлены; в следующий раз используйте --remove-packages, чтобы удалить и их."
[ "$REMOVE_PKGS" = 1 ] && say "Пакеты, которые ставил Kaskad, удалены, где это позволил apt."
say
say "Чистая установка заново, без переустановки ОС:"
cat <<'REINSTALL'
  sudo git clone --depth 1 --branch main https://github.com/r00t-man/Kaskad-K-3-PRO.git /opt/kaskad-srv
  LOCAL=/opt/kaskad-srv/offline-bundle/bin/goinstall
  sudo env GOINST_LANG=ru "$LOCAL" --check gokaskad
  sudo env GOINST_LANG=ru "$LOCAL" --install gokaskad dev

Если /opt/kaskad-srv уже есть:
  sudo git -C /opt/kaskad-srv pull --ff-only origin main
REINSTALL
exit 0
