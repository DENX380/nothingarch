# NothingArch 3.5

<p align="center">
  <a href="README.md">English</a> · <b>Русский</b>
</p>

Операционная система и окружение рабочего стола на базе **Arch Linux** и **Hyprland (Wayland)** в стиле **Nothing OS 3.0 + Liquid Glass** с оптимизацией в том числе для слабых ПК.

<p align="center">
  <img src="docs/screenshots/desktop.png" alt="NothingArch 3.5 Desktop" width="100%" />
</p>

## Галерея

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/monochrome.png" alt="Аналоговые часы и Монохром 09" />
      <br /><sub><b>Аналоговый циферблат, круглый календарь и «09 Монохром»</b></sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/widgets-stacked.png" alt="Вертикальные часы и 7-точечный календарь" />
      <br /><sub><b>Вертикальные часы Nothing 3.0 и 7-точечный календарь</b></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/widgets-dune-pill.png" alt="Капсульные часы и обои Дюна" />
      <br /><sub><b>Капсульные часы, винил-плеер, кольца активности и «10 Дюна»</b></sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/settings-widgets.png" alt="Выбор стилей часов и виджетов" />
      <br /><sub><b>Настройки часов и вариаций виджетов Nothing OS</b></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/control-center.png" alt="Центр управления" />
      <br /><sub><b>Центр управления (Super + A)</b></sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/settings-animations.png" alt="Настройки анимаций" />
      <br /><sub><b>Настройки анимаций и режим для слабых ПК</b></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/settings-appearance.png" alt="Внешний вид и акценты" />
      <br /><sub><b>Готовые образы и 9 цветовых акцентов</b></sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/terminal.png" alt="Терминал Foot и Fastfetch" />
      <br /><sub><b>Терминал Foot, Zsh, Starship и Glyph Fastfetch</b></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/files.png" alt="Файлы Nautilus" />
      <br /><sub><b>Файловый менеджер (Nautilus GTK4)</b></sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/store.png" alt="Магазин приложений" />
      <br /><sub><b>Магазин приложений (Arch Repo + Flathub + виджеты)</b></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/launcher.png" alt="Лаунчер Rofi" />
      <br /><sub><b>Лаунчер приложений (Rofi)</b></sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/powermenu.png" alt="Меню питания" />
      <br /><sub><b>Меню питания (Super + Shift + E)</b></sub>
    </td>
  </tr>
</table>

## Быстрая установка на Arch Linux (одной командой)

Выполните от обычного пользователя с правами `sudo`:

```bash
curl -fsSL https://raw.githubusercontent.com/DENX380/nothingarch/main/install.sh | bash
```

Для слабых ПК (2–4 ГБ ОЗУ, без QEMU, Ollama, scrcpy и KDE Connect, с включённым облегчённым режимом):

```bash
curl -fsSL https://raw.githubusercontent.com/DENX380/nothingarch/main/install.sh | bash -s -- --lite
```

Установщик автоматически сохраняет резервную копию ваших старых конфигов в `~/.nothingarch-backup-*`.

---

## Сборка загрузочного Live ISO

### 1. Через Docker (Windows / Linux / macOS)

```powershell
.\scripts\build-docker.ps1
```

```bash
./scripts/build-docker.sh
```

### 2. Нативно на Arch Linux

```bash
sudo pacman -S --needed archiso grub freetype2 dosfstools mtools squashfs-tools libisoburn rsync openssl python python-pillow python-numpy
sudo ./scripts/build-iso.sh
```

Готовый `.iso` появится в папке `out/`. На Live ISO запустите `sudo nothingarch-install` для установки на диск (UEFI GPT или BIOS MBR, `ext4` или `btrfs`).

> Шаблон GitHub Actions для облачной сборки ISO находится в [`scripts/build-iso.workflow.yml`](scripts/build-iso.workflow.yml).

---

## Основные возможности

- **Hyprland + Waybar + Rofi + SwayNC + Foot + Nautilus** — единая синхронизированная тема (тёмная и светлая).
- **Часы и виджеты Nothing OS 3.0 (`nothing-widgets`)**:
  - **5 стилей часов**: *Nothing 3.0*, *Аналоговый циферблат Cairo*, *Вертикальные*, *Стеклянная капсула* и опциональный *Точечный Doto*.
  - **Вариации виджетов**: Календарь (*Карточка / Круг / 7-точечная неделя*), Подключение (*Круглые кнопки / Пилюли / Минимализм*), Медиаплеер (*Винил / Карточка / Капсула*), Активность (*Кольца / Шкала / Строка*).
- **Настройки (`nothing-settings`)**:
  - 4 готовых образа (*Nothing Классика*, *macOS Светлый*, *OLED Ночь*, *Лёгкий для слабых ПК*).
  - 9 цветовых акцентов, стиль и толщина рамок окон, прозрачность, размер дока и экспорт/импорт профиля в JSON.
  - Отдельная вкладка **«Анимации»**: пресеты физики (`Пружины macOS` / `Быстрые` / `Плавные` / `Минимум`), скорость 50–200%, стиль открытия окон и переключения рабочих столов, облегчённый режим.
  - **12 коллекций обоев** (тёмная и светлая версии, 24 файла) + загрузка своего фото.
- **Центр управления (`Super + A`)**: Wi-Fi, Bluetooth, звук/яркость/микрофон, профили питания, масштаб экрана, снимок области, буфер обмена и «Не беспокоить».
- **Оптимизация для слабых ПК**: ZRAM (`zstd`, `min(ram, 8192)`), `vm.swappiness=100`, `udev`-правила планировщиков I/O (`none` / `mq-deadline` / `bfq`), запуск фоновых служб экосистемы только по требованию, ~985 МБ ОЗУ в простое.
- **Встроенные приложения (GTK4)**: Настройки, Магазин приложений (`pacman` / `Flathub` / конструктор виджетов), Glyph Connect, Sing-Box VPN, VM Studio (KVM/QEMU), ИИ-агент ОС (локальный Ollama и облачные API), Мастер драйверов.
- **Полный брендированный стек загрузки**: GRUB → Plymouth → SDDM (Qt6 QML).

---

## Горячие клавиши

| Комбинация | Действие |
| :--- | :--- |
| `Super + Space` / `Super + D` | Поиск и запуск приложений (Rofi) |
| `Super + Return` | Терминал (`foot` + `zsh` + `starship`) |
| `Super + E` | Файлы (`nautilus`) |
| `Super + B` | Браузер (`firefox`) |
| `Super + A` | Центр управления |
| `Super + ,` | Настройки |
| `Super + S` | Магазин приложений |
| `Super + G` | Glyph Connect |
| `Super + U` | VPN |
| `Super + I` | ИИ-агент ОС |
| `Super + Shift + D` | Режим перемещения виджетов |
| `Super + Shift + T` | Переключить тёмную / светлую тему |
| `Super + Shift + W` | Следующие обои |
| `Super + V` | История буфера обмена (`cliphist`) |
| `Super + Shift + S` / `Print` | Снимок выделенной области |
| `Super + L` | Блокировка экрана (`hyprlock`) |
| `Super + Shift + E` | Меню питания |
| `Super + Q` | Закрыть окно |
| `Alt + Shift` | Переключение раскладки US / RU |

## Учётные данные Live ISO

Пользователь `live`, пароль `nothing` (после установки через `nothingarch-install` учётная запись `live` и автологин удаляются).
