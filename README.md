# Как пользоваться DroidForge 1.7

DroidForge открывает панель в браузере на твоём компьютере. Подключи Android-телефон по USB, чтобы посмотреть его характеристики, проверить доступные настройки и узнать, какие прошивки есть для его модели.

**[Скачать DroidForge 1.7.0 (.whl)](https://github.com/MihaNiZZm/DroidForge-downloads/releases/download/v1.7.0/droidforge-1.7.0-py3-none-any.whl)** · [SHA-256](https://github.com/MihaNiZZm/DroidForge-downloads/releases/download/v1.7.0/SHA256SUMS)

**[Скачать Monitor для Android (.apk)](https://github.com/MihaNiZZm/DroidForge-downloads/releases/tag/monitor-v0.13.0)**

[Windows](#windows) · [macOS](#macos) · [Linux](#linux) · [Работа в панели](#работа-в-панели) · [Помощь с подключением](#помощь-с-подключением)

## Что скачать

1. Создай папку `DroidForge` в своей домашней папке на компьютере.
2. Скачай в неё [пакет DroidForge 1.7.0 для Python](https://github.com/MihaNiZZm/DroidForge-downloads/releases/download/v1.7.0/droidforge-1.7.0-py3-none-any.whl). Это файл с расширением `.whl`. Оставь его как есть. [Релиз](https://github.com/MihaNiZZm/DroidForge-downloads/releases/tag/v1.7.0) · [SHA-256](https://github.com/MihaNiZZm/DroidForge-downloads/releases/download/v1.7.0/SHA256SUMS).
3. Скачай **Android SDK Platform Tools** для своей системы и распакуй папку `platform-tools` рядом с файлом `.whl`. Внутри должен быть файл `adb.exe` на Windows или `adb` на macOS и Linux. Это утилита, через которую DroidForge связывается с телефоном. Для установки DroidForge нужен Python **3.11 или новее**. [Скачать Platform Tools у Google](https://developer.android.com/tools/releases/platform-tools/#downloads).

## Подключи телефон

1. На Android открой **Настройки → О телефоне** и семь раз нажми **Номер сборки**. У Samsung этот пункт находится в **Сведения о ПО**, а у Xiaomi с MIUI или HyperOS нужно нажать **Версия MIUI** или **Версия ОС** соответственно. [Справка Android](https://developer.android.com/studio/debug/dev-options), [справка Xiaomi](https://www.mi.com/global/support/faq/details/KA-168765/).
2. В открывшемся меню **Для разработчиков** включи **Отладку по USB**. Сканирование и штатные настройки доступны даже с закрытым загрузчиком.
3. Подключи разблокированный телефон кабелем с передачей данных. На телефоне подтверди запрос **«Разрешить отладку по USB?»** для своего компьютера. [Описание запроса в справке Android](https://developer.android.com/studio/run/device#rsa).

## Windows

При необходимости установи [Python для Windows](https://www.python.org/downloads/windows/) и открой **PowerShell** из меню «Пуск». Выполни один раз:

```powershell
cd "$HOME\DroidForge"
py -3 --version
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install .\droidforge-1.7.0-py3-none-any.whl
```

Команда проверки должна показать Python 3.11 или новее. Если работает `python --version`, а команда `py` не находится, замени `py -3` на `python` в обоих местах. [Справка по запуску Python в Windows](https://docs.python.org/3/using/windows.html).

Для каждого запуска панели:

```powershell
cd "$HOME\DroidForge"
$env:Path = "$($PWD.Path)\platform-tools;$env:Path"
adb devices -l
.\.venv\Scripts\python.exe -m droidforge web --workspace .\projects
```

Если список ADB пуст, проверь [драйвер своего производителя](https://developer.android.com/studio/run/oem-usb). Если ADB пишет `device`, а в панели список пуст, см. [запасной способ](#телефон-виден-в-adb-а-в-панели-его-нет).

## macOS

При необходимости установи [Python для macOS](https://www.python.org/downloads/macos/) и открой приложение **Терминал**. Перейди к [командам для macOS и Linux](#команды-для-macos-и-linux).

## Linux

Установи Python 3.11 или новее с модулем `venv` из пакетов своего дистрибутива. В Debian или Ubuntu, где `python3` уже нужной версии, для установки модуля можно выполнить:

```bash
sudo apt install python3-venv
```

Открой терминал и перейди к [командам для macOS и Linux](#команды-для-macos-и-linux). Если ADB сообщает об ошибке доступа к USB, проверь права пользователя и правила `udev`. В Ubuntu пакет правил называется `android-sdk-platform-tools-common`. Если ADB просит добавить тебя в группу `plugdev`, после добавления выйди из сеанса и войди снова. [Инструкция Android для Linux](https://developer.android.com/studio/run/device#setting-up).

### Команды для macOS и Linux

Выполни один раз:

```bash
cd "$HOME/DroidForge"
python3 --version
python3 -m venv .venv
.venv/bin/python -m pip install ./droidforge-1.7.0-py3-none-any.whl
```

Для каждого запуска панели:

```bash
cd "$HOME/DroidForge"
export PATH="$PWD/platform-tools:$PATH"
adb devices -l
.venv/bin/python -m droidforge web --workspace ./projects
```

## Работа в панели

После запуска терминал напечатает адрес вида `http://127.0.0.1:…/`. Открой **напечатанный адрес целиком** в браузере на этом компьютере. Терминал оставь открытым. Чтобы завершить работу панели, нажми **Ctrl+C** в терминале.

### Просканировать телефон

1. Выбери телефон в списке **Подключение по USB** и нажми **Сканировать**. Если видишь несколько устройств, ориентируйся на название и USB-порт.
2. Открой **Профиль**, чтобы посмотреть характеристики и сборку Android. В разделе **Что попробовать** будут рекомендации на основе того, что показал скан.
3. Чтобы вернуться к результату позже, открой **Сохранённые сканы**. После смены прошивки сделай свежий скан.

### Изменить настройку и вернуть её обратно

Попробуй уменьшить тайм-аут экрана, если он сейчас больше минуты.

1. В **Настройки Android** укажи `60` в поле тайм-аута и нажми **Сохранить конфиг**. Поле принимает секунды. В конфиге хранится желаемое значение, а запись на телефон выполняется на следующих шагах.
2. Нажми **Проверить на телефоне** и сравни столбцы **Сейчас** и **После**. Отметь подтверждение и нажми **Применить**.
3. Чтобы отменить изменение, открой тот же сохранённый скан, подключи этот телефон и нажми **Восстановить** после подтверждения. Для следующей серии изменений создай новый скан.

Также доступен масштаб анимаций. Для поддерживаемой сборки Mi 9T есть отдельный редактор `config.yaml` для патчей. Чтобы добавить поддержку YAML, в команде установки допиши `[yaml]` сразу после имени файла `.whl` и возьми путь целиком в кавычки.

### Подготовить файлы прошивки

1. Открой **Прошивки → Искать сборки**. DroidForge ищет по кодовому имени, а статус модели сообщает, есть ли точный номер в списке поддержки. Статус загрузчика показан отдельно.
2. Нажми **Подготовка** рядом со сборкой. Сверь номер модели, регион и требования к исходной прошивке. Если вариант не подтверждён, проверь номер в настройках или на маркировке телефона и сравни его с документацией проекта.
3. Если доступна кнопка **Скачать и сверить SHA-256**, мастер сохранит на ПК файлы, совпавшие с контрольными суммами каталога. Если для какого-то файла нужно ручное скачивание, он будет указан отдельно. Скачать комплект можно без запуска установки.
4. Для установки сохрани важные данные, открой **Официальная инструкция проекта** и пройди её шаги вручную. Разблокировка и первая установка могут потребовать сброса с удалением данных.

В каталоге `projects` лежат сканы, конфиги и файлы отката. Проверенные комплекты доступны в **Прошивки → Сохранённые комплекты**. Путь к файлам мастер покажет после загрузки. Сохрани папку `projects`, если переносишь приложение на другой компьютер.

### Получить отчёт по батарее

Установи [DroidForge Monitor для Android 11 и новее](https://github.com/MihaNiZZm/DroidForge-downloads/releases/tag/monitor-v0.13.0) и сними замер без кабеля и зарядного устройства. Останови его перед подключением питания, нажми **Экспортировать JSON** и скопируй файл на компьютер. Для примеров ниже положи его в папку `DroidForge` под именем `night.json`.

Из папки `DroidForge` в Windows:

```powershell
.\.venv\Scripts\python.exe -m pip install tzdata
.\.venv\Scripts\python.exe -m droidforge monitor analyze .\night.json --timezone UTC --html .\night.html
```

В Windows пакет `tzdata` добавляет базу часовых поясов для Python. [Документация Python о часовых поясах](https://docs.python.org/3/library/zoneinfo.html#data-sources).

В macOS и Linux:

```bash
.venv/bin/python -m droidforge monitor analyze ./night.json --timezone UTC --html ./night.html
```

Открой получившийся `night.html` в браузере. Команды выше анализируют весь сеанс, а время на графике указано в UTC. Чтобы посмотреть параметры отчёта, вызови `monitor analyze --help` вместо команды анализа. APK Monitor устанавливается отдельно.

## Помощь с подключением

Проверь строку своего телефона в выводе `adb devices -l`.

| Что видно | Что сделать |
| --- | --- |
| `adb` не найден | Вернись в папку `DroidForge`, проверь, что внутри `platform-tools` есть `adb`, и повтори команду добавления в `PATH` из инструкции для своей ОС. |
| Список пуст | Проверь кабель с передачей данных, попробуй другой USB-порт и разблокируй телефон. На Windows проверь драйвер, на Linux проверь правила `udev`. |
| `unauthorized` | Разблокируй телефон и подтверди запрос отладки. Если его нет, переподключи кабель и проверь переключатель USB-отладки. |
| `offline` | Разблокируй телефон, переподключи кабель и снова проверь список. |
| `device`, есть `usb:` и `transport_id:` | Нажми **Обновить список** в панели. |
| `device`, но нет `usb:` | См. следующий раздел. |

### Телефон виден в ADB, а в панели его нет

Для выбора телефона DroidForge 1.7 использует пометку `usb:` из ADB. Её наличие зависит от того, как ADB работает с USB. [Справочник ADB](https://android.googlesource.com/platform/packages/modules/adb/+/HEAD/docs/user/adb.1.md).

**macOS и Linux.** Попробуй перезапустить ADB в режиме совместимости с прежним способом USB-подключения. Сначала заверши активные операции с телефонами и останови панель. Затем в том же терминале выполни команды и запусти панель снова. [Параметр ADB_LIBUSB](https://android.googlesource.com/platform/packages/modules/adb/+/HEAD/docs/user/adb.1.md), [параметр ADB_USB_LEGACY](https://developer.android.com/tools/releases/platform-tools/#3703_november_2026).

```bash
adb kill-server
export ADB_LIBUSB=0
export ADB_USB_LEGACY=1
adb start-server
adb devices -l
```

**Windows.** Если в строке телефона по-прежнему нет `usb:`, можно прочитать профиль через терминал. Оставь подключённым один Android-телефон и выполни:

```powershell
adb -d get-state
.\.venv\Scripts\python.exe -m droidforge detect --extended
.\.venv\Scripts\python.exe -m droidforge capabilities
```

Команды дадут профиль и оценку возможностей по USB. То же можно сделать на macOS или Linux, заменив `.\.venv\Scripts\python.exe` на `.venv/bin/python`. Для сохранённого проекта в терминале можно посмотреть команды через `project --help`. Интерактивный каталог и мастер подготовки входят в основную веб-панель.
