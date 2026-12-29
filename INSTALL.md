# Установка продуктов серии go и Kaskad K-3 PRO 3.5.6

Обновлено: 2026-12-29. Репозиторий: <https://github.com/r00t-man/Kaskad-K-3-PRO> (прежний `r00t-man/srv` — legacy).

Последняя версия **Kaskad K-3 PRO 3** на момент публикации — **3.5.6** (ветка `dev`).
В комплекте также goInstaller 1.3.7 и актуальные снимки остальных продуктов.

Пошаговая установка с картинками — [INSTALL-PANEL.md](INSTALL-PANEL.md); описание
разделов и возможностей панели — [PANEL.md](PANEL.md).

## Самое главное: Kaskad K-3 PRO 3.5.6

Выполняйте от `root` (или с `sudo`) на Ubuntu 24.04 / Debian 12–13:

```bash
sudo git clone --depth 1 --branch main \
  https://github.com/r00t-man/Kaskad-K-3-PRO.git /opt/kaskad-srv

LOCAL=/opt/kaskad-srv/offline-bundle/bin/goinstall
sudo env GOINST_LANG=ru "$LOCAL" --check gokaskad
sudo env GOINST_LANG=ru "$LOCAL" --install gokaskad dev
```

`dev` — это и есть Kaskad K-3 PRO 3.5.6. Ветка `main` относится к старому Kaskad PRO 2
(2.13.2); для 3.5.6 её указывать не нужно.

Если каталог уже есть, вместо `git clone`:

```bash
sudo git -C /opt/kaskad-srv pull --ff-only origin main
```

Подробные шаги — ниже.

## 1. Что лежит в репозитории

`r00t-man/Kaskad-K-3-PRO` — публичное зеркало установщика и продуктов Kaskad K-3 PRO:

- `offline-bundle/goInstaller/` — goInstaller 1.3.7;
- `offline-bundle/kaskad-pro-dev/` — Kaskad K-3 PRO 3.5.6 (ветка `dev`);
- `offline-bundle/kaskad-pro-dev/assets/templates_catalog.json.gz` — каталог шаблонов сайта-маскировки; панель и бот берут его из публичного зеркала без ключа GitHub;
- `offline-bundle/products/` — goVLESS pro, goTelegram pro, goDNS pro, goWARP pro,
  goAmnezia pro, а также бесплатные совместимые `kaskad`, `govless-lite-version`,
  `gotelegram_mtproxy`;
- `offline-bundle/update/` — raw-зеркало самообновления Kaskad (`main`, `test`, `dev`,
  откат `v2.13`);
- `offline-bundle/bin/goinstall` — wrapper локального комплекта.

GitHub-токен для установки и обновления **не нужен**. Публичные файлы репозитория
читаются анонимно. Ядра AmneziaWG для Kaskad лежат в `offline-bundle/kaskad-pro-dev/bin/`.

## 2. Требования и предупреждения

- root-доступ или рабочий `sudo`;
- Ubuntu 24.04 / Debian 12–13 (рекомендуется) или Ubuntu 26.04; архитектура
  amd64/x86_64 или arm64/aarch64;
- публичный IPv4; открытые порты, которые нужны выбранному продукту;
- домен и DNS-запись — если продукт будет использовать сайт/сертификат Let's Encrypt;
- доступ к apt и внешним ресурсам во время установки: wrapper не ходит на GitHub за
  исходниками и ядрами, но пакеты apt, Docker-образы, Xray, сертификаты и т. п.
  могут скачиваться штатными установщиками;
- для шлюза Kaskad 3 (телефоны/роутеры) — KVM/выделенный сервер, а не OpenVZ/LXC;
- перед установкой сделайте резервную копию `/etc/kaskad`, `/opt/kaskad`, правил
  nftables/iptables, если продукт уже стоит.

Kaskad 3 меняет систему: ставит пакеты (`qrencode`, `jq`, `curl`, `procps`,
`python3`, `nftables` при необходимости), включает `ip_forward` и BBR через
`/etc/sysctl.d/90-kaskad-tuning.conf`, создаёт `/opt/kaskad`, `/etc/kaskad` и службы
`kaskad-*`. На рабочем сервере с nginx/xray/Docker сначала выполните `--check`.

## 3. Скачать или обновить комплект

```bash
sudo git clone --depth 1 --branch main \
  https://github.com/r00t-man/Kaskad-K-3-PRO.git /opt/kaskad-srv
```

Если `/opt/kaskad-srv` уже существует:

```bash
sudo git -C /opt/kaskad-srv pull --ff-only origin main
```

