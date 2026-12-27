# goKaskad Pro 3.5.6 — установка

Актуальная подробная инструкция по Kaskad и остальным продуктам: **[INSTALL.md](INSTALL.md)**
(раздел «goKaskad Pro 3.5.6 — подробно»).

Кратко:

```bash
sudo git clone --depth 1 --branch main \
  https://github.com/r00t-man/srv.git /opt/antenka/honest-vpn
LOCAL=/opt/antenka/honest-vpn/offline-bundle/bin/goinstall
sudo env GOINST_LANG=ru "$LOCAL" --check gokaskad
sudo env GOINST_LANG=ru "$LOCAL" --install gokaskad dev
```

- `dev` — Kaskad PRO 3.5.6; `main` — старый Kaskad PRO 2.13.2.
- Обновление без токена: `sudo /opt/kaskad/bin/kaskadctl update check` и
  `sudo /opt/kaskad/bin/kaskadctl update run`.
- Требования, шлюз, быстрый старт, меню, диагностика и удаление — в [INSTALL.md](INSTALL.md).
