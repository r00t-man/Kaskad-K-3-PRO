# Полная очистка Kaskad K-3 PRO без переустановки ОС

Если нужно снести Kaskad K-3 PRO полностью и поставить заново, но **не переустанавливать ОС, SSH и сеть** — используйте очистку продукта. Она удаляет службы, правила, конфигурацию, данные, команды, ядро, панель, домен, бота и бэкапы Kaskad; ОС остаётся рабочей.

## Один способ — скрипт

```bash
curl -fsSL https://raw.githubusercontent.com/r00t-man/Kaskad-K-3-PRO/main/cleanup-kaskad.sh -o /tmp/cleanup-kaskad.sh
sudo bash /tmp/cleanup-kaskad.sh
```

Скрипт покажет, что будет удалено, и попросит ввести `УДАЛИТЬ` (или `DELETE`). Для удаления без вопроса добавьте `--yes`.

Дополнительные режимы:

```bash
# дополнительно удалить системные пакеты, которые ставил Kaskad (может затронуть другие службы)
sudo bash /tmp/cleanup-kaskad.sh --yes --remove-packages

# дополнительно удалить исходники /opt/kaskad-pro и /opt/gokaskad
sudo bash /tmp/cleanup-kaskad.sh --yes --remove-sources
```

Если на сервере стоит свежий Kaskad, скрипт использует его встроенный `--uninstall-all`; на старой версии он скачает текущий установщик из этого репозитория и выполнит ту же очистку. Поэтому при старой версии нужен доступ к GitHub.

## То же самое через меню Kaskad

Без скрипта: `gokaskad` → **15 «Удалить Kaskad K-3 PRO»** → подтвердить словом → выбрать удаление средств сборки и бэкапов. Это тот же встроенный полный uninstaller продукта.

## Что остаётся

- ОС, SSH, сеть и другие ваши службы.
- Сертификаты Let's Encrypt в `/etc/letsencrypt` (как и в штатном меню 15 — чтобы не тратить лимиты Let's Encrypt и не сломать соседние сайты).
- Системные пакеты, которые ставил Kaskad, если не указан `--remove-packages`.
- Клон комплекта `/opt/kaskad-srv` (если он есть) — он понадобится для установки заново.

## Как поставить заново

```bash
sudo git clone --depth 1 --branch main \
  https://github.com/r00t-man/Kaskad-K-3-PRO.git /opt/kaskad-srv

LOCAL=/opt/kaskad-srv/offline-bundle/bin/goinstall
sudo env GOINST_LANG=ru "$LOCAL" --check gokaskad
sudo env GOINST_LANG=ru "$LOCAL" --install gokaskad dev
```

Если `/opt/kaskad-srv` уже есть:

```bash
sudo git -C /opt/kaskad-srv pull --ff-only origin main
LOCAL=/opt/kaskad-srv/offline-bundle/bin/goinstall
sudo env GOINST_LANG=ru "$LOCAL" --install gokaskad dev
```

После переустановки откройте `gokaskad` и настройте заново (язык, часовой пояс, каскад, шлюз, панель при необходимости).

## Если нужен «совсем чистый» сервер

Перед повторной установкой при желании перезагрузите сервер — загруженные модули ядра и сетевые настройки сбросятся в состояние ОС. Сертификаты, пакеты и `/opt/kaskad-srv` — на ваш выбор.