Проверьте коммит и версию:

```bash
git -C /opt/kaskad-srv log -1 --oneline
grep '^KASKAD_VERSION=' /opt/kaskad-srv/offline-bundle/kaskad-pro-dev/install.sh
```

Ожидается `KASKAD_VERSION="3.5.6"`. Проверить целостность комплекта:

```bash
cd /opt/kaskad-srv
sudo sha256sum -c SHA256SUMS
```

## 4. Wrapper вместо прямого запуска

Используйте именно `offline-bundle/bin/goinstall`:

```bash
LOCAL=/opt/kaskad-srv/offline-bundle/bin/goinstall
```

Wrapper выставляет локальные источники для всех шести pro-продуктов, а также:

- `GOINST_NO_NET=1` — goInstaller не спрашивает GitHub о версиях и не качает исходники;
- `GOINST_NO_SELF_INSTALL=1` — не ставит глобальную команду `goinstall`;
- `KASKAD_SRC_DIR` и `KASKAD_AWG_ROOTS` — локальные исходники и ядра Kaskad;
- `KASKAD_OFFLINE=1`, `EGRESS_AWG_NO_NET=1` — во время установки Kaskad не ходит в сеть
  за ядрами AmneziaWG.

Не запускайте `install.sh` напрямую, если не уверены: wrapper уже передаёт ему
правильные переменные и выбирает ветку `dev` для Kaskad.

## 5. Проверка сервера до установки

```bash
sudo env GOINST_LANG=ru "$LOCAL" --list
sudo env GOINST_LANG=ru "$LOCAL" --ports
sudo env GOINST_LANG=ru "$LOCAL" --check gokaskad
```

Для других продуктов проверяйте их id и режим:

```bash
sudo env GOINST_LANG=ru "$LOCAL" --check govless pro
sudo env GOINST_LANG=ru "$LOCAL" --check gotelegram pro
sudo env GOINST_LANG=ru "$LOCAL" --check godns
sudo env GOINST_LANG=ru "$LOCAL" --check gowarp
sudo env GOINST_LANG=ru "$LOCAL" --check goamnezia pro
```

Коды `--check`: `0` — препятствий нет, `1` — есть препятствие, `2` — только замечания.
Если занят `443/tcp`, goVLESS pro не встанет (ему 443 нужен жёстко), а Kaskad 3 может
поставить VLESS шлюза на 8443 или работать без сайта/домена. Читайте вывод проверки.

## 6. Kaskad K-3 PRO 3.5.6 — подробно

### 6.1. Версия и ветка

- `dev` — Kaskad K-3 PRO 3, сейчас **3.5.6**;
- `main` — старый Kaskad PRO 2.13.2;
- `test` — промежуточная ветка 3.3.7.28.

Для последней версии используйте только `dev`. Wrapper уже задаёт
`GOINST_REF_gokaskad=dev`, но в команде ветку лучше указать явно.

### 6.2. Установка

```bash
sudo env GOINST_LANG=ru "$LOCAL" --install gokaskad dev
```

В веб-мастере (быстрый старт) протоколы **AmneziaWG 1.5 / 2.0 / 3.1** доступны без
GitHub-ключа: при установке протокола ядро `amneziawg-go` + `awg` скачивается из
публичного `r00t-man/Kaskad-K-3-PRO`. Если ядро уже лежит в `/opt/kaskad-pro/bin`, оно берётся с
диска. Сообщение «Недоступно: нет ядра AmneziaWG и ключа GitHub» больше не появляется.

Установщик спросит язык/часовой пояс, может предложить быстрый старт в браузере или
классический SSH-мастер и настройку шлюза для телефонов/роутеров. Можно выбрать
удобный вариант или пропустить его и настроить позже через `gokaskad`.

Для неинтерактивного запуска (SSH без tty, скрипт) закройте stdin:

```bash
sudo env GOINST_LANG=ru KASKAD_LANG=ru "$LOCAL" --install gokaskad dev </dev/null
```

После такого запуска продукт установлен, но мастер настройки не пройден — запустите
`gokaskad` и настройте каскад/шлюз вручную.

### 6.3. Проверка установки

```bash
gokaskad
sudo /opt/kaskad/bin/kaskadctl version
sudo /opt/kaskad/bin/kaskadctl net status
sudo /opt/kaskad/bin/kaskadctl gw status
sudo env GOINST_LANG=ru "$LOCAL" --list
```

`kaskadctl gw status` покажет, что шлюз выключен, если вы его ещё не настраивали, —
это нормально. Проверка обновлений без токена:

