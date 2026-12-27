# Honest VPN / goKaskad Pro — комплект установки

Публичное зеркало goInstaller и продуктов серии go. Актуально на 2026-12-27:
**goKaskad Pro 3.5.6** (ветка `dev`), goInstaller 1.3.7 и свежие снимки остальных
продуктов.

**GitHub-токен не нужен.** Установка и обновление идут из этого публичного
репозитория; ядра AmneziaWG для Kaskad лежат в `offline-bundle/kaskad-pro-dev/bin/`.

## Установить goKaskad Pro 3.5.6

Выполняйте от `root` (или через `sudo`) на Ubuntu 24.04 / Debian 12–13:

```bash
sudo git clone --depth 1 --branch main \
  https://github.com/r00t-man/srv.git /opt/antenka/honest-vpn

LOCAL=/opt/antenka/honest-vpn/offline-bundle/bin/goinstall
sudo env GOINST_LANG=ru "$LOCAL" --check gokaskad
sudo env GOINST_LANG=ru "$LOCAL" --install gokaskad dev
```

Ветка `dev` — это Kaskad PRO 3.5.6. Ветка `main` — старый Kaskad PRO 2.13.2,
для 3.5.6 её не указывайте.

В веб-мастере (быстрый старт) протоколы AmneziaWG 1.5 / 2.0 / 3.1 доступны без
GitHub-ключа: ядро `amneziawg-go` + `awg` при установке скачивается из этого
репозитория. Если ядро уже лежит в `/opt/kaskad-pro/bin`, оно берётся с диска.

После установки: `gokaskad` (меню), `sudo /opt/kaskad/bin/kaskadctl update check`,
`sudo /opt/kaskad/bin/kaskadctl version`.

## Подробная инструкция

Вся пошаговая инструкция — установка, проверка портов, режимы, обновление,
диагностика, удаление, безопасность и остальные продукты — в файле
[INSTALL.md](INSTALL.md).

## Что ещё есть

- `offline-bundle/goInstaller/` — goInstaller 1.3.7;
- `offline-bundle/kaskad-pro-dev/` — goKaskad Pro 3.5.6;
- `offline-bundle/products/` — goVLESS pro, goTelegram pro, goDNS pro,
  goWARP pro, goAmnezia pro и бесплатные совместимые версии;
- `offline-bundle/update/` — raw-зеркало обновлений Kaskad;
- `offline-bundle/bin/goinstall` — локальный wrapper без обращений к GitHub.

Ядра AmneziaWG amd64/arm64 и `awg-quick` включены в комплект; их SHA-256 — в
`offline-bundle/manifests/amneziawg.tsv`.

## Документы

- [INSTALL.md](INSTALL.md) — подробная инструкция по установке;
- [INSTALL-KASKAD-HONEST-VPN.md](INSTALL-KASKAD-HONEST-VPN.md) — краткая памятка по Kaskad;
- [INSTALL-HONEST-VPN.md](INSTALL-HONEST-VPN.md) — краткая памятка по комплекту;
- [UPDATE-2026-12-27.md](UPDATE-2026-12-27.md) — что обновлено и проверено;
- `branding/README-BRANDING.md` — брендинг, ссылки и ограничения.

## Ссылки

- Поддержка: [@Honest_vpn_8_bot](https://t.me/Honest_vpn_8_bot)
- Статус и важные ссылки: <https://status.h0nest.men/>
