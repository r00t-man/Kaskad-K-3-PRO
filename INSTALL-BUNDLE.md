# Установка комплекта Kaskad K-3 PRO

Актуальная подробная инструкция: **[INSTALL.md](INSTALL.md)**.

Кратко (Kaskad K-3 PRO 3.5.6, ветка `dev`):

```bash
sudo git clone --depth 1 --branch main \
  https://github.com/r00t-man/Kaskad-K-3-PRO.git /opt/kaskad-srv
LOCAL=/opt/kaskad-srv/offline-bundle/bin/goinstall
sudo env GOINST_LANG=ru "$LOCAL" --check gokaskad
sudo env GOINST_LANG=ru "$LOCAL" --install gokaskad dev
```

Все продукты, режимы, обновление, диагностика и безопасность — в
[INSTALL.md](INSTALL.md). GitHub-токен не требуется.
