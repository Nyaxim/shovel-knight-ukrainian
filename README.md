# 🇺🇦 Українська локалізація для Shovel Knight: Treasure Trove

<p>
  <a href="https://lbklauncher.com/games/shovel_knight_treasure_trove/nyaxim"><img src="https://img.shields.io/badge/LBK_Launcher-%D0%92%D1%81%D1%82%D0%B0%D0%BD%D0%BE%D0%B2%D0%B8%D1%82%D0%B8_%D0%B2_1_%D0%BA%D0%BB%D1%96%D0%BA-00B4D8?style=for-the-badge&amp;logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAzMjAgNjA2Ij48ZyBmaWxsPSJub25lIiBzdHJva2Utd2lkdGg9Ijc2IiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiPjxwYXRoIGQ9Ik01NiA1NEwyNzkgMjM1TTI3OSAzOVYyMzVIMzkiIHN0cm9rZT0iI2E4Y2Y5NiIvPjxwYXRoIGQ9Ik0yNjQgNTUyTDQxIDM3MU00MSA1NjdWMzcxSDI4MSIgc3Ryb2tlPSIjZmZhNDdhIi8%2BPC9nPjwvc3ZnPg%3D%3D&amp;labelColor=24292F" alt="LBK Launcher" /></a>&nbsp;&nbsp;&nbsp;<a href="https://steamcommunity.com/sharedfiles/filedetails/?id=3859200238"><img src="https://img.shields.io/badge/Steam-%D0%9F%D0%BE%D1%81%D1%96%D0%B1%D0%BD%D0%B8%D0%BA-171A21?style=for-the-badge&amp;logo=steam&amp;logoColor=white" alt="Посібник Steam" /></a>&nbsp;&nbsp;&nbsp;<a href="https://github.com/Nyaxim/shovel-knight-ukrainian/releases/latest"><img src="https://img.shields.io/github/v/release/Nyaxim/shovel-knight-ukrainian?style=for-the-badge&amp;label=%D0%A0%D0%B5%D0%BB%D1%96%D0%B7&amp;color=2EA44F&amp;logo=github" alt="Останній реліз" /></a>
</p>

Повна українська текстова та графічна локалізація **Shovel Knight: Treasure Trove** (6 354 рядки):

- **Усі 4 сюжетні кампанії:** «Лопата надії» (*Shovel of Hope*), «Чума тіней» (*Plague of Shadows*), «Примара мук» (*Specter of Torment*) та «Король карт» (*King of Cards*).
- **Режим «Сутичка»** (*Shovel Knight Showdown*), карткова гра **Джаустус**, **Подвиги** (*Feats*), меню, описи предметів, реліквій, обладунків і титри.
- **Шрифти з підтримкою української абетки:** `Ґ / ґ / Ї / ї / Є / є / І / і` та апострофа `’` у `pressStart_8`, `04b_03_10`, `pixelCyr_7`.
- **Локалізована графіка:**
  - Головні логотипи («ЛИЦАР ЛОПАТИ»: «СКАРБНИЦЯ», «Лопата надії», «Чума тіней», «Примара мук», «Король карт», а також «СУТИЧКА» у `titleScreenBattle.anb`).
  - Підписи HUD усіх кампаній і кооперативу (`HUD_border*.anb`, включно з `HUD_border_coop.anb`).
  - Екран поразки в *Showdown* (`battleGameOver.anb` — «Кінець гри»).
  - Фінальні заставки («Кінець» у `theEnd.anb`, `theEndSpecter.anb` та `theEndFrame.anb`).

| Параметр | Значення |
|---|---|
| **Автор** | Nyaxim |
| **Версія** | 1.0.2 |
| **Оновлено** | 25.12.2026 |
| **Примітка** | ШІ з редагуванням |

> Якщо натрапите на одруківку чи неточність — пишіть в [Issues](https://github.com/Nyaxim/shovel-knight-ukrainian/issues) зі скріншотом та назвою кампанії/меню.

---

## Як створювався переклад

Основний переклад виконано за допомогою ШІ (**Opus 5.5**) із опорою на власний глосарій і стайлгайд. Верифікацію та вичитку проведено різними моделями (переважно **Gemini Neon / Helium** та **Opus 5.5**), а також вручну внесено точкові правки, стилістичні вибори й адаптацію каламбурів і жартів.

---

## Встановлення (для гравців)

### Варіант 1: через LBK Launcher (рекомендовано)
[LBK Launcher](https://lbklauncher.com) сам знайде гру, встановить переклад і сповістить про оновлення.
1. Завантажте й запустіть [LBK Launcher](https://lbklauncher.com), якщо його ще немає.
2. Відкрийте [сторінку перекладу в LBK Launcher](https://lbklauncher.com/games/shovel_knight_treasure_trove/nyaxim) і натисніть **«Встановити»**.
3. У грі оберіть **Options → Language → Українська**.

### Варіант 2: вручну
1. Завантажте останній архів із розділу [Releases](https://github.com/Nyaxim/shovel-knight-ukrainian/releases/latest).
2. Розпакуйте теку `data` з архіву в корінь гри (`...\Shovel Knight\`) із заміною файлів. Перед цим за бажанням можете зробити бекап.
3. У грі оберіть **Options → Language → Українська** *(переклад замінює слот `German` / `loctext_deu.pak`, російську не чіпає)*.

> **Видалення / відкат:** запустіть **Перевірку цілісності файлів гри** у Steam (або поверніть власний бекап).

**Сумісність:** перевірено на PC (Steam). Оскільки змінюються лише файли `data/*.pak` без патчингу `.exe`, має працювати також у GOG / інших ПК-магазинах, на Steam Deck та Linux (Proton і нативно), але окремо там не тестувалося.

**Також опубліковано:** [посібник у Steam](https://steamcommunity.com/sharedfiles/filedetails/?id=3859200238).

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

# Ін’єкція пропатчених графічних .anb (із work/patched_anbs/) у work/dist/
python .\scripts\graphics\pack_patched_anbs.py

# Пакування релізного .zip-архіву (work/release/ShovelKnight_TreasureTrove_UKR_v<версія>.zip) + SHA-256
python .\scripts\build_zip.py --version 1.0.2

# Безпечне розгортання / відкат у Steam (потребує backup_pak/ та work/dist/)
python .\scripts\deploy.py --dry-run
python .\scripts\deploy.py
python .\scripts\restore.py
```

### Графічні ресурси (`scripts/graphics/`, чистий Python через `scripts/wflz.py`)
- `build_logos_v2.py` — збірка оновлених V2-логотипів із вихідних PNG з вирівнюванням висот і `bounds`.
- `remaster_title_logos.py` — ремастеринг піксель-арту логотипів `titleScreen.anb` і `titleScreenBattle.anb`.
- `patch_title_logo_all.py`, `patch_title_subtitles.py` — логотипи кампаній (`titleScreen.anb`).
- `patch_title_battle.py` — логотип Showdown (`titleScreenBattle.anb`).
- `build_hud_deu.py`, `build_all_campaign_huds.py` — написи HUD для кампаній.
- `patch_extra_graphics.py` — `HUD_border_coop.anb`, `battleGameOver.anb`, `theEnd.anb`, `theEndSpecter.anb`, `theEndFrame.anb`.
- `pack_patched_anbs.py` — ін’єкція пропатчених `.anb` у `work/dist/*.pak` з перевіркою SHA-256.

*(Примітка: скрипти, що генерують логотипи із зовнішніх зображень, наразі містять локальні шляхи до вихідних макетів — за потреби передавайте свої зображення перед запуском.)*
