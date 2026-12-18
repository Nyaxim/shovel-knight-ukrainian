# Технічний аудит (Частина 2): закриття відкритих питань та байт-точний `repack.py`

## 1. Перевірка `git`
- `git` у системі **не встановлено** (відсутній у `PATH`, а також у `C:\Program Files\Git\cmd\git.exe` та `C:\Program Files (x86)\Git\cmd\git.exe`). Робота ведеться без нього, інструментарій `Shovel-Knight-Toolkit` уже розгорнуто у `./tools/Shovel-Knight-Toolkit/`.

---

## 2. Реверс-аналіз хеш-таблиць `.stb` / `.stm`

Досліджено структуру `speakers.stb` (226×23), `credits.stb` (362×20), `dialogue.stm` (2923×8) та `menus.stm` (3162×1):

1. **Загальна будова (заголовок 64 байти `<QIIQQIIQIIQ`):**
   - `t1_offs` (`0x40`): масив `uint32[rows * cols]` із 32-бітними регістрозалежними хешами кожної комірки (`""` → `0x0`, `'ID'` → `0x9911db53`, `'Italiano'` → `0x086b57cc`, `'italiano'` → `0xbf8acd81`).
   - `t2_offs`: масив `uint64[rows * cols]` абсолютних файлових зміщень до null-terminated UTF-8 рядків (для порожніх комірок значення = `0`, непусті рядки вирівняні по 8 байт і не дедуплікуються).
   - `vals[5..7]` = `(0, n_hashes, hash_offs)`: **хеш-таблиця рядків**, що індексує **ВИКЛЮЧНО колонку `0`** (ключ рядка `ID`/`Format`) для всіх `rows` рядків (`0..rows-1`) із розподілом за `hval % n_hashes`. Колонка `Russian` туди не потрапляє.
   - `vals[8..10]` = `(0, n_buckets, bucket_offs)`: **хеш-таблиця заголовків колонок**, що індексує **ВИКЛЮЧНО рядок `0`** (`0..cols-1`) із розподілом за `hval % n_buckets`.

2. **Чому в `credits.stb` у колонці `Russian` 49 рядків проти 40 з `Localize=y` в `English`:**
   - Серед 41 рядка з `Localize == 'y'` один рядок (`row[304]`) має переклад лише для `French`/`Italian`/`German`/`Spanish` (у `English` і `Russian` порожньо), тож фактично заповнено 40 рядків.
   - Ще **9 рядків** мають `Localize == ''`, але перекладені в колонці `Russian` (посади та копірайт):
     1. `row[140]` (`h1`, `pk`): `President & CEO` → `Президент и гендиректор`
     2. `row[142]` (`h1`, `pk`): `QA Director` → `Директор тестирования`
     3. `row[145]` (`h1`, `pk`): `QA Coordinator` → `Координатор тестирования`
     4. `row[149]` (`h1`, `pk`): `QA Project Lead` → `Ведущий тестер проекта`
     5. `row[151]` (`h1`, `pk`): `QA Testers` → `Тестеры`
     6. `row[156]` (`h1`, `pk`): `Administration` → `Администрация`
     7. `row[159]` (`h1`, `pk`): `National Sales Manager` → `Менеджер международных продаж`
     8. `row[347]` (`n`): `Copyright © 1997-2013 Sam Lantinga` → `Авторское право © 1997-2013 Sam Lantinga`
     9. `row[351]` (`n`, `sk`): `All rights reserved.` → `Все права сохранены.`

