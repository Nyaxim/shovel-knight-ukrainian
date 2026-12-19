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

1. Закрийте гру.
2. Зробіть резервну копію оригінальних файлів у теці `data\` гри, які будуть замінені (13 файлів `.pak`):
   - `loctext_deu.pak`, `loctext_eng.pak`
   - `global.pak`, `global_free.pak`, `global_vram.pak`, `credits_roll.pak`
   - `plaguePlayerObj.pak`, `specterPlayerCampaign.pak`, `kingPlayerCampaign.pak`
   - `battle_gameover.pak`, `dream_sequence_end.pak`, `dream_sequence_end_specter.pak`, `credits_pridemoorPost_king.pak`
3. Розпакуйте архів релізу в кореневу теку гри (`...\Shovel Knight\`) із заміною файлів у `data\`.
4. Запустіть гру й оберіть **Options → Language → Українська**.

### Відкат до оригіналу
Скопіюйте збережені резервні копії назад у `data\` або скористайтеся **Перевіркою цілісності файлів гри** у Steam.

---

## Структура репозиторію

- `translations/` — вихідні JSON-файли перекладу (`wave1`..`wave5`, `manifest.json`).
- `glossary/` — глосарій (`GLOSSARY.md`), стайлгайд (`STYLE_GUIDE.md`) і ліміти ширини UI (`ui_width_budget.csv`).
- `scripts/` — скрипти валідації, збірки шрифтів, роботи з `.stl`/`.stb`/`.pak`, чистої Python-реалізації WFLZ (`wflz.py`) та деплою/відкату.
- `scripts/graphics/` — скрипти локалізації логотипів, HUD, «Кінець гри» та фінальних заставок (`.anb`).

> Оригінальні архіви гри (`backup_pak/`), зібрані `.pak` / `.zip`, внутрішні звіти (`*.md` окрім `README.md` і `glossary/`), робоча тека (`work/`) та сторонні утиліти (`tools/`) виключено через `.gitignore`.

---

## Валідація та збірка з вихідного коду

```powershell
# Валідація всіх 6 354 рядків перекладу (теги, змінні, шрифти, стоп-лист)
python .\scripts\validate.py .\translations

# Повна текстова та шрифтова збірка (loctext_deu, loctext_eng, global_free, credits_roll, global_vram)
python .\scripts\build_release.py --patch-eng-label

# Безпечне розгортання / відкат у Steam (потребує backup_pak/)
python .\scripts\deploy.py --dry-run
python .\scripts\deploy.py
python .\scripts\restore.py
```

### Графічні ресурси (чистий Python через `scripts/wflz.py`)
- `scripts/graphics/patch_title_logo_all.py`, `scripts/graphics/patch_title_subtitles.py` — логотипи кампаній (`titleScreen.anb`).
- `scripts/graphics/patch_title_battle.py` — логотип Showdown (`titleScreenBattle.anb`).
- `scripts/graphics/build_hud_deu.py`, `scripts/graphics/build_all_campaign_huds.py` — написи HUD для кампаній.
- `scripts/graphics/patch_extra_graphics.py` — `HUD_border_coop.anb`, `battleGameOver.anb`, `theEnd.anb`, `theEndSpecter.anb`, `theEndFrame.anb`.
- `scripts/graphics/pack_patched_anbs.py` — ін’єкція пропатчених `.anb` у `work/dist/*.pak` з перевіркою SHA-256.

---

## Публікація

Готовий `.zip`-архів (із текою `data\` та 13 зміненими `.pak`) варто прикріплювати до **GitHub Releases**, а звідти давати посилання у:
- **Посібнику Steam** (зі скріншотами й інструкцією встановлення);
- **Nexus Mods** (сторінка *Shovel Knight: Treasure Trove*);
- **LBK Launcher** (через форму додавання перекладу на [lbklauncher.com](https://lbklauncher.com) / [Vadko/lbk-launcher](https://github.com/Vadko/lbk-launcher)).
