# Повна збірка української локалізації — Shovel Knight: Treasure Trove

Дата: 2026-12-18  
*(Примітка: цей звіт описує базову текстову та шрифтову збірку з 5 `.pak`. Повний релізний комплект із 13 `.pak` — включно з локалізованими логотипами, HUD усіх кампаній/кооперативу, «Кінець гри» та «Кінець» — описано в [README.md](README.md).)*
Слот: `deu` / `German` (із патчем мітки `'Українська'` у `loctext_eng.pak` через `--patch-eng-label`).  
Шрифти: `variant=tall` (`Ґ`/`ґ`, аліаси `toUpper` `996/998/999`, кирилиця у `04b_03_10.fnt`).  
Тека Steam (`D:\SteamLibrary\steamapps\common\Shovel Knight`), `./backup_pak/` та `./work/unpacked/`: **не змінювались**.  
`loctext_rus.pak`: **не чіпався**.

---

## 1. Зібрані `.pak` у `./work/dist/`

| Файл | Розмір (байт) | SHA-256 | Призначення |
|---|---:|---|---|
| `loctext_deu.pak` | 633 264 | `d2859f5df1dabee8c574e817e3ad94c1b3037dec561b9f3c5394a685b173ee63` | Усі діалоги (`dialogue_deu.stl`) і меню (`menus_deu.stl`) |
| `global_free.pak` | 2 084 000 | `1fa8dbcd131feb1874c7cb0a8ce1fd783c7725ef6e806ed3dd735fb288531662` | Імена мовців (`speakers.stb`, колонка `German`) |
| `credits_roll.pak` | 122 456 | `fb75e88eee96053636c578c86b2e72934ef27dccd236443bd69fba4b1741f7e6` | Локалізовані титри (`credits.stb`, колонка `German`) |
| `global_vram.pak` | 3 136 504 | `be0cee12d132b931ec21f4d490c12b4912edb64e36a8ff2c703e623397592055` | Пропатчені шрифти `pressStart_8`, `04b_03_10`, `pixelCyr_7` |
| `loctext_eng.pak` | 410 784 | `0930a474dd0c561c5164f66bc537b6972f9e15de6a530344fadaffe659003070` | Лише мітка `language_german` (`idx=1349`) → `'Українська'` |

---

## 2. Результат `validate.py ./work/chunks`

```text
[WARN] dialogue_soh_01.json :: SKM_PoK_BossIntro_03: стоп-лист §15 (Двобій): знайдено у 'Це буде наш останній двобій.'
[WARN] dialogue_soh_01.json :: SKM_Bolt_BossIntro_07: стоп-лист §15 (Двобій): знайдено у 'Двобій - сам собі причина, хоробрий лицарю. Сьогодні тебе буде випробувано. Ти готовий?'
[WARN] dialogue_def_01.json :: DEF_BattleWin_dragonKnight_03: стоп-лист §15 (Двобій): знайдено у 'Я виграв двобій твердою лапою. Воістину, мої тренування дають плоди!'
Validation summary: checked=6354, errors=0, warnings=3, stoplist_rules=40
```

- **errors:** `0`
- **warnings:** `3` (лише допустимі `"Двобій"` для дуелей 1-на-1; попереджень по ширині UI — `0`)
- Перевірка подвійних `\\n` і покриття гліфів у `pressStart_8.fnt` / `04b_03_10.fnt`: **пройдено на всіх `6 354` рядках**.

---

## 3. Round-trip верифікація (`./work/release_verify/`)

Усі 5 `.pak` повторно розпаковано й перевірено:
- **Таблиці:**
  - `dialogue_deu.stl`: `2923 × 1`, `row[0] == 'German'`, оновлено `2922` рядки, `missing = 0`
  - `menus_deu.stl`: `3162 × 1`, `row[0] == 'German'`, оновлено `3161` рядок, `missing = 0`
  - `speakers.stb`: `226` рядків, колонка `'German'` (оновлено `222` рядки)
  - `credits.stb`: `362` рядки, колонка `'German'` (оновлено `49` рядків)
  - `menus_eng.stl`: `row[0] == 'English'`, `menus[1349] == 'Українська'`
  - Контрольні рядки: `title_start` (`idx=20`) == **`'ГРАТИ'`**, `language_german` (`idx=1349`) == **`'Українська'`**
- **Шрифти:**
  - `pressStart_8.fnt`: `770` гліфів
  - `04b_03_10.fnt`: `277` гліфів
  - `pixelCyr_7.fnt`: `274` гліфи
  - Усі аліаси/нові гліфи **`1168 (Ґ), 1169 (ґ), 996, 998, 999`** присутні у всіх 3 шрифтах.
