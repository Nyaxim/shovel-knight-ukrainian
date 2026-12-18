# План і чек-лист Smoke-тесту української локалізації (`Shovel Knight: Treasure Trove`)

## 1. Шрифти: вибір варіанта `Ґ` (`safe` vs `tall`) і примітка щодо `pixelCyr_7`

- **Метрики `pressStart_8.fnt`:**
  - В оригінальному `pressStart_8.fnt` мінімальний `yoffset = 0`, максимальний `yoffset = 8`, максимальна висота `height = 8`. **Жоден із 765 записів у `pressStart_8.fnt` не має від’ємного `yoffset`** (`yoffset < 0` відсутній).
  - Виявлено технічну особливість оригіналу: `char id=8230` (`…`) присутній двічі (рядки 520 і 557), через що в таблиці 765 записів при 764 унікальних ID. Після додавання `Ґ` (`id=1168`) та `ґ` (`id=1169`) лічильник `chars count=` оновлено до точного числа записів — **`767`** (766 унікальних ID).
  - **Рекомендований варіант для smoke-тесту — `--variant safe`** (`6×7`, `xo=1, yo=0, xa=8`): висота збігається з `Ї` без ризику обрізання верхнього рядка пікселів у тісних однорядкових блоках. Варіант `--variant tall` (`6×8`, `xo=1, yo=-1, xa=8`) піднімає верхню планку `Ґ` урівень із `Г` — його варто перевірити, якщо на практиці в діалогах нічого не обрізається зверху.
  - Візуальне порівняння обох варіантів на темному й сіро-синьому тлі: [pressStart_8_preview.png](file:///D:/Programming/Showel/work/preview/pressStart_8_preview.png).

- **Спецсимволи, відсутні в `pixelCyr_7.fnt` (`…`, `©`, `™`, `„`, `№`):**
  - За результатами перевірки `dialogue_rus.stl`, `menus_rus.stl` і `credits.stb`:
    - `…` (`U+2026`): 1 раз у `dialogue_rus.stl` (`KK_NPC_FinalAdventure_02`), 5 разів у `menus_rus.stl` (`shop_nofunds_curio`, `achievement_description_92`, `battle_unlock_desc_unknown`, `king_dtalk_pridemoor_1`, `battle_storybook_intro_sk_1`).
    - `©` (`U+00A9`): 1 раз у `menus_rus.stl` (`title_footer` — `© 2014-2019 YACHT CLUB GAMES`), 2 рази у `credits.stb` (рядки `343`, `347`).
    - `™` (`U+2122`): 2 рази у `menus_rus.stl` (`network_psn_required`, `network_psn_agerestricted`).
    - `„` (`U+201E`): 0 разів.
    - `№` (`U+2116`): 2 рази у `menus_rus.stl` (`card_info_number`, `soundTest_songno`).
  - Якщо `title_footer` або `soundTest_songno` рендеряться через `pixelCyr_7.fnt`, ці символи можуть не відображатися (це стане видно під час smoke-тесту на `©`/`…`). Наразі `pixelCyr_7.fnt` не змінювався; за потреби на етапі повного пакування перекладу можна або домалювати `…`, `©`, `№` у `pixelCyr_7`, або замінювати `…` на `...` та `№` на `#` у рядках дрібного UI.

---

## 2. Зібрані тестові архіви (`./work/smoke_dist/`, варіант `safe`)

| Архів `.pak` | Розмір (байти) | SHA-256 (`./work/smoke_dist/`) |
|---|---:|---|
| [loctext_rus.pak](file:///D:/Programming/Showel/work/smoke_dist/loctext_rus.pak) | 639 232 | `74fb4c8aa602d1ccb162b68548ac875d6fa240778c810f8a8ee6857f929aca52` |
| [global_free.pak](file:///D:/Programming/Showel/work/smoke_dist/global_free.pak) | 2 082 336 | `5b74d1c3d7696ba6f2b7597bbefc1470781442e44691c82d2bb45bcbb2c47416` |
| [credits_roll.pak](file:///D:/Programming/Showel/work/smoke_dist/credits_roll.pak) | 121 512 | `db1c28a41a9e969435883259c8dba8326e6f452712dc45ba735120f28e1807c5` |
| [global_vram.pak](file:///D:/Programming/Showel/work/smoke_dist/global_vram.pak) | 3 117 512 | `49c052f48467fed4b92b85d1f689d9aa9c541257fdfde6d6be7b9502f1673760` |

Усі 4 `.pak` пройшли зворотне розпакування у `./work/smoke_verify/` із перевіркою кожного зміненого рядка, `row[0] == 'Russian'` і `chars count=767`.

---

## 3. Таблиця змінених рядків smoke-тесту

| Файл | ID / index | Було (ENG / RUS) | Стало (Smoke UKR) | Що перевіряє |
|---|---|---|---|---|
| `menus_rus.stl` | `language_russian` (`idx=1354`) | `Русский` / `Русский` | `Українська` | Меню вибору мови та відображення `Ї`/`ї` |
| `menus_rus.stl` | `title_start` (`idx=20`) | `START GAME` / `НАЧАТЬ ИГРУ` | `ГРАТИ ҐґЇїЄєІі’` | Усі 8 укр. літер + `’` одразу на головному екрані, ширина кнопки |
| `menus_rus.stl` | `hud_life` (`idx=2612`) | `Life` / `Жизни` | `Здоров’я` | Дрібний HUD-шрифт (`pixelCyr_7` або `pressStart_8`), апостроф `’`, ліміт `64px` (8 символів) |
| `dialogue_rus.stl` | `SKM_Enc_BlackKnight1_02` (`idx=75`) | `<f cn=bk>Black Knight</f>, thank goodness you're here!...` / `<f cn=bk>Черный рыцарь</f>, хвала небесам, ты здесь!...` | `<f cn=bk>Чорний лицарю</f>, слава богам, ти тут! <f cn=sk>Лопатяний лицар</f> поранений: Ґудзик, ґанок, Їжак, Єнот, Іскра’… ©` | Усі гліфи `і ї є ґ І Ї Є Ґ ’ … ©`, теги `<f cn=...>`, автоперенос у найпершій сцені *Shovel of Hope* |
| `dialogue_rus.stl` | `KK_GladeFairyGodmotherCaught_shovel` (`idx=2575`) | `Oh! It's the [!Fairy_ShoK], how stalwart!...` / `О! Это же [!Fairy_ShoK], сама непреклонность!...` | `О! Це ж [!Fairy_ShoK], сама незламність! Цей бешкетник ніколи не здається!` | Токен `[!Fairy_ShoK]` (підстановка з `speakers.stb`) у називному відмінку |
| `dialogue_rus.stl` | `DEF_BattleRivalIntro_DarkReize_04` (`idx=2916`) | `hah. my <w>good</w> side. sheesh. [!E] will be pleased...` / `не-а. моя <w>светлая</w> сторона. тьфу. [!E] будет очень рада...` | `ге-ге. мій <w>світлий</w> бік. тьху. [!E] зрадіє, почувши, що я тебе здолав.` | Тег `<w>...</w>` і підстановка `[!E]` у *Shovel Knight Showdown* |
| `menus_rus.stl` | `battle_storybook_intro_sk_1` (`idx=3062`) | `[!ShoK] heard a loud shatter,...` / `[!ShoK] услышал громкий...` | `[!ShoK] почув гучний\nтріск і прокинувся в… колізеї?\nта [ShoK]він же точно був у таборі,\nі [ShoK]йому снився сон.` | Поведінка `[!ShoK]`, `[ShoK]він`, `[ShoK]йому`, `…` і ручних `\n` у *Showdown Story* |
| `speakers.stb` | `ID5` (`row=5`, `BK`, кол. `Russian`) | `<f cn=bk>Black Knight</f>` / `<f cn=bk>Черный рыцарь</f>` | `<f cn=bk>Чорний лицар (Ґґ)</f>` | Зсув зміщень і валідність `.stb` у плашці мовця в діалозі (`SKM_Enc_BlackKnight1_01` і `02`) |
| `credits.stb` | `row=1` (`fmt=title`, `ver=sk`, `loc=y`, кол. `Russian`) | `<f cn=sk>Shovel of Hope</f>` / `<f cn=sk>Лопата надежды</f>` | `<f cn=sk>Лопата надії (Ґґ)</f>` | Зсув зміщень і валідність `credits.stb` у титрах *Shovel of Hope* |

---

## 4. Покроковий чек-лист перевірки у грі

1. **Запуск і головне меню (`title_start` + `language_russian`):**
   - Запусти гру зі Steam. Перевір, чи в налаштуваннях (**Options → Language**) вибрано пункт **`Українська`** (колишній `Русский`).
   - На головному екрані перевір кнопку **`ГРАТИ ҐґЇїЄєІі’`** — жоден символ не має бути квадратом/пропуском, текст не має вилазити за рамку кнопки.
2. **Перша сцена *Shovel of Hope* (`SKM_Enc_BlackKnight1_01/02`, `speakers.stb`, `hud_life`):**
   - Почни нову гру за **Shovel Knight (Лопата надії / Shovel of Hope)** у вільному слоті.
   - У вступній сцені (Tower of Fate flashback) подивись на ім'я мовця (плашка **`Чорний лицар (Ґґ)`**) і репліку Щитового лицаря (**`Чорний лицарю, слава богам, ти тут! ... Ґудзик, ґанок, Їжак, Єнот, Іскра’… ©`**) — оціни вирівнювання `Ґ`/`ґ` поруч із великими й малими літерами та кольорові теги.
   - Коли почнеться перший рівень (Plains), подивись на верхній HUD: напис **`Здоров’я`** над іконками серця/здоров’я (перевірка `’` та ширини `64px` — чи немає накладання на сусідні елементи HUD).
3. ***Shovel Knight Showdown* (`battle_storybook_intro_sk_1`, `DEF_BattleRivalIntro_DarkReize_04`):**
   - У головному меню обери **Showdown → Сюжет (Story)** за **Shovel Knight**.
   - На першій сторінці вступної книги перевір рендер **`[!ShoK] почув гучний... та [ShoK]він же точно... і [ShoK]йому снився сон.`** — зафіксуй, чи не з'явилися зайві квадрати або обрізання слів біля `[ShoK]`.
   - (Опціонально, якщо дійдеш у Story/VS до бою з Dark Reize): перевір рядок **`ге-ге. мій <w>світлий</w> бік... [!E] зрадіє...`** (хвиляста анімація `<w>` і підстановка імені Чародійки).
4. **Фея в *King of Cards* та титри (`KK_GladeFairyGodmotherCaught_shovel`, `credits.stb`):**
   - (Опціонально, якщо є збереження *King of Cards* із Fairy Glade або відкриті титри): перевір фразу з `[!Fairy_ShoK]` і заголовок титрів `Лопата надії (Ґґ)`.

---

## 5. Команди PowerShell для запуску, тестування іншого варіанта `Ґ` і відкату

> Перед запуском `deploy.py` або `restore.py` обов'язково закрий гру (`ShovelKnight.exe`).

1. **Розгорнути smoke-test (`safe` варіант) у Steam:**
   ```powershell
   & "C:\Users\nyaks\AppData\Local\Python\bin\python.exe" ".\scripts\deploy.py" --dry-run
   & "C:\Users\nyaks\AppData\Local\Python\bin\python.exe" ".\scripts\deploy.py"
   ```
2. **Якщо потрібно перевірити альтернативний високий варіант `Ґ` (`--variant tall`):**
   ```powershell
   & "C:\Users\nyaks\AppData\Local\Python\bin\python.exe" ".\scripts\make_smoke_test.py" --variant tall
   & "C:\Users\nyaks\AppData\Local\Python\bin\python.exe" ".\scripts\deploy.py" --force
   ```
3. **Повернути оригінальні файли Steam після завершення тесту:**
   ```powershell
   & "C:\Users\nyaks\AppData\Local\Python\bin\python.exe" ".\scripts\restore.py" --dry-run
   & "C:\Users\nyaks\AppData\Local\Python\bin\python.exe" ".\scripts\restore.py"
   ```