```bash
sudo /opt/kaskad/bin/kaskadctl update check
sudo env -u GH_TOKEN -u GITHUB_TOKEN -u GITHUB_PAT \
  /opt/kaskad/bin/gokaskad --update-check
```

Ожидается JSON вида
`{"ok":true,"current":"3.5.6","latest":"3.5.6","branch":"dev",...}`.

### 6.4. Что настроить после установки

В `gokaskad`:

- `1`–`4` — добавить каскад: AmneziaWG/WireGuard (UDP), VLESS/XRay (TCP),
  TProxy/MTProto, кастомное правило;
- `5` — активные правила;
- `7` — мониторинг и алерты в Telegram;
- `8` — Telegram-бот: токен, Chat ID, запуск;
- `11` — обновление продукта и смена языка;
- `17` — шлюз для телефонов и роутеров;
- `18` — веб-панель;
- `20` — быстрая настройка в браузере;
- `21` — поиск неполадок;
- `15` — полное удаление Kaskad K-3 PRO.

Быстрый старт в браузере (если пропустили при установке):

```bash
sudo /opt/kaskad/bin/kaskadctl setup start
sudo /opt/kaskad/bin/kaskadctl setup link
sudo /opt/kaskad/bin/kaskadctl setup status
```

Шлюз для телефонов/роутеров (после выбора соответствующего режима в меню 17):

```bash
sudo /opt/kaskad/bin/kaskadctl gw status
sudo /opt/kaskad/bin/kaskadctl gw enable
sudo /opt/kaskad/bin/kaskadctl gw host
sudo /opt/kaskad/bin/kaskadctl gw check
```

Полностью локальные ядра AmneziaWG (необязательно; без этого Kaskad возьмёт их из
публичного `r00t-man/Kaskad-K-3-PRO` без токена):

```bash
sudo mkdir -p /opt/kaskad-pro
sudo cp -a /opt/kaskad-srv/offline-bundle/kaskad-pro-dev/bin /opt/kaskad-pro/
```

Модуль ядра AmneziaWG (DKMS) — это **ускоритель**: интерфейсы AmneziaWG в ядре.
Для работы протоколов он не обязателен; веб-мастер может установить пользовательские
ядра (`amneziawg-go` + `awg`) сам. Проверить/собрать модуль можно отдельно:

```bash
sudo /opt/kaskad/bin/kaskadctl gw accel status
sudo /opt/kaskad/bin/kaskadctl gw accel on
sudo /opt/kaskad/bin/kaskadctl gw accel off
```

### 6.5. Обновление

Штатное самообновление Kaskad (без GitHub-токена):

```bash
sudo /opt/kaskad/bin/kaskadctl update check
sudo /opt/kaskad/bin/kaskadctl update run
```

Или в меню `gokaskad` — пункт `11`. Обновление тянет файлы из публичного
`r00t-man/Kaskad-K-3-PRO/offline-bundle/update/dev/`. На 2026-12-27 проверено: 3.5.5 → 3.5.6
без `GH_TOKEN`/`GITHUB_PAT`.

Альтернатива — обновить локальный комплект и переустановить:

```bash
sudo git -C /opt/kaskad-srv pull --ff-only origin main
grep '^KASKAD_VERSION=' /opt/kaskad-srv/offline-bundle/kaskad-pro-dev/install.sh
sudo env GOINST_LANG=ru "$LOCAL" --install gokaskad dev
```

Не используйте старые команды вида `curl -H "Authorization: token ..." 
raw.githubusercontent.com/r00t-man/Kaskad-K-3-PRO/...` — для этой сборки они не нужны.

## Полная очистка без переустановки ОС

Чтобы удалить Kaskad K-3 PRO полностью и поставить заново, не переустанавливая ОС,
используйте [cleanup-kaskad.sh](cleanup-kaskad.sh):

```bash
curl -fsSL https://raw.githubusercontent.com/r00t-man/Kaskad-K-3-PRO/main/cleanup-kaskad.sh -o /tmp/cleanup-kaskad.sh
sudo bash /tmp/cleanup-kaskad.sh
```

Или меню `gokaskad` → **15**. Подробно — в [CLEANUP.md](CLEANUP.md): что удаляется,
что остаётся (ОС, SSH, сеть, сертификаты), флаги `--remove-packages` и `--remove-sources`,
и команды установки заново.

## 7. Остальные продукты

Все команды используют локальный wrapper. Перед установкой удобно выполнить
`--check <id> [режим]`.