- **Вибірка перевірених рядків:**
  - *Shovel of Hope:* `#6 SKM_BossIntro_01` → `'А-а, мій маленький блакитний друже. Захід сонця, він прекрасний, хіба ні?'`
  - *Plague of Shadows:* `#706 PLK_NPC_farrells_02` → `'Стій! Зі зброєю не можна! Стривай-но!!'`
  - *Specter of Torment:* `#1231 SPK_accolyteMirror_intro_01` → `'Слава вам, лорде <f cn=spk>Примарний Лицарю</f>! Слава <f cn=en>Чаклунці</f>!...'`
  - *King of Cards:* `#1674 KK_NPC_cardShop_03` → `'Оце так зустріч, <f cn=kk>ваша високосте</f>! На "<f cn=yellow>Ширяйкрилі</f>"...'`
  - *Showdown:* `#1434 DEF_FairyGodmotherIntro_01` → `'О, привіт, мій безкрилий друже! Якщо маєш amiibo...'`
  - *speakers.stb:* `row 1` → `'<f cn=sk>Лицар Лопати</f>'`, `row 5` → `'<f cn=bk>Чорний Лицар</f>'`
  - *credits.stb:* `row 1` → `'<f cn=sk>Лопата надії</f>'`, `row 7` → `'<f cn=kk>Король карт</f>'`

---

## 4. Команди PowerShell для розгортання та відкату

> **Важливо:** перед розгортанням або відкатом повністю закрийте гру в Steam.

### Пробний запуск розгортання (без запису)
```powershell
& "C:\Users\nyaks\AppData\Local\Python\bin\python.exe" ".\scripts\deploy.py" --src ".\work\dist" --dry-run
```

### Розгортання у Steam
```powershell
& "C:\Users\nyaks\AppData\Local\Python\bin\python.exe" ".\scripts\deploy.py" --src ".\work\dist"
```
*(Якщо в теці гри ще лишився попередній smoke-тест і `deploy.py` попередить про відмінність від `./backup_pak/`, спершу виконайте відкат через `restore.py` або додайте `--force`.)*

### Повний відкат до чистої версії Steam
```powershell
& "C:\Users\nyaks\AppData\Local\Python\bin\python.exe" ".\scripts\restore.py"
```

### Повторна збірка релізу (на майбутнє)
```powershell
& "C:\Users\nyaks\AppData\Local\Python\bin\python.exe" ".\scripts\build_release.py" --patch-eng-label
```

---

## 5. QA-чекліст перевірки в живій грі

- [ ] **Головне меню:** `Options → Language → Українська` обирається без збоїв; кнопка старту показує чисте **`ГРАТИ`** (без тестових символів).
- [ ] **Шрифти й регістр:** перевірити літери **`Ґ, ґ, Ї, ї, Є, є, І, і`**, апостроф `’`, а також верхній регістр у заголовках HUD/меню (`toUpper` аліаси `996/998/999`).
- [ ] **Навігація та керування:** `Options → Controls`, підказки кнопок (`<b menuaction=...>`, `<b action=...>`, `Підтв.`, `Назад`, `Тисніть!`, `Парирування`, `Спецприйом`, `Спец. +1/-1`, `Геймпад`).
- [ ] **Діалоги 4 кампаній:**
  - *Shovel of Hope*: інтро на Рівнинах, діалог у Селі (Бард, Тікі/Козотактик, Бабця Трясовини).
  - *Plague of Shadows*: діалог із Моною та Персі, вітрина алхімії/аркан.
  - *Specter of Torment*: Вежа Долі, дзеркало, діалоги з Райзом / Чорним Лицарем.
  - *King of Cards*: навчання й партія в **Джаустус**, описи карт, пісні Барда (`KK_bardSong_*`), катрен Горціо (`KK_NPC_FinalAdventure_01..04`).
- [ ] **Кольорові теги й імена мовців:** перевірити `<f cn=...>`, `<s>`, `<w>`, відсутність сирих тегів на екрані та коректні імена з `speakers.stb`.
- [ ] **Showdown (Сутичка):** вибір бійця (`C%i`), списки прийомів, результати бою, `battle_storybook_*` (переконатися, що маркери `[!ShoK]`/`[!ShK]` коректно підставляються).
- [ ] **Ширина UI та автопереноси:** перевірити, що `option_cardgame_change`, описи обладунків (`armor_spk_risk_desc`, `armor_kk_coward_desc`), реліквій (`relic_bombrat_prompt`, `relic_bubble_prompt`), `achievement_description_80` та `shop_nofunds_skulls` не виходять за рамки.
- [ ] **Титри:** запустити короткий перегляд титрів (`credits.stb` — назви кампаній українською).
