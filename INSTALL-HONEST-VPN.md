# Установка комплекта Honest VPN

Актуальная подробная инструкция: **[INSTALL.md](INSTALL.md)**.

Кратко (goKaskad Pro 3.5.6, ветка `dev`):

```bash
sudo git clone --depth 1 --branch main \
  https://github.com/r00t-man/srv.git /opt/antenka/honest-vpn
LOCAL=/opt/antenka/honest-vpn/offline-bundle/bin/goinstall
sudo env GOINST_LANG=ru "$LOCAL" --check gokaskad
sudo env GOINST_LANG=ru "$LOCAL" --install gokaskad dev
```

Все продукты, режимы, обновление, диагностика и безопасность — в
[INSTALL.md](INSTALL.md). GitHub-токен не требуется.
