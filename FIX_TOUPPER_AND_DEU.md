# Діагностика бага `toUpper()`, перехід на слот `deu` (`German`) та підготовка Етапу 3

## 1. Причина бага `? Ї ? Є ? І` у `ShovelKnight.exe` та фікс без патчингу `.exe`

### 1.1. Декомпіляція логіки `toUpper()` (`0x4de20..0x4df35` у `ShovelKnight.exe`)
Для елементів інтерфейсу, які програмно переводяться у верхній регістр (зокрема `title_start`), рушій декодує UTF-8 у кодові точки Unicode та викликає функцію `toUpper(cp)` за файловим зміщенням `0x4de20`:

1. **Баг на діапазоні `0x03F8 .. 0x040F` (`0x4de85..0x4de9b`):**
   ```text
   cmp eax, 0x3F8
   jb  next
   cmp eax, 0x410
   jb  sub_0x20    ; add eax, -0x20
   ```
   Рушій помилково віднімає `0x20` від **вже великих** кириличних літер у діапазоні `0x0400..0x040F`:
   - `Є` (`U+0404`) → `0x0404 - 0x20` = **`U+03E4` (996)** (`Ϥ`) → відсутній у шрифтах → **`?`**
   - `І` (`U+0406`) → `0x0406 - 0x20` = **`U+03E6` (998)** (`Ϧ`) → відсутній у шрифтах → **`?`**
   - `Ї` (`U+0407`) → `0x0407 - 0x20` = **`U+03E7` (999)** (`ϧ`) → відсутній у шрифтах → **`?`**

2. **Конвертація малих літер (`0x4dea2`, `0x4def8`, `0x4ded2`):**
   - `а..я` (`0x0430..0x044F`): `cp - 0x20` → `А..Я` (`0x0410..0x042F`).
   - `є`, `і`, `ї` (`0x0450..0x045F`): `cp - 0x50` → `Є` (`0x0404`), `І` (`0x0406`), `Ї` (`0x0407`) — тому малі `ї є і` у `toUpper()` ставали великими `Ї Є І`!
   - `Ґ`, `ґ` (`0x0490`, `0x0491`, потрапляють у діапазон `0x048A..0x04BF`): `cp & ~1` → обидві перетворюються на **`Ґ` (`0x0490`)**.