3. **Що потрібно при заміні тексту в колонці `Russian`:**
   - Оскільки `hash_offs` індексує лише `col == 0`, а `bucket_offs` — лише `row == 0`, **перебудовувати хеші не потрібно**.
   - Достатньо: (а) перебудувати пул UTF-8 рядків із 8-байтним вирівнюванням і оновити `t2`, (б) зсунути `hash_offs`, `bucket_offs` у заголовку на `delta = new_hash_offs - old_hash_offs`, (в) зсунути масиви `uint64`-вказівників на початку секцій `hash_offs` (`n_hashes` шт.) та `bucket_offs` (`n_buckets` шт.) на `+delta`. Це реалізовано у [`update_stb_column()`](file:///D:/Programming/Showel/scripts/loc_tables.py).

---

## 3. Перевірка `ShovelKnight.exe`, решти `.pak` і графіки `.anb`

- **Перевірка `row[0]` у `.stl` та заголовків у `.stb`:** у `ShovelKnight.exe` (`ycStringTableFormat.cpp`) зафіксовано таблицю імен мов: `English`, `French`, `Italian`, `German`, `Spanish`, `Japanese - Kanji`, `Japanese - Kana`, `Russian`, `Brazilian Portuguese`, `Korean`, `Chinese - Simplified`, `Chinese - Traditional` та суфікси архівів `_eng`, `_rus` тощо (`loctext%s.pak`). Рушій шукає колонки/підтаблиці за точним рядковим ім'ям. **Тому в `dialogue_rus.stl`, `menus_rus.stl` (`row[0]`) та в заголовках колонок `speakers.stb`/`credits.stb` необхідно зберігати точний рядок `'Russian'`.**
- **Шрифти для російської локалі:** у `ShovelKnight.exe` **`fonts/04b_03_10.fnt`** згадується лише в контексті `DevMenu` (`devmenu.bin`), тоді як для локалізованого UI завантажуються **`fonts/pressStart_8.fnt`** (`ycMenuManager.cpp`) і локально-специфічні **`fonts/pixelCyr_7.fnt`**, `fonts/korean.fnt`, `fonts/kanji_12_full.fnt`. Усі ігрові інтерфейси на слоті `_rus` працюють через `pressStart_8.fnt` і `pixelCyr_7.fnt`.
- **Решта 405 `.pak`-архівів (`./work/pak_contents_scan.json`):** за межами 25 уже розпакованих архівів **немає жодного** `.stl`, `.stm`, `.stb`, `.mnb`, `.crd`, `.fnt` чи текстового файлу — лише `.anb`, `.png`, `.ltb`, `.lvb`.
- **Графічні `.anb` з потенційно вмальованим текстом (всього 58 кандидатів у 25 розпакованих і 117 у решті `.pak`):**
  - Головні екрани та UI (`global.pak`, `battle_menu.pak`, `global_free.pak`, `global_vram.pak`): `menus/titleScreen.anb`, `menus/titleScreenBattle.anb`, `menus/splash.anb`, `menus/fileSelect.anb`, `menus/deathTally.anb`, `menus/eshopLabel.anb`, `menus/textRibbon.anb`, `menus/battleCharacterSelectStart.anb`, `menus/battleLevelSelect.anb`, `menus/featsIcons*.anb`, `menus/buttons_*.anb`, `HUD/HUD.anb`, `HUD/challengeHUD.anb`.
  - Інші `.pak`: `battle_gameover.pak` (`menus/battleGameOver.anb`), `battle_tally.pak` (`menus/battleTally.anb`), `battle_adventure.pak` (`menus/battleVSBG.anb`), `battle_flying_machine_skiffs.pak` (`winBanner.anb`), `battle_story.pak` (`battle/storyBookBG.anb`), а також спрайти фінальних титрів `credits_*/*.anb`.

---

## 4. Аудит токенів `Body Swap` і `language_*`

Повну таблицю всіх **64 унікальних `[...]` токенів** (`eng`: 64, `rus`: 48, `deu`: 48) з прикладами вивантажено у [tokens_audit.md](file:///D:/Programming/Showel/work/tokens_audit.md). Ключові висновки:
- **`[!Fairy_...]` (35 рядків у `dialogue_eng.stl` / `dialogue_rus.stl` / `dialogue_deu.stl`):** підтягують імена фей із `speakers.stb` (`Fairy_ShoK` → `лопатная фея` тощо) завжди у називному відмінку — український переклад повинен будувати фразу під називний відмінок (`О! Це ж [!Fairy_ShoK]!`).
- **`DEF_*` Showdown діалоги (`18` рядків у `dialogue_rus.stl`):** використовують `[!E]`, `[!ShK]`, `[!PlK]` тощо (`53` загалом із 35 `[!Fairy_*]` + 18 `DEF_*`). Увага: в `speakers.stb` імена в називному відмінку, тому замість `[!E]` у непрямих відмінках (як-от родовий/давальний) краще писати напряму `<f cn=en>Чародейки</f>` / `<f cn=en>Чародійки</f>`.
- **`battle_storybook_*` (`52` рядки в `menus_rus.stl` із `[ShoK]` / `[!ShoK]`):** в українській варто залишати `[!ShoK]` (ім'я), а `[ShoK]він`/`[ShoK]його` або перевірити наживо, або замінити на звичайні займенники, бо в Showdown Body Swap не застосовується.
- **Ключі `language_*` (13 штук у `menus.stm`):** `language_russian` (`index=2102` у переліку) містить `'Русский'` в усіх локалях — для української збірки змінюється на `'Українська'`.

---

## 5. Точна інспекція шрифтів та бюджет ширини UI

### 5.1. Стан `kerning` та `pressStart_0.png`
- **`pressStart_8.fnt`:** `kernings = 0`, у заголовку `chars count=765` (фактично 764 записи `char`). Моноширинний крок `xadvance = 8`.
- **`pixelCyr_7.fnt`:** `271` символ, `753` кернінг-пари, але **усі 753 пари стосуються лише ASCII** (`0` пар для кирилиці).
- **`pressStart_0.png`:** застарілий/невикористовуваний 256×256 RGBA атлас (лише верхні рядки `y=0..43`, 4 126 непрозорих пікселів — базова латиниця без `.fnt`, не згадується в `ShovelKnight.exe`).

### 5.2. Піксельна сітка гліфів `pressStart_8_0.png` та вільна зона для `Ґ`/`ґ`
Усі пікселі в `pressStart_8_0.png` мають білий колір `(255, 255, 255, 255)` на прозорому тлі `(0, 0, 0, 0)`.

- **`Г` (`U+0413`, `x=0 y=90 w=6 h=7 xo=1 yo=0 xa=8`):**
  ```text
  ######
  ##....
  ##....
  ##....
  ##....
  ##....
  ##....
  ```
- **`г` (`U+0433`, `x=152 y=111 w=6 h=5 xo=1 yo=2 xa=8`):**
  ```text
  ######
  ##....
  ##....
  ##....
  ##....
  ```
- **`І` (`U+0406`, `w=6 h=7 xo=1 yo=0 xa=8`) / `і` (`U+0456`, `w=6 h=7 xo=1 yo=0 xa=8`):**
  ```text
  І:        і:
  ######    ..##..
  ..##..    ......
  ..##..    .###..
  ..##..    ..##..
  ..##..    ..##..
  ..##..    ..##..
  ######    ######
  ```
- **`Ї` (`U+0407`, `w=6 h=7 xo=1 yo=0 xa=8`) / `ї` (`U+0457`, `w=6 h=7 xo=1 yo=0 xa=8`):**
  ```text
  Ї:        ї:
  ##..##    ##.##.
  ......    ......
  ######    .###..
  ..##..    ..##..
  ..##..    ..##..
  ..##..    ..##..
  ######    ######
  ```
- **`Є` (`U+0404`, `w=7 h=7 xo=0 yo=0 xa=8`) / `є` (`U+0454`, `w=7 h=5 xo=0 yo=2 xa=8`):**
  ```text
  Є:         є:
  ..####.    .#####.
  .##..##    ##...##
  ##.....    ####...
  ######.    ##...##
  ##.....    .#####.
  .##..##
  ..####.
  ```
- **Вільна прямокутна область у `pressStart_8_0.png`:** останній зайнятий рядок завершується на `y = 182` (`max_fnt_y = 183`, увесь ряд `y=176..182` зайнятий до `x=255`). Область **`x = 0..255`, `y = 183..255` (`256 × 73` пікселів)** повністю порожня (альфа = 0). Для `Ґ` і `ґ` достатньо виділити, наприклад, `x=0, y=184` (`6×7` або `6×8`, `xo=1, yo=0` або `-1`) і `x=8, y=184` (`6×6`, `xo=1, yo=1`).

### 5.3. Бюджет ширини UI (`./work/ui_width_budget.csv`)
Повну таблицю збережено у [ui_width_budget.csv](file:///D:/Programming/Showel/work/ui_width_budget.csv). Найкритичніші категорії (відношення `RUS max / ENG max` або вузькі вікна):
- **`controls_*`** (`ratio = 1.27`): ENG max `120px` vs RUS max `152px`.
- **`challenge_*`** (`ratio = 1.25`): ENG max `664px` vs RUS max `832px` (p95 `496px` → `552px`).
- **`battle_storybook_*`** (`ratio = 1.05`): p95 `792px` / `728px`, max `1096px` / `1152px` (ручні `\n`!).
- **`achievement_*`** (`ratio = 1.03`): ENG max `896px`, RUS max `920px`.
- **`hud_*`** (`ratio = 1.00`): строго `64px` (8 символів!).
- **`option_*`** (`ratio = 1.00`): p95 `168px` (ENG) / `184px` (RUS), max `416px`.

---

## 6. Чистий `repack.py` та round-trip перевірка (SHA-256)

### 6.1. Чому `pak_tool.py` давав інший розмір
Побайтове порівняння виявило **дві причини розбіжності `pak_tool.py`** з оригіналом:
1. Оригінальний пакувальник Steam вирівнює корисні дані файлів до **8 байт** (`align8(len(payload))`), тоді як `pak_tool.py` вирівнював до **16 байт** (`align(..., 16)`), додаючи зайві 8 байт після файлів із розміром `len % 16 == 8` (як `dialogue_rus.stl` у `loctext_rus.pak`).
2. Оригінал вирівнює кожне ім'я файлу разом із термінальним `\0` до **8 байт** (`align8(len(name_bytes) + 1)`), а `pak_tool.py` використовував `max(1, align8(len(name)) - len(name))`, залишаючи лише 1 нульовий байт замість 8, коли довжина імені кратна 8.

### 6.2. Написані модулі та результати перевірки
Створено модулі [`scripts/repack.py`](file:///D:/Programming/Showel/scripts/repack.py) (CLI без `os.chdir`, підтримка відносних/абсолютних шляхів та `--out`) і [`scripts/loc_tables.py`](file:///D:/Programming/Showel/scripts/loc_tables.py) (`read_stl`, `write_stl`, `read_stb`, `update_stb_column`):

- **Round-trip `.pak` (усі 5 архівів, CLI із відносним шляхом):**
  - `loctext_eng.pak`: `410 768` Б == `410 768` Б (**SHA-256 ідентичний**)
  - `loctext_rus.pak`: `639 224` Б == `639 224` Б (**SHA-256 ідентичний**)
  - `global_vram.pak`: `3 116 280` Б == `3 116 280` Б (**SHA-256 ідентичний**)
  - `global_free.pak`: `2 082 328` Б == `2 082 328` Б (**SHA-256 ідентичний**)
  - `credits_roll.pak`: `121 512` Б == `121 512` Б (**SHA-256 ідентичний**)
- **Round-trip `.stl` (`write_stl`):** `dialogue_eng.stl`, `menus_eng.stl`, `dialogue_rus.stl`, `menus_rus.stl` — **4/4 SHA-256 ідентичні**.
- **Round-trip `.stb` (`update_stb_column`):** `speakers.stb` (`162 072` Б) і `credits.stb` (`118 728` Б) без змін — **SHA-256 ідентичні**; при тестовій зміні рядка 1 у колонці `Russian` усі вказівники `hash_offs` та `bucket_offs` залишаються в коректних межах, а `read_stb()` повертає оновлений текст.

---

## Фінальний вердикт

**Можна безпечно переходити до побудови пайплайну та тестового smoke-test у грі.**
1. Редагування `loctext/dialogue_rus.stl`, `loctext/menus_rus.stl` (зі збереженням `row[0] = 'Russian'`), а також колонки `Russian` у `dialogue/speakers.stb` та `menus/credits.stb` через `loc_tables.py` і пакування через `scripts/repack.py` є **повністю технічно безпечним і детермінованим** (підтверджено 100% SHA-256 round-trip усіх 5 `.pak`, 4 `.stl` і 2 `.stb`).
2. Перед початком масового перекладу достатньо: (а) додати 2 відсутні гліфи `Ґ` та `ґ` у `pressStart_8_0.png` + `pressStart_8.fnt`, (б) провести 1 smoke-test у грі на 5–10 рядках (включно з `Ґ/ґ/і/ї/є/’`, `[!Fairy_ShoK]`, `[ShoK]`, рядком `speakers.stb` та `language_russian` → `'Українська'`), попередньо зробивши резервну копію оригінальних `.pak` у теці Steam.
