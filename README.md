# Kaskad K-3 PRO — комплект установки

> **Репозиторий переехал:** канонический — <https://github.com/r00t-man/Kaskad-K-3-PRO>.
> Прежний <https://github.com/r00t-man/srv> оставлен как legacy-зеркало для старых узлов:
> его `main` получает тот же переходный коммит, а после обновления узлы ходят уже в новый репозиторий.

Публичное зеркало goInstaller, Kaskad K-3 PRO и продуктов серии go. Актуально на 2026-12-29:
**Kaskad K-3 PRO 3.5.6** (ветка `dev`), goInstaller 1.3.7 и свежие снимки остальных
продуктов.

**GitHub-токен не нужен.** Установка и обновление идут из этого публичного
репозитория; ядра AmneziaWG для Kaskad лежат в `offline-bundle/kaskad-pro-dev/bin/`.

## Установить Kaskad K-3 PRO 3.5.6

Выполняйте от `root` (или через `sudo`) на Ubuntu 24.04 / Debian 12–13:

```bash
sudo git clone --depth 1 --branch main \
  https://github.com/r00t-man/Kaskad-K-3-PRO.git /opt/kaskad-srv

LOCAL=/opt/kaskad-srv/offline-bundle/bin/goinstall
sudo env GOINST_LANG=ru "$LOCAL" --check gokaskad
sudo env GOINST_LANG=ru "$LOCAL" --install gokaskad dev
```

Ветка `dev` — это Kaskad K-3 PRO 3.5.6. Ветка `main` — старый Kaskad PRO 2.13.2,
для 3.5.6 её не указывайте.

В веб-мастере (быстрый старт) протоколы AmneziaWG 1.5 / 2.0 / 3.1 доступны без
GitHub-ключа: ядро `amneziawg-go` + `awg` при установке скачивается из этого
репозитория. Если ядро уже лежит в `/opt/kaskad-pro/bin`, оно берётся с диска.

После установки: `gokaskad` (меню), `sudo /opt/kaskad/bin/kaskadctl update check`,
`sudo /opt/kaskad/bin/kaskadctl version`.

Подробная пошаговая установка с картинками — в
[INSTALL-PANEL.md](INSTALL-PANEL.md). Что умеет панель — в [PANEL.md](PANEL.md).

## Полная очистка и переустановка

Если нужно снести Kaskad K-3 PRO полностью и поставить заново **без переустановки ОС**:

```bash
curl -fsSL https://raw.githubusercontent.com/r00t-man/Kaskad-K-3-PRO/main/cleanup-kaskad.sh -o /tmp/cleanup-kaskad.sh
sudo bash /tmp/cleanup-kaskad.sh
```

Подробности и флаги (`--yes`, `--remove-packages`, `--remove-sources`) — в
[CLEANUP.md](CLEANUP.md). ОС, SSH, сеть и другие службы остаются; сертификаты
Let's Encrypt по умолчанию сохраняются. После очистки — установка заново по
[INSTALL.md](INSTALL.md).

## Подробная инструкция

Вся пошаговая инструкция — установка, проверка портов, режимы, обновление,
диагностика, удаление, безопасность и остальные продукты — в файле
[INSTALL.md](INSTALL.md).

## Что ещё есть

- `offline-bundle/goInstaller/` — goInstaller 1.3.7;
- `offline-bundle/kaskad-pro-dev/` — Kaskad K-3 PRO 3.5.6;
- `offline-bundle/kaskad-pro-dev/assets/templates_catalog.json.gz` — каталог 33 467 шаблонов сайта-маскировки; панель и бот скачивают его из публичного зеркала без ключа, сами шаблоны — из их публичных GitHub-репозиториев;
- `offline-bundle/products/` — goVLESS pro, goTelegram pro, goDNS pro,
  goWARP pro, goAmnezia pro и бесплатные совместимые версии;
- `offline-bundle/update/` — raw-зеркало обновлений Kaskad;
- `offline-bundle/bin/goinstall` — локальный wrapper без обращений к GitHub.

Ядра AmneziaWG amd64/arm64 и `awg-quick` включены в комплект; их SHA-256 — в
`offline-bundle/manifests/amneziawg.tsv`.

## Документы

- [INSTALL-PANEL.md](INSTALL-PANEL.md) — пошаговая установка панели с картинками;
- [PANEL.md](PANEL.md) — назначение и возможности веб-панели;
- [CLI.md](CLI.md) — главное SSH-меню `gokaskad`;
- [HOSTING.md](HOSTING.md) — проверенные хостинги и домены;
- [INSTALL.md](INSTALL.md) — подробная инструкция по установке;
- [INSTALL-KASKAD.md](INSTALL-KASKAD.md) — краткая памятка по Kaskad;
- [INSTALL-BUNDLE.md](INSTALL-BUNDLE.md) — краткая памятка по комплекту;
- [CLEANUP.md](CLEANUP.md) — полная очистка без переустановки ОС и установка заново;
- [UPDATE-2026-12-27.md](UPDATE-2026-12-27.md) — что обновлено и проверено;
- `branding/README-BRANDING.md` — брендинг, ссылки и ограничения.
