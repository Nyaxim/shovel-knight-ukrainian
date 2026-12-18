# Звіт підготовчого Кроку 1 перед масовим перекладом (`PRE_WAVE1_REPORT.md`)

## 1. Діагностика `-GOLD-`, `-OBJEKT-`, `-LEBEN-`, `-BOSS-` на HUD

### 1.1. Чому правка `hud_life` у `menus_deu.stl` не змінила `-LEBEN-`
Перевірка `ShovelKnight.exe` (`PlayerHUD.cpp` за `0x63bd36..0x63c679`) і розпакування `HUD/HUD_border.anb` (`global_free.pak`) виявили:
- Рядки `hud_gold` (`2610`), `hud_item` (`2611`), `hud_life` (`2612`), `hud_boss` (`2613`), `hud_power` (`2614`), `hud_darkness` (`2615`), `hud_will` (`2616`) у `menus_*.stl` **використовуються лише як резервний текстовий режим для CJK/корейської** (коли відсутня графічна послідовність у `.anb`).
- Для мов `ENG`, `FRA`, `ITA`, `GER`, `SPA`, `RUS`, `BRP` функція `PlayerHUD.cpp` вибирає **вмальовані растрові спрайти** (висота 5 px) безпосередньо з `HUD/HUD_border.anb` (послідовність **`GER`**, кадр `3`: `-GOLD-`, `-BOSS-`, `LEBEN-`, `-OBJEKT-`; для порівняння `RUS`, кадр `7`: `-ЖИЗНИ-`, `-ВЕЩЬ-`, `-БОСС-`, `-СЧЕТ-`).
- Такі самі вмальовані графічні заголовки HUD лежать в інших архівах кампаній:
  - `global_free.pak`: `HUD/HUD_border.anb`, `HUD/HUD_border_coop.anb`
  - `plaguePlayerObj.pak`: `HUD/HUD_border_plague.anb`
  - `specterPlayerCampaign.pak`: `HUD/HUD_border_specter.anb`, `HUD/HUD_border_specterNGPlus.anb`
  - `kingPlayerCampaign.pak`: `HUD/HUD_border_king.anb`, `HUD/HUD_border_kingNGPlus.anb`
