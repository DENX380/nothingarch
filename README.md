# NothingArch 3.5

Операционная система и окружение рабочего стола на базе **Arch Linux** и **Hyprland (Wayland)** в стиле **Nothing OS + Liquid Glass**.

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

### 1. Через GitHub Actions (в облаке)
1. Откройте вкладку **Actions → Build NothingArch ISO → Run workflow**.
2. Скачайте готовый образ `nothingarch-YYYY.MM.DD-x86_64.iso` и `.sha256` из артефактов сборки.
3. На Live ISO запустите `sudo nothingarch-install` для установки на диск (UEFI GPT или BIOS MBR, `ext4` или `btrfs`).

### 2. Через Docker (Windows / Linux / macOS)

```powershell
.\scripts\build-docker.ps1
```

```bash
./scripts/build-docker.sh
```

### 3. Нативно на Arch Linux

```bash
sudo pacman -S --needed archiso grub freetype2 dosfstools mtools squashfs-tools libisoburn rsync openssl python python-pillow python-numpy
sudo ./scripts/build-iso.sh
```

Готовый `.iso` появится в папке `out/`.

---

## Основные возможности

- **Hyprland + Waybar + Rofi + SwayNC + Foot + Nautilus** — единая синхронизированная тема (тёмная и светлая).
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