### 1.2. Застосований фікс без зміни `ShovelKnight.exe`
Перевірка всіх `.stl` та `.stb` показала, що коптські коди **`U+03E4` (996), `U+03E6` (998), `U+03E7` (999) не зустрічаються жодного разу** в усій грі.
У [`scripts/build_fonts.py`](file:///D:/Programming/Showel/scripts/build_fonts.py) до `pressStart_8.fnt`, `04b_03_10.fnt` і `pixelCyr_7.fnt` додано 3 аліаси (посилання на ті самі координати в атласі, без дублювання пікселів):
- `char id=996` → гліф `Є` (`id=1028`)
- `char id=998` → гліф `І` (`id=1030`)
- `char id=999` → гліф `Ї` (`id=1031`)

Це повністю усуває `?` для `Є`, `І`, `Ї` без патчингу `.exe`. (Заувага: у рядках, які примусово проходять через `toUpper()`, малі `є/і/ї/ґ` відображаються як великі `Є/І/Ї/Ґ`, що є штатною поведінкою верхнього регістру.)

---

## 2. Перевірка шрифтів саме для слоту `German` (`loctext_deu.pak`)

Аналіз функції підміни шрифтів за ID мови у `ShovelKnight.exe` (`0x5af22c..0x5af3a8`) показав:
- Підміна `fonts/04b_03_10.fnt` → `fonts/pixelCyr_7.fnt` виконується **ЛИШЕ для мови `7` (`Russian`)**.
- Для мови `3` (**`German`**) рушій **не підвантажує `pixelCyr_7.fnt`**, а залишає **`fonts/04b_03_10.fnt`**, який в оригіналі містить лише 126 латинських гліфів.
- При цьому за xrefs у `ShovelKnight.exe` шрифт `04b_03_10.fnt` використовується не тільки в `skDevMenu.cpp`, а й у низці реальних ігрових меню: `SaveData.cpp` (`save_display_small`), `InventoryMenu.cpp`, `AlchemyMenu.cpp`, `AlchemyQuickMenu.cpp`, `AlchemyTabMenu.cpp`, `RecipeMenu.cpp`, `CardDeckManager.cpp`, `CardGameManager.cpp`, `BattlePlayerMenu.cpp`, `SongMenu.cpp`, `SoundTestEnv.cpp`, `BattleUnlocksEnv.cpp`.

**Рішення (вже реалізоване в [`build_fonts.py`](file:///D:/Programming/Showel/scripts/build_fonts.py)):**
Щоб у слоті `German` гарантовано не було квадратиків `?` у дрібних меню, функція `build_small_fonts_for_deu()` скопіювала всі відсутні кириличні, українські та типографські гліфи з `pixelCyr_7` (`256×256`) у вільну нижню частину атласу `04b_03_10_0.png` (`y >= 20`, із коригуванням `yoffset - 1` під `base=6`) та додала аліаси `996/998/999` у `04b_03_10.fnt` (`chars count=277`). Латинські гліфи `04b_03_10` залишилися недоторканими.

---

## 3. Чому `Ґ`/`ґ` виглядали пласкими/короткими та оновлений гліф

1. У минулому тесті через `toUpper()` на `title_start` мала `ґ` перетворилася на `Ґ`, тож обидві літери рендерилися однаковим гліфом `Ґ` (`safe`).
2. У варіанті `safe` (`6×7`, `yo=0`) горизонтальна перекладина `Ґ` була зміщена вниз на `y=1` (на 1 px нижче за `Г` у слові `ГРАТИ`), а гачок `##` (2×1 px) сидів урівень із правим краєм перекладини, через що на ігровому екрані літера здавалася занизькою й без виразного гачка.
3. **Оновлення (`--variant tall`, за замовчуванням у `make_smoke_test.py`):**
   - Обидва гліфи розширено до `7 px` (`xadvance=8`, `xoffset=1`): перекладина `######.` (`6 px`, як у `Г`), а гачок `....###` (`3×1`) виступає на `1 px` праворуч за перекладину.
   - `Ґ` (`tall`, `7×8`, `yo=-1`): перекладина стоїть на `y=0` — **урівень із `Г`**, гачок чітко виступає на `y=-1`.
   - `ґ` (`7×6`, `yo=1`): перекладина стоїть на `y=2` — **урівень із `г`**, гачок на `y=1`.
   - Оновлене 8× прев'ю із рядком `ГРАТИ Ґґ Її Єє Іі Ґудзик ґанок ’ … ©`: [pressStart_8_preview.png](file:///D:/Programming/Showel/work/preview/pressStart_8_preview.png).

---

## 4. Індекси `language_*`, колонки `German` та переклад навігаційного меню

### 4.1. Точні індекси `language_*` у `menus.stm` та `German` у `.stb`
- **`menus.stm` / `menus_*.stl` (`13` ключів `language_*` + заголовки):**
  - `202` `option_language` | `213` `language_title`
  - `1347` `language_english` (`'English'`)
  - `1348` `language_french` (`'Français'`)
  - **`1349` `language_german`** (`'DEUTSCH'` → змінено на **`'Українська'`**)
  - `1350` `language_spanish` (`'Español'`)
  - `1351` `language_italian` (`'ITALIANO'`)
  - `1352` `language_japanese - Kanji` (`'Japanese - Kanji'`)
  - `1353` `language_japanese - Kana` (`'Japanese - Kana'`)
  - `1354` `language_russian` (`'Русский'`) *(примітка: значення `2102` у попередньому звіті було помилковим, фактичний індекс — `1354`)*
  - `1355` `language_brazilian Portuguese` (`'Português brasileiro'`)
  - `1356` `language_korean` (`'Korean'`)
  - `1357` `language_chinese - Simplified` (`'Simplified Chinese'`)
  - `1358` `language_chinese - Traditional` (`'Traditional Chinese'`)
- **`speakers.stb`:** колонка `German` має індекс **`14`**.
- **`credits.stb`:** колонка `German` має індекс **`10`**. Рядок `304` (`Localize='y'`) заповнений (`'möglich gemacht!'`), а 9 додаткових рядків (`140, 142, 145, 149, 151, 156, 159, 347, 351`) у `German` порожні `''`.

### 4.2. Стартове/навігаційне меню (`./work/smoke_menu_draft.json`)
Зібрано й перекладено з `menus_eng.stl` **307 рядків** (плюс `battle_storybook_intro_sk_1` у `make_smoke_test.py` = **308 рядків** у `menus_deu.stl`):
- Секції: головний екран (`title_*`, `gen_*`), вибір профілю/кампаній/режимів (`file_*`), кооператив (`coop_*`, `chooseplay_*`), налаштування (`options_*`, `option_*`, `video_*`, `audio_*`, `data_*`, `language_*`), керування (`controls_*`, `bind_*`), меню паузи (`pause_*`, `exit_confirm*`), базові кнопки підтвердження/навігації (`yes`, `no`, `confirm*`, `back*`, `menu_*`), `hud_*`, `amiibo_*`, `save_*`.
- **Контроль ширини за `ui_width_budget.csv`:** після скорочення надто довгих кнопок (`controls_edit`, `controls_keyboard`, `controls_default`, `file_title_*`, `pause_retry`) **0 рядків перевищують `eng_max_px`** (усі `hud_*` ≤ 64 px / 8 символів; `hud_life` = `'Здоров’я'`).
- **Тимчасова мітка:** рядок `title_start` (`idx=20`) тимчасово залишено як `'ГРАТИ ҐґЇїЄєІі’'` для візуальної перевірки фіксу `toUpper()` і гліфів `Ґ`/`ґ` на головному екрані — **перед фінальним релізом слід замінити на `'ГРАТИ'`**.

---

## 5. Зібрані `.pak` (слот `deu`) та команди для тесту

Усі 4 базові архіви у `./work/smoke_dist/` (`variant=tall`) зібрані та перевірені зворотним розпакуванням (`Verify OK: menus_edited=308, pressStart_8 chars=770, 04b_03_10 chars=277, pixelCyr_7 chars=274`). Також протестовано збірку з `--patch-eng-label`:

| Архів `.pak` | Розмір (байти) | SHA-256 | Примітка |
|---|---:|---|---|
| [loctext_deu.pak](file:///D:/Programming/Showel/work/smoke_dist/loctext_deu.pak) | 470 688 | `fafb599ce37edabb49202dc7694c294a576df7ca7b812d4681be8412b8dc95f6` | Основний слот (`row[0]='German'`) |
| [global_free.pak](file:///D:/Programming/Showel/work/smoke_dist/global_free.pak) | 2 082 344 | `d14aa4f38ce2ba2a57fcfe521aae9ccad7979a9f7d8ca0345fd2ba646866e611` | `speakers.stb` (`German`, `row=5`) |
| [credits_roll.pak](file:///D:/Programming/Showel/work/smoke_dist/credits_roll.pak) | 121 528 | `b33c373b4e1b898d8604c10ce86a6b7d68cff646fbefc20c6c56f09d51c83066` | `credits.stb` (`German`, `row=1`) |
| [global_vram.pak](file:///D:/Programming/Showel/work/smoke_dist/global_vram.pak) | 3 136 504 | `be0cee12d132b931ec21f4d490c12b4912edb64e36a8ff2c703e623397592055` | `pressStart_8` + `04b_03_10` + `pixelCyr_7` |
| *`loctext_eng.pak` (опц. `--patch-eng-label`)* | *410 784* | *`0930a474dd0c561c5164f66bc537b6972f9e15de6a530344fadaffe659003070`* | *Лише `language_german` → `'Українська'`* |

`deploy.py --dry-run` і `restore.py --dry-run` перевірені: усі 4 файли в Steam зараз ідентичні `./backup_pak/`.

### Команди PowerShell для запуску тесту
> Закрий `ShovelKnight.exe` перед розгортанням чи відкатом.

- **Варіант A — 4 архіви (у грі в Options → Language обрати `DEUTSCH` / `Українська`):**
  ```powershell
  & "C:\Users\nyaks\AppData\Local\Python\bin\python.exe" ".\scripts\make_smoke_test.py" --variant tall
  & "C:\Users\nyaks\AppData\Local\Python\bin\python.exe" ".\scripts\deploy.py" --dry-run
  & "C:\Users\nyaks\AppData\Local\Python\bin\python.exe" ".\scripts\deploy.py"
  ```
  *(Якщо у Steam ще лежать тестові файли зі старого `rus`-тесту, спочатку виконай `restore` старого або переконайся, що `loctext_rus.pak` у Steam чистий!)*

- **Варіант B — 5 архівів із `--patch-eng-label` (щоб у меню вибору мови на англійському інтерфейсі одразу було видно пункт `Українська`):**
  ```powershell
  & "C:\Users\nyaks\AppData\Local\Python\bin\python.exe" ".\scripts\make_smoke_test.py" --variant tall --patch-eng-label
  & "C:\Users\nyaks\AppData\Local\Python\bin\python.exe" ".\scripts\deploy.py" --dry-run
  & "C:\Users\nyaks\AppData\Local\Python\bin\python.exe" ".\scripts\deploy.py"
  ```

- **Повний відкат оригіналів Steam (`loctext_deu`, `global_free`, `credits_roll`, `global_vram` та `loctext_eng`, якщо був змінений):**
  ```powershell
  & "C:\Users\nyaks\AppData\Local\Python\bin\python.exe" ".\scripts\restore.py" --dry-run
  & "C:\Users\nyaks\AppData\Local\Python\bin\python.exe" ".\scripts\restore.py"
  ```

---

## 6. Статус `scripts/extract.py` і бандлу для глосарію

Скрипт [`scripts/extract.py`](file:///D:/Programming/Showel/scripts/extract.py) створено та запущено; експортовано в `./work/export/`:
- [dialogue.json](file:///D:/Programming/Showel/work/export/dialogue.json) — **2 922** рядки (англійський оригінал, `id`, `campaign`, `speaker`, `trigger`, `branch`, `next_ids`, `tags_signature`, `ref_deu`, без `rus_ref`).
- [menus.json](file:///D:/Programming/Showel/work/export/menus.json) — **3 161** рядок (з `category`, `width_budget` із `ui_width_budget.csv`, `tags_signature`, `ref_deu`).
- [speakers.json](file:///D:/Programming/Showel/work/export/speakers.json) — **222** рядки.
- [credits.json](file:///D:/Programming/Showel/work/export/credits.json) — **49** рядків (40 непорожніх `Localize=='y'` + 9 додаткових рядків `140, 142, 145, 149, 151, 156, 159, 347, 351`).
- [eng_full_for_glossary.txt](file:///D:/Programming/Showel/work/export/eng_full_for_glossary.txt) — **618 655 байтів (604.16 КБ)**, `612 253` символи, оцінка для LLM: **~111 900 – 165 473 токенів** (містить лише англійський оригінал, ID, мовця та категорію).