| Продукт | id | Режимы | Ветка | Установка |
|---|---|---|---|---|
| goVLESS pro | `govless` | `pro`, `lite` | `main` | `sudo env GOINST_LANG=ru "$LOCAL" --install govless pro main` |
| goTelegram pro | `gotelegram` | `pro`, `lite` | `main` | `sudo env GOINST_LANG=ru "$LOCAL" --install gotelegram pro main` |
| goDNS pro | `godns` | без режима | `main` | `sudo env GOINST_LANG=ru "$LOCAL" --install godns main` |
| Kaskad K-3 PRO | `gokaskad` | без режима | `dev` | `sudo env GOINST_LANG=ru "$LOCAL" --install gokaskad dev` |
| goWARP pro | `gowarp` | без режима | `main` | см. ниже (нужен `GOWARP_KEY`) |
| goAmnezia pro | `goamnezia` | `lazy`, `pro`, `lite_site`, `lite` | `main` | `sudo env GOINST_LANG=ru "$LOCAL" --install goamnezia pro main` |

Для Lite замените `pro` на `lite` у `govless` и `gotelegram`. У goAmnezia `lite_site`
— «Semi-pro», `lazy` — ленивый pro с доменом и числом ключей. Пример:

```bash
sudo env GOINST_LANG=ru \
  GOINST_LAZY_DOMAIN=vpn.example.com GOINST_LAZY_KEYS=10 \
  "$LOCAL" --install goamnezia lazy main
```

goWARP pro требует лицензионный ключ. Не сохраняйте его в файлы, историю и чат:

```bash
read -rsp 'GOWARP_KEY: ' GOWARP_KEY; echo
sudo env GOWARP_KEY="$GOWARP_KEY" GOINST_LANG=ru \
  "$LOCAL" --install gowarp main
unset GOWARP_KEY
```

Бесплатные совместимые версии (`kaskad`, `govless-lite-version`,
`gotelegram_mtproxy`) лежат в `offline-bundle/products/`; они нужны для распознавания
уже установленных бесплатных версий при переходе на pro. Основной путь — pro-продукты
через goInstaller.

## 8. Если ставите несколько продуктов

- Ставьте продукты по одному; после каждого проверяйте `--list`, `--ports` и `--check`.
- goInstaller сам предупредит, если продукты делят порты (например, 443, 10808/10851
  прокси для API Telegram). Не включайте два конкурирующих прокси на одних портах.
- Kaskad 3 может стоять рядом с goVLESS pro, но VLESS-шлюз Kaskad тогда уходит на 8443
  или не включается; следуйте подсказкам проверки.
- Бесплатный `kaskad`/`govless-lite-version` перед установкой pro лучше не запускать
  одновременно.

## 9. Обновление комплекта и диагностика

Обновить снимки установщика/продуктов:

```bash
sudo git -C /opt/kaskad-srv pull --ff-only origin main
grep '^KASKAD_VERSION=' /opt/kaskad-srv/offline-bundle/kaskad-pro-dev/install.sh
```

Для Kaskad дополнительно проверьте штатное обновление:

```bash
sudo /opt/kaskad/bin/kaskadctl update check
sudo /opt/kaskad/bin/kaskadctl update run
```

Диагностика:

```bash
sudo env GOINST_LANG=ru "$LOCAL" --list
sudo env GOINST_LANG=ru "$LOCAL" --ports
sudo /opt/kaskad/bin/kaskadctl net status
sudo /opt/kaskad/bin/kaskadctl gw status
sudo journalctl -u 'kaskad-gw-*' -n 50 --no-pager
sudo tail -n 50 /var/log/kaskad.log
sudo systemctl --failed --no-pager
```

При обращении в поддержку не прикладывайте PAT, токен Telegram-бота, приватные ключи,
пользовательские VPN-конфиги и файлы `/etc/kaskad`/`/etc/xray`/`/etc/wireguard` без
предварительной очистки секретов.

## 10. Безопасность и лицензия

- GitHub-токен/ PAT для этой сборки не требуется. Не записывайте токены в команды,
  историю shell, репозиторий или общий чат. Если старый PAT использовался ранее —
  отзовите его.
- `/etc/kaskad/config` содержит токен Telegram-бота и настройки продукта; права
  доступа к нему должны быть только у root.
- Исходная лицензия Kaskad PRO: «Для частного использования. Распространение запрещено.»
  Публикация в `r00t-man/Kaskad-K-3-PRO` — решение владельца репозитория.

## Полезные ссылки

- Репозиторий: <https://github.com/r00t-man/Kaskad-K-3-PRO>
