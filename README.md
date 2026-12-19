# Українська локалізація Shovel Knight: Treasure Trove

Повна українська текстова та графічна локалізація **Shovel Knight: Treasure Trove** (PC / Steam):

- **Усі 4 сюжетні кампанії**: *Лопата надії* (*Shovel of Hope*), *Чума тіней* (*Plague of Shadows*), *Примара мук* (*Specter of Torment*), *Король карт* (*King of Cards*).
- **Режим «Сутичка»** (*Shovel Knight Showdown*), карткова гра **Джаустус**, **Досягнення (Feats)**, меню, описи предметів, реліквій, обладунків та титри (**6 354** перекладених рядків).
- **Шрифти з підтримкою української абетки**: `Ґ / ґ / Ї / ї / Є / є / І / і` та апострофа `’` у `pressStart_8`, `04b_03_10`, `pixelCyr_7`.
- **Локалізована графіка**:
  - Головні логотипи (*«ЛИЦАР ЛОПАТИ»*: *«СКАРБНИЦЯ»*, *«Лопата надії»*, *«Чума тіней»*, *«Примара мук»*, *«Король карт»*, а також **«СУТИЧКА»** у `titleScreenBattle.anb`).
  - Підписи HUD усіх кампаній і кооперативу (`HUD_border*.anb`, включно з `HUD_border_coop.anb`).
  - Екран поразки в *Showdown* (`battleGameOver.anb` — *«Кінець гри»*).
  - Фінальні заставки (*«Кінець»* у `theEnd.anb`, `theEndSpecter.anb` та `theEndFrame.anb`).

---

## Встановлення (для гравців)

Локалізація займає німецький слот (`deu` / `German`), який у меню вибору мови перейменовано на **«Українська»** (російська версія гри не зачіпається).

1. Завантажте останній архів `ShovelKnight_TreasureTrove_UKR_v*.zip` із розділу **Releases** (праворуч на сторінці репозиторію).
2. Повністю закрийте гру.
3. Зробіть резервну копію оригінальних файлів у теці `data\` гри, які будуть замінені (13 файлів `.pak`):
   - `loctext_deu.pak`, `loctext_eng.pak`
   - `global.pak`, `global_free.pak`, `global_vram.pak`, `credits_roll.pak`
   - `plaguePlayerObj.pak`, `specterPlayerCampaign.pak`, `kingPlayerCampaign.pak`
   - `battle_gameover.pak`, `dream_sequence_end.pak`, `dream_sequence_end_specter.pak`, `credits_pridemoorPost_king.pak`
4. Розпакуйте теку `data` з архіву в кореневу теку гри (`...\Shovel Knight\`) із заміною файлів.
5. Запустіть гру й оберіть **Options → Language → Українська**.

### Відкат до оригіналу
Скопіюйте збережені резервні копії назад у `data\` або скористайтеся **Перевіркою цілісності файлів гри** у Steam.

---

## Структура репозиторію

- `translations/` — вихідні JSON-файли перекладу (`wave1`..`wave5`, `manifest.json`).
- `glossary/` — глосарій (`GLOSSARY.md`), стайлгайд (`STYLE_GUIDE.md`) і ліміти ширини UI (`ui_width_budget.csv`).
- `scripts/` — валідація, шрифти, `.stl`/`.stb`/`.pak`, чистий Python WFLZ (`wflz.py`), деплой/відкат.
- `scripts/graphics/` — скрипти логотипів, HUD, «Кінець гри» та фінальних заставок (`.anb`).

---

## Для учасників і розробників

Якщо ви хочете запропонувати виправлення тексту, робіть це у файлах `translations/wave*/*.json`, орієнтуючись на [glossary/GLOSSARY.md](glossary/GLOSSARY.md) та [glossary/STYLE_GUIDE.md](glossary/STYLE_GUIDE.md).

### Вимоги
- **Python 3.7+** та бібліотека **Pillow** (`pip install pillow`).
- Для перезбірки `.pak` потрібні власні копії оригінальних файлів гри у `backup_pak/` і розпакований вміст у `work/unpacked/` (через [Shovel-Knight-Toolkit](https://github.com/leamsii/Shovel-Knight-Toolkit) у `tools/Shovel-Knight-Toolkit/`). Оригінальні файли гри не входять до репозиторію.

### Команди (запускати з кореня репозиторію)

```powershell
# Валідація всіх 6 354 рядків (теги, змінні, ширина UI, стоп-лист).
# Для перевірки покриття гліфів у --fonts-dir мають бути пропатчені .fnt (після build_release.py).
python .\scripts\validate.py .\translations

# Повна текстова та шрифтова збірка 5 базових .pak у work/dist/
python .\scripts\build_release.py --patch-eng-label

# Безпечне розгортання / відкат у Steam (потребує backup_pak/ та work/dist/)
python .\scripts\deploy.py --dry-run
python .\scripts\deploy.py
python .\scripts\restore.py
```

### Графічні ресурси (`scripts/graphics/`, чистий Python через `scripts/wflz.py`)
- `patch_title_logo_all.py`, `patch_title_subtitles.py` — логотипи кампаній (`titleScreen.anb`).
- `patch_title_battle.py` — логотип Showdown (`titleScreenBattle.anb`).
- `build_hud_deu.py`, `build_all_campaign_huds.py` — написи HUD для кампаній.
- `patch_extra_graphics.py` — `HUD_border_coop.anb`, `battleGameOver.anb`, `theEnd.anb`, `theEndSpecter.anb`, `theEndFrame.anb`.
- `pack_patched_anbs.py` — ін’єкція пропатчених `.anb` у `work/dist/*.pak` з перевіркою SHA-256.

*(Примітка: скрипти, що генерують логотипи із зовнішніх зображень, наразі містять локальні шляхи до вихідних макетів — за потреби передавайте свої зображення перед запуском.)*

---

## Публікація

Готовий `.zip`-архів (із текою `data\` та 13 зміненими `.pak`) варто прикріплювати до **GitHub Releases**, а звідти давати посилання у:
- **Посібнику Steam** (зі скріншотами й інструкцією встановлення);
- **Nexus Mods** (сторінка *Shovel Knight: Treasure Trove*);
- **LBK Launcher** (через форму додавання перекладу на [lbklauncher.com](https://lbklauncher.com) / [Vadko/lbk-launcher](https://github.com/Vadko/lbk-launcher)).