- Огляд витягнутих кадрів `HUD_border.anb` збережено у [HUD_border_1_to_8_sheet.png](file:///D:/Programming/Showel/work/test_repack/_hud_pngs/HUD_border_1_to_8_sheet.png).

### 1.2. Перевірка ширини українських аналогів
За координатами шматків `HUD_border.anb` (панель шириною `400 px`, `x = -200 .. +200`):
- **Слот `GOLD` (`posX = -193`):** проміжок до слота `ITEM` (`-117`) = **`76 px`**.
- **Слот `ITEM` (`posX = -117`):** проміжок до слота `LIFE` (`-44`) = **`73 px`**.
- **Слот `LIFE` (`posX = -44`):** проміжок до `BOSS` (`+150`) = **`194 px`** (сердечка по центру).
- **Слот `BOSS` (`posX = +150`):** проміжок до правого краю (`+200`) = **`50 px`**.

Перевірка ширини за `xadvance` у `pressStart_8.fnt` (`8 px/символ`) та оцінка для 5px-спрайта (аналогічно кадру `7` `RUS`):
- `-ЗОЛОТО-`: **64 px** у `pressStart_8` (влазить у `76 px` із запасом `12 px`).
- `-ПРЕДМЕТ-`: **72 px** у `pressStart_8` (дуже впритул до `73 px`, лише `1 px` зазору!); як компактний 5px-спрайт у `HUD_border*.anb` (6 px/символ) займає ~`54–58 px` або як коротший текстовий варіант `-РЕЧІ-` (**48 px**) / `-ЗАСІБ-` (**56 px**).
- `-ЖИТТЯ-`: **56 px** у `pressStart_8` (влазить вільно).
- `-БОС-`: **40 px** у `pressStart_8` (влазить у `50 px` із запасом `10 px`).

> Для повної української візуалізації верхнього HUD у пізнішому графічному етапі потрібно буде замінити кадр `3` (`GER`) у 7 файлах `HUD_border*.anb`.

---

## 2. Синхронізація `./work/smoke_menu_draft.json` з `GLOSSARY.md` v1.6

Оновлено **45 рядків** (у т.ч. `option_cardgame_change` у скороченому варіанті) у [smoke_menu_draft.json](file:///D:/Programming/Showel/work/smoke_menu_draft.json):
- **`Feats` → `Подвиги` (замість `Звитяги`):** `gen_achievements` (`'ПОДВИГИ'`), `achievements_checklist_title` (`'-Подвиги-'`), `option_showAchievements` (`'Показувати подвиги'`), `file_name_cheat_desc`, `file_name_feat_disabled`, `file_delete_all_data_desc`, `file_feats_disable_coop_desc*`, `file_feats_disable_custom_desc*`.
- **`Co-op` на вузьких кнопках вибору профілю:** `menu_coop_playcoop` → `'КООП'`, `coop_chooseplay_title` → `'<f cn=shk>-Кооп-</f>'`.
- **`Body Swap`:** `gen_bodyswap` → `'ОБМІН ТІЛАМИ'`, `file_name_bodyswap` → `'Обмін тілами?'`, `file_name_bodyswap_desc` → `'Увімкнути режим обміну тілами!...'`.
- **`Showdown`:** `title_battle` → `'СУТИЧКА'`, `file_title_battle` → `'Сутичка'`, `options_battle_data` → `'Видалити дані Сутички'`, `file_delete_all_battle_data_desc` → `'...прогрес Сутички...'`.
- **Терміни кампаній, систем і UI (§5, §7–13, §15):**
  - `file_title_plk` → `'<f cn=plk>Чума тіней</f>'`, `file_title_spk` → `'<f cn=spk>Примара мук</f>'`
  - `file_amiibo_mismatch_desc`, `file_coop_mismatch_desc`, `file_customknight_mismatch_desc` → `<f cn=sk>Лицаря Лопати</f>`
  - `gen_soundtest` → `'ТЕСТ ЗВУКУ'`, `options_audio` → `'Звук'`, `audio_title` → `'-Звук-'`, `pause_retry` → `'Повторити'`, `title_transfer` → `'Перехресне збереження'`
  - `option_colorblind_mode` → `'Режим для дальтоніків'`, `option_streamMode` → `'Режим трансляції'`
  - `option_spk_subweaponInput` → `'Дивовижа'`, `option_kk_subweaponInput` → `'Цінності'` (забрано заборонене `'Регалія'`), `file_game_plus_kk_desc` → `'...родові цінності... Джаустусу...'`
  - `option_cardcolors_mode` → `'Кольори Джаустусу'`, `option_cardgame_change` → `'Зміни діятимуть із наступної дії Джаустусу.'` (`344 px <= 416 px`)
  - `hud_plk_power` → `'ЕНЕРГІЯ'`, `hud_plk_burst` → `'РИВОК'`, `hud_gold` → `'ЗОЛОТО'`, `hud_item` → `'ПРЕДМЕТ'`, `hud_life` → `'ЖИТТЯ'`, `hud_boss` → `'БОС'`, `hud_power` → `'Енергія'`
  - `menu_moneyexchange_message` → `'Обміняйте <f cn=kk>медалі за заслуги</f> на золото!'`
- Примітка: у самому `smoke_menu_draft.json` тестовий рядок `title_start` залишено для smoke-тесту (`'ГРАТИ ҐґЇїЄєІі’'`), а під час нарізання у `wave1` скинуто на `'ГРАТИ'`.

---

## 3. Статус `./scripts/validate.py`

Створено [`scripts/validate.py`](file:///D:/Programming/Showel/scripts/validate.py) за правилами `STYLE_GUIDE.md` v1.6 (§8, §11) та `GLOSSARY.md` (§15):
- Перевірка кількості рядків таблиць: `dialogue` (`2923`), `menus` (`3162`), `speakers` (`226`), `credits` (`362`).
- Теги `TAG`, плейсхолдери `PLACEHOLDER` (`%%|%\d*(?:\.\d+)?(?:llu|[idsfl])|@[a-z]`), парність `sum(extra_open.values()) == extra_close` при заміні `[!X]` на `<f cn=код>...</f>`, перевірка кодів `cn` проти `speakers.stb`.
- Перевірка `\n` (точна кількість + блокування подвійного екранування `\\n`), `BODYSWAP`, `AFTER_TOKEN`.
- Типографіка (`FORBIDDEN`: `[«»„—…№\u02BC]`, ASCII `'` усередині кирилиці, `ы э ъ ё`, латинські гомогліфи у кирилиці), покриття символів за фінальними `pressStart_8.fnt` і `04b_03_10.fnt`.
- Бюджет ширини UI з `ui_width_budget.csv` як `WARNING` (неблокувальний).
- Автоматичний стоп-лист із `GLOSSARY.md` §15 (**40 правил**, із винятками лише для `Щурячі регалії` / `Rodent Regalia` та `Я НЕ ВІДЬМА!` / `WITCH`).

**Тестовий прогін:**
- До синхронізації `smoke_menu_draft.json`: `checked=307, errors=12, warnings=0` (виявлено 10× `Звитяги` і 2× `Регалія`).
- Після синхронізації `smoke_menu_draft.json` і на `./work/chunks --allow-empty-ukr`: **`checked=307, errors=0, warnings=0, stoplist_rules=40`**.

---

## 4. Чанки `./work/chunks/wave1`..`wave5` (`manifest.json`)

Створено скрипт [`scripts/chunk_export.py`](file:///D:/Programming/Showel/scripts/chunk_export.py), згенеровано **30 файлів** у `./work/chunks/` без `rus_ref` і `ref_deu`, зі зв'язним групуванням сцен (`next_ids` / `trigger` / ID) та індексом [manifest.json](file:///D:/Programming/Showel/work/chunks/manifest.json):

| Хвиля | Файл | Тип | Усього рядків | Непорожніх ENG | Уже в `ukr` | Залишилося перекласти |
|---|---|---|---:|---:|---:|---:|
| `wave1` | `wave1/speakers.json` | `speakers` | 222 | 222 | 0 | 222 |
| `wave1` | `wave1/menus_nav_01.json` | `menus` | 260 | 260 | 260 | 0 |
| `wave1` | `wave1/menus_nav_02.json` | `menus` | 47 | 47 | 47 | 0 |
| `wave1` | `wave1/dialogue_soh_01.json` | `dialogue` | 267 | 267 | 0 | 267 |
| `wave1` | `wave1/dialogue_soh_02.json` | `dialogue` | 255 | 254 | 0 | 254 |
| `wave1` | `wave1/dialogue_soh_03.json` | `dialogue` | 229 | 229 | 0 | 229 |
| `wave2` | `wave2/dialogue_plk_01.json` | `dialogue` | 251 | 251 | 0 | 251 |
| `wave2` | `wave2/dialogue_plk_02.json` | `dialogue` | 254 | 254 | 0 | 254 |
| `wave2` | `wave2/dialogue_plk_03.json` | `dialogue` | 11 | 11 | 0 | 11 |
| `wave2` | `wave2/dialogue_spk_01.json` | `dialogue` | 222 | 222 | 0 | 222 |
| `wave2` | `wave2/dialogue_spk_02.json` | `dialogue` | 198 | 198 | 0 | 198 |
| `wave2` | `wave2/menus_equipment_01.json` | `menus` | 223 | 222 | 0 | 222 |
| `wave3` | `wave3/dialogue_kk_01.json` | `dialogue` | 242 | 241 | 0 | 241 |
| `wave3` | `wave3/dialogue_kk_02.json` | `dialogue` | 243 | 242 | 0 | 242 |
| `wave3` | `wave3/dialogue_kk_03.json` | `dialogue` | 242 | 242 | 0 | 242 |
| `wave3` | `wave3/dialogue_kk_04.json` | `dialogue` | 201 | 201 | 0 | 201 |
| `wave3` | `wave3/menus_koc_01.json` | `menus` | 220 | 220 | 0 | 220 |
| `wave3` | `wave3/menus_koc_02.json` | `menus` | 171 | 171 | 0 | 171 |
| `wave4` | `wave4/dialogue_def_01.json` | `dialogue` | 204 | 204 | 0 | 204 |
| `wave4` | `wave4/dialogue_def_02.json` | `dialogue` | 103 | 103 | 0 | 103 |
| `wave4` | `wave4/menus_battle_01.json` | `menus` | 250 | 250 | 0 | 250 |
| `wave4` | `wave4/menus_battle_02.json` | `menus` | 250 | 250 | 0 | 250 |
| `wave4` | `wave4/menus_battle_03.json` | `menus` | 236 | 236 | 0 | 236 |
| `wave5` | `wave5/menus_misc_01.json` | `menus` | 255 | 255 | 0 | 255 |
| `wave5` | `wave5/menus_misc_02.json` | `menus` | 255 | 255 | 0 | 255 |
| `wave5` | `wave5/menus_misc_03.json` | `menus` | 255 | 253 | 0 | 253 |
| `wave5` | `wave5/menus_misc_04.json` | `menus` | 255 | 255 | 0 | 255 |
| `wave5` | `wave5/menus_misc_05.json` | `menus` | 255 | 254 | 0 | 254 |
| `wave5` | `wave5/menus_misc_06.json` | `menus` | 229 | 229 | 0 | 229 |
| `wave5` | `wave5/credits.json` | `credits` | 49 | 49 | 0 | 49 |
| **Разом** | **30 файлів** | — | **6 354** | **6 347** | **307** | **6 040** |
