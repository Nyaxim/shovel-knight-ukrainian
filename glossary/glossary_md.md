# GLOSSARY.md — Shovel Knight: Treasure Trove (EN → UK)

Версія 1.6 (з урахуванням альтернативних варіантів, див. §15) · джерело: `eng_full_for_glossary.txt` (6356 рядків, прочитано повністю: `[SPEAKERS]` ID1–ID225, `[DIALOGUE]`, `[MENUS]`, `[CREDITS]`).
Статус: робочі рішення провідного редактора. Варіанти не звірялися з жодною офіційною українською локалізацією — за наявності затвердженого вендором неймінгу він має пріоритет.

## 0. Як користуватися

- **Колонка UKR містить точний рядок для гри.** Лапки «» і тире — в колонках «Примітка» й у тексті документа — це службова розмітка документа, у гру їх не переносимо. Ігрова типографіка — за `STYLE_GUIDE.md` §5.4 (прямі лапки, дефіс).
- **Рід:** ч. / ж. / с. / мн. Рід — канонічний (Body Swap ігноруємо, див. `STYLE_GUIDE.md`, §5.6).
- **Р.в. / Кл.в.** — родовий і кличний відмінки там, де відмінювання неочевидне.
- Назви всередині тегів `<f cn=...>` відмінюємо всередині тега: `<f cn=sk>Лицаря Лопати</f>`.
- Апостроф у всіх українських формах — лише `’` (U+2019).
- `[!X]` — токен імені, гра підставляє його в **називному відмінку**. Дієслова й прикметники узгоджуємо з канонічним родом персонажа X.
- Якщо термін тут відсутній, а трапляється в ≥2 рядках, його треба додати до глосарію до перекладу рядка, а не вигадувати на місці.

---

## 1. Головні герої, Орден без пощади, ключові персонажі сюжету

| ENG | UKR | Категорія | Примітка / рід / відмінок |
|---|---|---|---|
| Shovel Knight | Лицар Лопати | Головний герой (SoH) | ч. Р.в. Лицаря Лопати, Кл.в. Лицарю Лопати. Канон — ч.р. (ID1). ID2 (F) існує лише для Body Swap. Токени `[!ShoK]`, `[ShoK]`. |
| The Blue Burrower | Синій Копач | Прізвисько ShoK | ч. |
| cerulean coward | блакитний боягуз | Прізвисько ShoK (від BK) | ч. Зберегти алітерацію, якщо вдасться (напр. «блакитний боягуз»). |
| Ghost of Shovels | Привид Лопат | Прізвисько від Кратоса | ч. Пародія на «Ghost of Sparta» → «Привид Спарти». |
| gardener | садівник | Зневажливе звертання Кратоса | ч. |
| Shield Knight | Лицарка Щита | Героїня | ж. Р.в. Лицарки Щита, Кл.в. Лицарко Щита. Токени `[!ShK]`, `[ShK]`. |
| Black Knight | Чорний Лицар | Суперник ShoK | ч. У таблиці мовців — «?», але в тексті скрізь «he/his» → канон ч.р. Кл.в. Чорний Лицарю. Токен `[!BK]`. |
| Terrorpin | Жахерепаха | Скакун Чорного Лицаря (черепаха) | ж. Гра слів terror + terrapin → жах + (ч)ерепаха. Не «Жахопаха»: «паха» — частина тіла. |
| The Enchantress | Чаклунка | Головна антагоністка | ж. Без артикля. Р.в. Чаклунки, Кл.в. Чаклунко. Обрано замість «Чарівниця» і «Чародійка»: звучить темніше й по-народному зловісно. Не «Відьма»: це слово в грі закріплене за гегом Бабці Трясовини («I’M NOT A WITCH!», «old witch» у Сокобарі). У SoH — токени `[!E]`, `[E]`, `[E\|his]her` → канон «вона/її». Не плутати з Magicist (Магічка). |
| Cloaked Figure | Постать у плащі | Замаскована Чаклунка (KK) | ж. Мовець `E_Q`. |
| Dark Queen | Темна Королева | Як Battletoads називають свою лиходійку | ж. Відсилка до Battletoads; ShoK прикладає це до Чаклунки. |
| Order of No Quarter | Орден без пощади | Фракція | ч. Р.в. Ордену без пощади. Скорочення **The Order → Орден** (з великої як власна назва). |
| King Knight | Король-Лицар | Лицар Ордену; герой KoC | ч. Відмінюються обидві частини: Короля-Лицаря, Кл.в. Королю-Лицарю. Токен `[!KK]`. |
| gold knight / goldy / goldfish / King man / shiny charlatan | золотий лицар / золотко / золота рибка / пане королю / блискучий шарлатан | Прізвиська KK | Адаптувати під мовця; «goldfish» (аколітка Яблориба) — тримати рибну тему. |
| Specter Knight | Примарний Лицар | Лицар Ордену; герой SoT | ч. Р.в. Примарного Лицаря. Токен `[!SpK]`. «Spectre Knight» у рядку Edge Farmer — та сама особа, неправильна вимова персонажа. |
| Specty | Примарчик | Прізвисько SpK (від Міссі) | ч. |
| Donovan | Донован | Людське ім’я Примарного Лицаря | ч. Р.в. Донована. |
| Plague Knight | Чумний Лицар | Лицар Ордену; герой PoS | ч. Р.в. Чумного Лицаря. Токен `[!PlK]`. |
| Plaguey / Doctor Knight / bird mask / Plagued one | Чумчик / Лікар-Лицар / пташина маско / о Зачумлений | Прізвиська PlK | Чумчик — від Мони; Лікар-Лицар — від Улуна. |
| Propeller Knight | Пропелерний Лицар | Лицар Ордену | ч. Токен `[!PrK]`. |
| Polar Knight | Полярний Лицар | Лицар Ордену | ч. Токен `[!PoK]`. |
| Mole Knight | Лицар-Кріт | Лицар Ордену | ч. Р.в. Лицаря-Крота. Токен `[!MK]`. |
| Treasure Knight | Лицар Скарбів | Лицар Ордену | ч. Р.в. Лицаря Скарбів. Токен `[!TrK]`. |
| Tinker Knight | Лицар-Механік | Лицар Ордену | ч. Р.в. Лицаря-Механіка. Токен `[!TiK]`. |
| Mona | Мона | Алхімікиня, напарниця PlK | ж. Р.в. Мони. Мовці `NPC_clergy`, `NPC_Mona`. |
| Percy / Sir Percival / Mr. Percy | Персі / сер Персиваль / пан Персі | Кінь-науковець (PoS) | ч. Невідмінюване «Персі». |
| Magicist | Магічка | Продавчиня магії (ID45, ID87) | ж. Розмовне ігрове слово («магічка» — жінка-маг), пасує до іронічного тону гри. Р.в. магічки, Кл.в. магічко. Не «Чаклунка» — зайнято The Enchantress. У PoS Чорний Лицар натякає на ніжні почуття Чумного Лицаря до неї (`PLK_BK_Plains_BossIntro2_01`). |
| Reize | Райз | Юний «лицар-учень» | ч. Р.в. Райза. |
| Dark Reize | Темний Райз | Зіпсований Райз | ч. |
| Nightmare Reize | Кошмарний Райз | Реванш із фінальним босом SoT (Темний Райз, сцени `SPK_Enc_Giga*`) | ч. Ключ `challenge_giga1PK` оманливий: це не PoS. |
| Luan | Луан | Батько Райза, друг Донована | ч. Р.в. Луана. |
| Mom (King Knight’s) | Мама | Мати Короля-Лицаря | ж. Звертання KK: «Мамо!», «Матінко!» (Mother!). Картка «Mom» → «Мама». |
| King Pridemoor | Король Прайдмур | Суддя Джаустусу | ч. Р.в. Короля Прайдмура. ⚠ Не калькувати як «Гордомор»: небажана співзвучність із «Голодомор». |
| Plume and Beaky | Плюм і Дзьобик | Грифоти короля Прайдмура | Імена тварин. |
| Troupple King | Король Яблориб | Суддя Джаустусу; лісовий бог | ч. Р.в. Короля Яблориба. «finned fruitness» → «його плавникова фруктовість». |
| King Birder | Король Птахун | Фальшивий третій суддя | ч. |
| Cardia / Giga Cardia | Кардія / Гіга-Кардія | Таємна гравчиня в Джаустус | ж. |
| Phantom Striker | Фантомний Нападник | Мандрівний суперник (Bolt) | ч. Не «Примарний» — щоб не плутати зі Specter Knight. |
| Phantom Shroud | Фантомний Саван | Плащ/«серветка» Нападника | ч. Жарт: «this is not a blue napkin». |
| Baz / The Baz | Баз / сам Баз | Мандрівний суперник, борець | ч. Р.в. База. Про себе в 3-й особі: «the Baz» → «Баз» або «сам Баз», без артикля. |
| The Great Baz Knight | Великий Лицар Баз | Вигаданий титул База | ч. |
| Mr. Hat | Пан Капелюх | Мандрівний суперник, капелюшник | ч. Р.в. Пана Капелюха. |
| Kratos | Кратос | Гість (God of War) | ч. Athena → Афіна, Hades → Аїд, Olympus → Олімп, Spartan → спартанський. |
| Blades of Chaos | Клинки Хаосу | Зброя Кратоса | мн. |
| Ghost of Sparta | Привид Спарти | Прізвисько Кратоса | ч. |
| Battletoads | Бойові Жаби | Гості (Battletoads) | мн. Узгодити з правовласником, якщо є затверджена назва. |
| Rash / Zitz / Pimple | Реш / Зітц / Пімпл | Бойові Жаби | ч. Власні імена — не перекладаємо. |
| Professor T. Bird | професор Т. Берд | Гість (Battletoads) | ч. Ім’я транслітеруємо, щоб гравці впізнали персонажа Battletoads. |
| The Vulture | Гриф | Корабель професора | ч. |

## 2. NPC (за таблицею `[SPEAKERS]`)

Рід узято з таблиці мовців; там, де стоїть «?», рішення пояснено.

| ENG | UKR | Категорія | Примітка / рід / відмінок |
|---|---|---|---|
| Adventurer | Пригодник | NPC (ID15, ID170) | ч. Здебільшого кінь («rest mah hoofs»). |
| Scholar | Учений | NPC (ID16) | ч. |
| Maiden | Панна | NPC (ID17), кобила | ж. «horse maiden» → «кобилиця-панна». |
| Bag Fellow | Мішконос | NPC (ID18) | ч. |
| Peasant Lady | Селянка | NPC (ID19) | ж. |
| Princess | Принцеса | NPC (ID20) | ж. |
| Troupple (fish) | Яблориб | Риба-посланець (ID21), також ворог і картка | ч. Р.в. яблориба, мн. яблориби. Troupple = trout + apple → яблуко + риба; рядок `SKM_NPC_trouppleGuy_04` сам пояснює склад імені («half trout and half apple»). ⚠ Не транслітерувати «Трупл» (асоціація з «труп»). «Форяблук» (до v1.5) відхилено: звучить штучно. |
| Passmaster | Пасмайстер | Ведучий арени StreetPass (ID26), суперскелет | ч. |
| Barrel Carrier | Бочконос | NPC (ID27) | ч. |
| Peacock Gent | Пан Павич | NPC (ID28) | ч. |
| Deposed King | Скинутий король | NPC (ID29) | ч. «King of Nothing» → «Король Нічого». |
| Hoop Kid | Дівчинка з обручем | NPC (ID30) | ж. |
| Hedge Farmer | Їжак-фермер | NPC (ID31) | ч. Гра hedge/hedgehog. |
| Hedge Pupil | Їжак-учень | NPC (ID95, ID149) | ч. |
| 'edge farmer | Їжак-фермер | Edge Farmer (ID131), кокні-говірка | ч. Той самий персонаж, що Hedge Farmer, але з кокні-вимовою (без h). Переклад свідомо однаковий: українською нічого не «випадає», тому без апострофа. Говірку й каламбури на edge передаємо в репліках через «колючий / гострий» (див. STYLE_GUIDE §6.5). Не «остряк» — це русизм. |
| Ledge farmer | Фермер із кручі | NPC (ID177), ключ `NPC_ledgeHog` | ч. Варіація hedge/ledge. Рима «їжак/круча» в українській неможлива, тому передаємо суть: фермер на кручі. Ключ `ledgeHog` натякає, що це теж їжак. Реплік цього NPC у пошуку я не знайшов, тому перед перекладом перевірте контекст. «Уступ» відхилено: сприймається як калька. |
| Playing Kid | Бігунець | NPC (ID32) | ч. Єдина репліка: «I’m the FASTEST! No one can outrun me!» → «Я НАЙШВИДШИЙ!». Дитина, що граючись бігає селом: «бігунець» передає і дитячість, і біг. |
| Deer Lady | Пані Олениця | NPC (ID33) | ж. |
| Lady Knight | Лицарка | NPC (ID34) | ж. |
| Villager | Селянин | NPC (ID35, ID36) | ч. |
| Horse Adventurer | Кінь-пригодник | NPC (ID37) | ч. |
| Gatherer | Збирачка | NPC (ID38), гриб | ж. |
| Axol | Аксол | NPC (ID40) | ч. |
| Fisherman | Рибалка | NPC (ID41) | ч. (іменник спільного роду, тут ч.р.). Говорить римами. |
| Dancer | Танцівниця | NPC (ID42) | ж. |
| Goatician | Козотактик | NPC (ID43), продавець талонів | ч. Goat + tactician. |
| Gastronomer | Кухмістер | NPC (ID44), підвищує здоров’я | ч. Давнє слово «кухмістер» (головний кухар) пасує до лицарського світу й до «-майстер» у Пасмайстер / Алхімайстер. Р.в. кухмістра. Не «Гастроном» (в укр. це крамниця) і не «Гурман»: він готує, а не куштує (`SKM_NPC_healthGuy_ticket_01`: «I’ll get to work on my best recipe!»). Говорить римами. |
| Grandma Swamp | Бабця Трясовина | Відьма-статистикиня (ID46) | ж. Коронна фраза «I’M NOT A WITCH!». |
| Scrying Glass | Віщувальне дзеркало | Дзеркальна форма Бабці (ID143) | с. як назва; репліки мовця — ж.р. («I’M NOT A MIRROR!»). |
| Croaker | Квакало | Жаба-каламбурист (ID47) | ч. Форма на «-ло» граматично середнього роду, але персонаж чоловічого: узгодження — ч.р. («Квакало сказав»), відмінювання як «дзеркало»: Р.в. Квакала, Дав. Квакалу, Ор.в. Квакалом. Каламбури не зачіпає: «Battle Toader» у `SKM_ToadsCroaker_02` стосується Battletoads, а не імені Croaker. |
| Toader | Ропух | Жаба-буркотун (ID71) | ч. |
| Miner | Шахтар | NPC (ID48) | ч. |
| Troupple Acolyte | Аколіт Яблориба | NPC (ID49, ID152) | ч. |
| Troupple Acolyte (ID178) / Troupple missionary | Аколітка Яблориба / місіонерка Яблориба | NPC KoC (`NPC_kk_trouppleGuyAlt`) | ж. за таблицею мовців. |
| Leo | Лео | NPC (ID50) | ч. |
| Rooster Gent | Пан Півень | NPC (ID51) | ч. |
| Mary Sweets | Мері Світс | Шанувальниця (ID52) | ж. |
| Yoppler | Йоплер | Музикант (ID53, ID155) | ч. |
| automaton | автоматон | NPC (ID54), «?» у таблиці | ч. |
| TMK-500 | TMK-500 | Золотий автоматон (ID156), «?» | ч. Позначення латиницею не змінюємо. |
| juice maid | сокарка | Власниця Сокобару (ID55) | ж. |
| Molly | Моллі | NPC (ID56) | ж. |
| Farrels | Фаррелз | Вартовий на брамі (ID57) | ч. У видимому тексті тільки Farrels; `NPC_farrells` — технічний ключ, його не локалізуємо. |
| Grizzled Seer | Сивий провидець | NPC (ID58, `NPC_tim`) | ч. |
| water carrier | водоноска | NPC (ID59) | ж. |
| Bard | Бард | Музикант, збирач нотних аркушів (ID60, ID104) | ч. |
| airship Enthusiast | аматор дирижаблів | NPC (ID61), півень | ч. |
| Armorer | Бронник | Майстер обладунків (ID62) | ч. |
| Shovel Smith | Лопатний коваль | Удосконалює лопату (ID63) | ч. |
| Chester | Честер | Торговець реліквіями (ID64) | ч. Гра chest (живе в скрині) — у тексті пояснювати контекстом. |
| Dolly / flower dolly | Доллі | NPC (ID65) | ж. |
| Knight | Лицар | Загальний NPC (ID66) | ч. |
| Patron | Відвідувач | Музей (ID67) | ч. |
| Cultured Fellow | Поціновувач мистецтва | Музей (ID68) | ч. |
| Ticketer | Білетер | Зала чемпіонів (ID69) | ч. |
| Goatarmorer | Козобронник | Помічник Бронника (ID72) | ч. |
| ???? (fish head) / Fish Head | ???? / Риб’яча Голова | Таємний NPC (ID73) | ч. |
| Wallace | Воллес | Застава (ID74) | ч. |
| Minion | Посіпака | Посіпаки PlK (ID80–86) | ч. ID83 (F): «посіпака» спільного роду, узгодження ж.р. |
| Kratos / ???? | Кратос / ???? | ID88–90 | ч. |
| Head Guard | Начальник варти | Зала чемпіонів (ID97) | ч. |
| Oolong | Улун | Музична істота (ID98), «?» | ч. — у тексті «he/him» (KK_NPC_w3Minion). Говорить ламаною мовою. |
| ???? (GigaPlague) | ???? | Тінь PlK (ID99) | ч. |
| Goldarmor | Золотолат | Вартовий у золотих латах (ID101, 102, 138) | ч. Мн. Золотолати. |
| ???? (dragon Goldarmor) / Dragon Goldarmor | ???? / Дракон-Золотолат | ID103, костюм у Сутичці | ч. |
| card Bard | Бард-картяр | ID104 | ч. |
| Manny / ???? | Багатько / ???? | Збирач плащів (ID110–111) | ч. Каламбур «We are manny» ≈ many → «Ми... є... Багатько». |
| Rail Rider | Рейкохід | Слуга Ордену (ID112) | ч. |
| Gulper Mage | Маг-ковтун | Слуга TrK (ID113) | ч. |
| Cogslotter | Шестерняр | Слуга TiK (ID114) | ч. |
| Hoppicles | Стрибуль | Слуга MK (ID115) | ч. |
| Boneclang | Кістобряз | Кістяк-слуга (ID116) | ч. |
| Hoverhaft | Летодрюк | Слуга PrK (ID117) | ч. |
| Super Skeleton | Суперскелет | Кістяк-воїн (ID118) | ч. |
| Creech | Кріч | Бармен-гриф у Вежі (ID120) | ч. |
| Birder | Птахун | Птах-ворог; балакучий птахун у KoC (ID121, 141) | ч. Мн. птахуни. |
| Wizzem | Візем | Маг-слуга (ID122, 123, 139) | ч. |
| Hover Meanie | Злюка-літун | Слуга PrK (ID124, 140) | ч. |
| Dark Acolyte | Темний аколіт | Оператор дзеркала (ID126) | ч. |
| Missy | Міссі | Призиває вогники (ID127) | ж. Гра miss (пропущені скрині). |
| Legion / ???? (Varry) | Легіон / ???? | Збирач дивовиж (ID128–129) | ч., говорить «ми». |
| Red | Ред | Закоханий скелет (ID130) | ч. Гра з «red skull»; за потреби — «Червонько» (тоді Scarlet → «Багрянка»). Рішення фіксуємо один раз. |
| Scarlet | Скарлет | Кохана Реда (ID146) | ж. |
| Memmec | Мімік | Скриня-мімік (ID132) | ч. Усталена ігрова назва; Р.в. Міміка. |
| Horace | Горацій | Майстер міні-гри; чемпіон Джаустусу (ID133) | ч. |
| ghost | привид | NPC (ID134) | ч. |
| Tundread | Тундражах | Слуга PoK (ID135) | ч. Tundra + dread. |
| Liquid Samurai | Рідкий самурай | Варта Чаклунки (ID136, 137, 218, 222) | ч. У тексті «it/its» — граматично ч.р., займенник «воно» не вживати. Варіанти: archer → лучник, Swordsman → мечник, Reaver → жнець. |
| battle_random / Random | Випадковий | Вибір персонажа (ID142) | ч. |
| Madam Meeber / Madame Meeber | мадам Мібер | Хрещена фея (ID144) | ж. У джерелі два написання — в укр. одне. |
| Gall | Галл | Тренує «поцілунок смерті» (ID145) | ч. |
| Duelist Di | Дуелянт Ді | Привид-дуелянт (ID150) | ч. за таблицею мовців. |
| Traitorus | Зрадус | Колишній радник Прайдмура (ID151) | ч. Traitor + -us. |
| Barton | Бартон | Кінь-збирач (ID153) | ч. |
| Skip | Скіп | Рибалка (ID154) | ч. |
| Gouache | Гуаш | Художник (ID159) | ч. Як ім’я — ч.р., Р.в. Гуаша. |
| hengineer | Курженерка | Курка-інженерка (ID160) | ж. Hen + engineer. |
| Doe | Доу | Олень-стерновий (ID164) | ч. Гра doe (лань), але персонаж — самець із рогами; «Лань» не вживати. |
| ruffian | шибеник | Кінь-задирака (ID165) | ч. |
| mole minion | кротячий посіпака | ID166 | ч. |
| blorb | слиз | ID167, «?» | ч. Мн. слизи. |
| blazorb | вогнослиз | Вогняний слиз (ID168), «?» | ч. — у тексті «he». |
| card player | картяр | ID169 | ч. |
| spinwulves / spinwulf | крутововки / крутововк | Пси Полярного Лицаря (ID171), «?» | мн. / ч. |
| Lunk | Здоровань | ID172 | ч. |
| Rookie | Новачок | ID173 | ч. |
| Gambler | Гравець | ID174 | ч. |
| Visitor | Відвідувачка | ID175 | ж. |
| old lady | бабуся | ID176, ID221 | ж. |
| Propeller Rat | Пропелерний щур | ID179 | ч. |
| Enchroacher | Чарган | ID180 | ч. чари + тарган. Р.в. Чаргана. |
| Beeto | Кусь | Жук-ворог (ID181) | ч. Р.в. Куся, мн. Кусі, Р.в. мн. Кусів. Жартівлива, мила назва. Родина: Кусь / Прудкусь / Торпекусь. |
| cooper / Cooper | Купер | Капітан-півень «Ширяйкрили» (ID217) | ч. Гра coop (курник). |
| Horzio | Горціо | Таємничий вершник-оповідач (ID219) | ч. |
| vicar of vigor | вікарій Снаги | Привид-продавець (ID220) | ч. |
| Dark Reize | Темний Райз | ID223 | ч. |
| Snow Maiden | Снігова панна | ID225 | ж. ⚠ Не «Снігурочка». |
| Mole minion / Plague Minion | кротячий посіпака / чумний посіпака | Картки | ч. |

## 3. Феї (`Fairy_*`)

Граматичний рід усіх фей — **ж.** (фея), незалежно від статі прототипу (у таблиці мовців стоїть M). Коли мадам Мібер в оригіналі каже про фею «he» (`KK_GladeFairyGodmotherCaught_king`: «He doesn't seem too kingly»), в українському тексті однаково пишемо ж.р. («Щось вона не надто королівська»). Узгоджувати з родом прототипу не можна: вийде «фея… він». Токен `[!Fairy_*]` гра підставляє в називному відмінку, тому речення будуємо так, щоб назва стояла як підмет або присудок: «О! Та це ж [!Fairy_ShoK]! Яка завзята!». Узгодження прикметників і займенників — ж.р. («вона», «ця»). У меню (`fairy_*_title`) — з великої: «Фея лопатства».

| Token | ENG | UKR | Прототип | Примітка |
|---|---|---|---|---|
| Fairy_ShoK | fairy of shovelry | фея лопатства | Лицар Лопати | shovelry ≈ chivalry → лопатство ≈ лицарство. |
| Fairy_PlK | fairy of alchemy | фея алхімії | Чумний Лицар | |
| Fairy_SpK | fairy of torment | фея мук | Примарний Лицар | Узгоджено з «Примара мук». |
| Fairy_KK | fairy of royalty | фея королівськості | Король-Лицар | |
| Fairy_E | fairy of fate | фея долі | Чаклунка | |
| Fairy_ShK | fairy of protection | фея захисту | Лицарка Щита | |
| Fairy_BK | fairy of vigilance | фея пильності | Чорний Лицар | |
| Fairy_PoK | fairy of power | фея сили | Полярний Лицар | |
| Fairy_MK | fairy of toil | фея трудів | Лицар-Кріт | |
| Fairy_PrK | fairy of fancy | фея вишуканості | Пропелерний Лицар | |
| Fairy_TiK | fairy of invention | фея винахідливості | Лицар-Механік | |
| Fairy_TrK | fairy of fortune | фея статків | Лицар Скарбів | fortune = багатство. |
| Fairy_Zubaz | fairy of rejection | фея відмов | Баз | |
| Fairy_Reize | fairy of naiveté | фея наївності | Райз | |
| Fairy_Hat | fairy of hats | фея капелюхів | Пан Капелюх | |
| Fairy_Bolt | fairy of phantoms | фея фантомів | Фантомний Нападник | |
| Fairy_FairyGrandma | fairy of fairies | фея фей | мадам Мібер | «how recursive!» |
| Fairy_toader | fairy of grumpiness | фея буркотливості | Ропух | |
| Fairy_punGuy | fairy of wordplay | фея каламбурів | Квакало | |
| Fairy_trouppleKing | fairy of troupples | фея яблорибів | Король Яблориб | |
| Fairy_trouppleGuy | fairy of following | фея відданості | Аколіт Яблориба | following = бути послідовником. |
| Fairy_Percy | fairy of physics | фея фізики | Персі | |
| Fairy_clergy | fairy of research | фея досліджень | Мона | |
| Fairy_Luan | fairy of guardians | фея опікунів | Луан | |
| Fairy_kingKnightMom | fairy of doting | фея турботи | Мама | |
| Fairy_KingPridemoor | fairy of kingship | фея володарювання | Король Прайдмур | Не «королівськості» — зайнято Fairy_KK. |
| Fairy_airshipHelmsman | fairy of voyaging | фея мандрів | ⚠ див. примітку | Ключ — стерновий (Доу), але опис у `KK_GladeFairyGodmotherCaught_roostergent` («cocky… feathers») — про півня Купера. Уточнити у вендора. |
| Fairy_bard | fairy of song | фея пісні | Бард | |
| Fairy_fishHead | fairy of ???? | фея ???? | Риб’яча Голова | `????` не перекладаємо. |
| Fairy_kk_A | fairy of exploration | фея відкриттів | Бартон | |
| Fairy_PropellerRat | fairy of spinning | фея обертання | Пропелерний щур | |
| Fairy_Enchroacher | fairy of encroachment | фея вторгнення | Чарган | |
| Fairy_Beeto | fairy of patrolling | фея патрулювання | Кусь | |
| Fairy_Birder | fairy of angles | фея кутів | Птахун | Птахуни літають під кутом; є каламбури на angle. |
| Fairy_goldarmor | fairy of heft | фея ваговитості | Золотолат | |

Пов’язані терміни: Fairy Godmother → **хрещена фея**; Fairy Glade → **Феїна галявина**; fairy king → **король фей**; Fairy Follower → **Фея-супутниця**; fairy egg → **яйце феї**; Fairy Wand → **паличка феї**; «boopity boo!» → **«бабіті-бу!»** (фірмове заклинання мадам Мібер, тримати незмінним).

## 4. Бестіарій (вороги та істоти з карток Джаустусу)

Персонажі, вже наведені в розділах 1–3, тут не дублюються.

| ENG | UKR | Рід | Примітка |
|---|---|---|---|
| Beeto / Fleeto | Кусь / Прудкусь | ч. | Жуки; Fleeto = fleet («прудкий») + Beeto. |
| Blitzsteed / Propeller Blitzsteed | Бліцкінь / пропелерний бліцкінь | ч. | |
| Blorb / Blorbsidian / Jumbolorb | Слиз / Слизидіан / Велетослиз | ч. | Слизи. Blorbsidian = blorb + obsidian («слиз» + «обсидіан»); jumbo → «велет». |
| Blazorb | Вогнослиз | ч. | Вогняний слиз. |
| Boneclang Honcho | Кістобряз-ватажок | ч. | |
| Divedrake / Dozedrake / Toadsdrake | Пірнодракон / Дрімодракон / Жабодракон | ч. | |
| Flailarmor / Sumo Goldarmor | Ціполат / Сумо-Золотолат | ч. | Узгоджено із «Золотолат». |
| Griffoth / Griffoth egg | Грифот / яйце грифота | ч. | |
| Invisishade | Невидимара | ж. | |
| Rat King / Ratsploder / Ratsploder King | Щурячий король / Щуровибух / Король щуровибухів | ч. | |
| Tadvolt / Tadfloat | Пуголовольт / Пуголоплав | ч. | tadpole. |
| Zamby | Замбі | ч. | Невідм. |
| Torpeeto | Торпекусь | ч. | torpedo + Beeto. |
| Big Bohto / Bohto | Великий Бохто / Бохто | ч. | |
| Charflounder / Floundair | Вогнекамбала / Летокамбала | ж. | |
| Grapps | Граппс | ч. | |
| Hermittack | Самітнорак | ч. | hermit crab + attack. |
| Kettleleg | Чайнохід | ч. | |
| Macawbe | Макавб | ч. | macaw + macabre. |
| Mantar | Мантар | ч. | |
| Moler | Кротар | ч. | |
| Serprize | Сссюрприз | ч. | serpent + surprise: «ссс» (шипіння) + «сюрприз». Р.в. Сссюрприза. |
| Slimulacra | Слизимулякр | ч. | |
| Teethalon | Зубокіготь | ч. | |
| The Alchemeister | Алхімайстер | ч. | |
| Hootstack | Совостос | ч. | |
| Axolongl | Аксолонг | ч. | Мн. аксолонги. |
| Whippicles | Кригобатіг | ж. | whip + icicles. |
| Clockameleon | Годинникамелеон | ч. | |
| Electrodent | Електрогризун | ч. | |
| Floatsome / Floatsmall | Плавидло / Плавидлик | с. / ч. | |
| Hurlsvelgr | Гурлсвельгр | ч. | Скандинавська стилізація. |
| Lunkeroth | Ланкерот | ч. | Р.в. Ланкерота. |
| Planto | Планто | ч. | |
| Rungstrider | Щаблехід | ч. | |
| Sine Dagger | Синусоїдний кинджал | ч. | |
| The Dinghy Dropper | Шлюпкоскид | ч. | |
| Goldome | Золотокупол | ч. | |
| Birder Bearer | Птахуноносець | ч. | |
| Blubber Meanie | Злюка-товстун | ч. | Пара до «Злюка-літун». |
| Cinderwulf | Сірововк | ч. | cinder → попіл → сірий (колір попелу); пара до «крутововк». |
| Bladescale | Лезолуска | ж. | |
| Tinkerbot | Механобот | ч. | |
| Flarey | Спалахчик | ч. | flare + -y → «спалах» + пестливий суфікс. Не «вогник» — зайнято wisp. |
| Gobcano | Вулкогоб | ч. | |
| The Big Creep | Великий Страшко | ч. | Бос (Eerie Manor). Creep → «страшко». Р.в. Великого Страшка. Префікс «Гіга-» не вживаємо: він закріплений за Гіга-Кардією й ключами `giga*`. |
| Remnant of Fate | Залишок Долі | ч. | Фінальний бос SoH. |
| Corrupted Essence | Зіпсована есенція | ж. | Фінальний бос PoS. |
| The Grand Triumvirate | Великий Тріумвірат | ч. | Фінальний бос KoC. |
| Wizards / Air knight | маги / повітряний лицар | | Загальні назви в описах випробувань. |
| divedrake pals | друзі-пірнодракони | | |

## 5. Кампанії, режими, бренди

| ENG | UKR | Категорія | Примітка |
|---|---|---|---|
| Shovel Knight: Treasure Trove | Shovel Knight: Treasure Trove | Назва гри | Бренд не перекладаємо. |
| Shovel of Hope | Лопата надії | Кампанія 1 | ж. У тексті з лапками за потреби: кампанія «Лопата надії». |
| Plague of Shadows | Чума тіней | Кампанія 2 | ж. |
| Specter of Torment | Примара мук | Кампанія 3 | ж. Узгоджено зі «Примарний Лицар». |
| King of Cards | Король карт | Кампанія 4 | ч. Той самий вислів як титул (`king of cards`) → «король карт». |
| Shovel Knight Showdown | Shovel Knight Showdown | Бренд режиму | У титрах і повідомленнях про розблокування — латиницею. |
| Showdown (режим, `title_battle`, `file_title_battle`) | Сутичка | Режим | ж. В UI великими: СУТИЧКА. |
| Showdown (тип гри «до останнього») | Сутичка | Тип гри | Той самий термін; у контексті протиставлення з Treasure Clash достатньо. |
| Joustus | Джаустус | Карткова гра (KoC) | ч. Р.в. Джаустусу. Транслітерація з вимови joust /dʒaʊst/; каламбури joust/Joustus адаптуємо окремо. |
| Body Swap | Обмін тілами | Режим (лише SoH) | ч. |
| Challenge Mode | Режим випробувань | Режим | |
| New Game Plus / Game+ / Clear+ | Нова гра+ / Гра+ / Пройдено+ | Режим | |
| Co-op / Cooperative | Кооператив / кооперативний | Режим | На вузьких кнопках/вкладках UI (напр. вибір профілю) — "КООП". |
| Sound Test | Тест звуку | Меню | |
| Feats | Подвиги | Досягнення | ч. мн. Одн. — подвиг. «Feat Accomplished:» → «Подвиг здійснено:». Вкладка — ПОДВИГИ. Варіант «Звитяги» відхилено: гравцеві це слово менш зрозуміле. |
| Story (Showdown) | Сюжет | Підрежим | |
| Practice / Targets | Тренування / Мішені | Підрежими | |
| Custom Knight | Власний лицар | amiibo-функція | В UI великими: ВЛАСНИЙ ЛИЦАР. |
| Classic Knight | Класичний лицар | amiibo-функція | |
| Cross-Save | Перехресне збереження | Меню | |
| Digger’s Diary | Щоденник копача | Miiverse-функція | |
| StreetPass / SpotPass / Miiverse / amiibo / Nintendo 3DS / Wii U / PlayStation™Network / Steam / Joy-Con | без змін | Платформи | amiibo — завжди з малої. |
| Yacht Club Games | Yacht Club Games | Розробник | |

## 6. Локації

### 6.1 Світ і мапа (SoH / PoS / SoT)

| ENG | UKR | Рід | Примітка |
|---|---|---|---|
| Tower of Fate | Вежа Долі | ж. | Р.в. Вежі Долі. «the Tower» → «Вежа». |
| Tower of Fate: Entrance / II / Ascent / ???? | Вежа Долі: Вхід / Вежа Долі II / Вежа Долі: Підйом / Вежа Долі: ???? | | |
| Plains / Plains of Passage | Рівнини / Рівнини Переходу | мн. | |
| Pridemoor Keep | Твердиня Прайдмур | ж. | |
| Pridemoor | Прайдмур | ч. | Королівство/місто. |
| Flying Machine | Літальна машина | ж. | Корабель PrK. |
| Lost City | Загублене місто | с. | |
| Iron Whale | Залізний Кит | ч. | Субмарина TrK. |
| Explodatorium | Вибухаторій | ч. | Лабораторія PlK. |
| Clockwork Tower | Годинникова вежа | ж. | |
| The Lich Yard | Ліч-цвинтар | ч. | lich + churchyard. Р.в. Ліч-цвинтаря. |
| Stranded Ship | Застряглий корабель | ч. | |
| Village | Село | с. | |
| Armor Outpost | Застава обладунків | ж. | |
| Troupple Pond / Troupple Grotto / sacred grotto | Яблорибний ставок / Яблорибний грот / священний грот | | |
| Hall of Champions | Зала чемпіонів | ж. | |
| Juice Bar | Сокобар | ч. | |
| Aerial Anvil | Повітряне Ковадло | с. | Дирижабль Бронника. |
| Fort Klop | Форт Клоп | ч. | ⚠ «клоп» в укр. — комаха. Залишаємо (власна назва), QA має знати. |
| Reliquary | Релікварій | ч. | |
| Shovelsmith | Лопатна кузня | ж. | Пункт мапи. |
| Streetpass Arena | Арена StreetPass | ж. | |
| shortcut? | Короткий шлях? | | Катапульта Персі. |
| Forest of Phasing / Knuckler’s Quarry / Frigid Flight | Ліс фазування / Кастетний кар’єр / Морозний політ | | Курси реліквій SoH. |
| Forest of Fishing / Bottomless Quarry / Shivering Sprint | Ліс рибалки / Бездонний кар’єр / Тремтливий спринт | | Курси PoS. |
| Mysterious Area | Загадкова місцина | ж. | |
| Bonus - Pridemoor Keep / Bonus - Iron Whale / Bonus! | Бонус - Твердиня Прайдмур / Бонус - Залізний Кит / Бонус! | | |
| Encounter - X | Зустріч - X | | Шаблон. |
| Lair of X | Лігво: X | | Шаблон; з `[!KK]` — «Лігво: [!KK]» (називний). |
| LOCKED GATE / Defeat X / Clear Explodatorium | ЗАМКНЕНА БРАМА / Здолайте: X / Пройдіть Вибухаторій | | Шаблон «Здолайте: [!KK]» тримає токен у називному. |
| Potionarium | Зіллярій | ч. | Лабораторія Мони. |
| Undervillage | Підсілля | с. | |
| Torque Lifts | Торсійні підйомники | мн. | |
| Explodatorium hideout / secret entrance | схованка / таємний вхід | | |
| Lich Yard hideout | схованка | ж. | |
| endless parapet | нескінченний парапет | ч. | Міні-гра Горація. |
| dark portal / Magic Mirror | темний портал / Чарівне дзеркало | ч. / с. | |
| Mirror of Fate | Дзеркало Долі | с. | Showdown. |
| Memory of Adventure / Memory of Conflict | Спогад про пригоду / Спогад про сутичку | ч. | Сепія-рівні SoT. |
| Hero Registry | Реєстр героїв | ч. | Згадка Барда. |
| Bard College | Бардівський коледж | ч. | |
| troupple pond | яблорибний ставок | ч. | З малої в репліках. |

### 6.2 Рівні та місця King of Cards

| ENG | UKR | Примітка |
|---|---|---|
| Pridemoor Kingdom / Troupple Kingdom / Birder Kingdom / The Tower of Fate | Королівство Прайдмур / Королівство Яблорибів / Королівство Птахунів / Вежа Долі | Назви світів. |
| The Glidewing | Ширяйкрила | ж. Дирижабль Купера («she»). У діалогах — у прямих лапках `"Ширяйкрила"`. |
| The Homestead | Родинна садиба | |
| Valley of Dawn | Долина Світанку | |
| Mossy Mountain | Мохова гора | |
| Spectral Ravine | Примарна ущелина | |
| Ectoplasm Chasm | Ектоплазмова прірва | |
| Sunken Town | Затоплене містечко | |
| Bounding Battlements | Стрибучі бастіони | |
| Enchanted Conclave | Зачарований конклав | |
| Grand Hall | Велика зала | |
| House / Cavern / Crag / Tower of Joustus | Дім / Печера / Скеля / Вежа Джаустусу | Чотири «доми» Джаустусу. |
| Backyard Lab | Лабораторія на подвір’ї | |
| Duelist’s Grave | Могила дуелянта | |
| Turncoat’s Tower | Вежа перебіжчика | Пов’язано з Turn Coat. |
| Card Chest / Gold Chest | Скриня з картою / Скриня із золотом | |
| Seer’s Study | Кабінет провидця | |
| Old King’s Crypt | Крипта старого короля | |
| Rolling Roadhouse | Корчма перекидів | Курс перекидів. |
| Eerie Manor | Моторошний маєток | |
| Excavation Station | Розкопна станція | |
| Goo Gorge | Слизова ущелина | |
| Bohto’s Big Bounce | Великий стрибок Бохто | |
| Lunkeroth’s Lagoon | Лагуна Ланкерота | |
| Deep Sea Trench | Глибоководна западина | |
| Ratsploder Runway | Злітна смуга щуровибухів | |
| Pressure Plant | Завод тиску | |
| Alchemical Aqueducts | Алхімічні акведуки | |
| Floating Frog Fen | Болото плавучих жаб | |
| Axolongl Alcove | Ніша аксолонгів | |
| Royal Pond | Королівський ставок | |
| Bubbling Bayou | Булькотлива затока | |
| Volcanic Vault | Вулканічне сховище | |
| Sprinter’s Shoals | Мілини спринтера | |
| Sunken Stockpile | Затоплений склад | |
| Gatherer’s Grove | Гай збирачки | |
| Slippery Summit | Слизька вершина | |
| Spinwulf Sanctuary | Притулок крутововків | |
| Shock Assembly | Шоковий конвеєр | |
| Torque Lift Torsion | Скрут торсійних підйомників | |
| Aerial Brigade | Повітряна бригада | |
| Ladder Factory | Драбинна фабрика | |
| Heavyweight Heights | Висоти важковаговиків | |
| Cyclone Sierra | Циклонна сьєрра | |
| Birder Platform Bonus | Бонус: платформи птахунів | |
| fancy shop | модна крамниця | Крамниця Пана Капелюха (у всіх кампаніях). |
| Void Crater / crater of the void of darkness | Кратер порожнечі / кратер порожнечі темряви | |
| King’s Roost / King’s Roost? | Королівське сідало / Королівське сідало? | |
| Lover’s Vista | Краєвид закоханих | |
| Gyro Foundry | Гіроливарня | |
| Sealed Cellar | Запечатаний льох | |
| Ice House | Льодовня | |
| Shrouded Spires | Оповиті шпилі | |
| Lava Well | Лавовий колодязь | |
| Warp Wrap Keep | Твердиня переносів | |
| Birder Bluffs | Птахунові Скелі | мн. |
| lost hot tub | загублена купальня | Жарт MK про «Lost City». |

### 6.3 Арени Сутички (`map_battle_*`, формат «Локація-\nарена»)

| ENG | UKR |
|---|---|
| Explodatorium-\npotion drains | Вибухаторій-\nзіллєві стоки |
| Flying machine-\nfleet tour | Літальна машина-\nоглядини флоту |
| stranded ship-\ngrinding glaciers | Застряглий корабель-\nскреготливі льодовики |
| Colosseum-\nmorningstar arena | Колізей-\nарена ранкової зорі |
| event horizon-\ncelestial plane | Горизонт подій-\nнебесна площина |
| campsite-\ndream | Табір-\nсон |
| Colosseum-\ntriad hill | Колізей-\nпагорб тріади |
| wilderness-\nProving Grounds | Дикі землі-\nвипробувальний полігон |
| Birder Bluffs-\nshifting balcony | Птахунові Скелі-\nрухомий балкон |
| village-\nHouse of Joustus | Село-\nДім Джаустусу |
| Clockwork Tower-\npiston furnace | Годинникова вежа-\nпоршнева піч |
| tower of fate-\nmirror chamber | Вежа Долі-\nдзеркальна зала |
| undervillage-\nPotionarium | Підсілля-\nЗіллярій |
| Pridemoor keep-\ncastle tour | Твердиня Прайдмур-\nоглядини замку |
| troupple grotto-\naxolongl cave | Яблорибний грот-\nпечера аксолонгів |
| lost city-\ngoo gorge | Загублене місто-\nслизова ущелина |
| Tower of Fate-\nspires | Вежа Долі-\nшпилі |
| Tower of Fate-\nstronghold Tour | Вежа Долі-\nоглядини твердині |
| Iron Whale-\nTreasure Vault | Залізний Кит-\nскарбниця |
| Plains-\ngrassy clearing | Рівнини-\nтрав’яна галявина |
| Village-\nTown Center | Село-\nцентр |
| Troupple grotto-\nroyal pond | Яблорибний грот-\nкоролівський ставок |
| Clockwork Tower-\ngear factory | Годинникова вежа-\nшестернева фабрика |
| stranded ship-\nwaterlog brig | Застряглий корабель-\nзатоплений карцер |
| flying machine-\nsky deck | Літальна машина-\nнебесна палуба |
| lich yard-\nmausoleum | Ліч-цвинтар-\nмавзолей |
| Pridemoor keep-\nhall of springs | Твердиня Прайдмур-\nзала пружин |
| lost city-\nmagma basin | Загублене місто-\nмагмовий басейн |
| village-\narmor outpost | Село-\nзастава обладунків |
| Colosseum-\nPercy’s Targets | Колізей-\nмішені Персі |

### 6.4 Режим випробувань (`challenge_*`)

Шаблон боса: **Rematch: X → Реванш: X**. Шаблон Джаустусу: **Joustus: X → Джаустус: X**. Описи випробувань перекладаються на етапі рядків.

| ENG | UKR | Примітка |
|---|---|---|
| Dagger Dash | Кинджальний ривок | |
| Double Bubble | Подвійна бульбашка | |
| Super Jump Scourge | Кара суперстрибка | |
| Dirt Clod Dive | Пірнання по грудках | |
| Tick Tock Tower | Тік-так-вежа | |
| Extendo Retracto | Висунь-засунь | |
| Birder Herder | Пастух птахунів | Рима — бажано зберегти. |
| Storms a Brewing | Буря назріває | |
| Skull Mania | Черепоманія | |
| Anchors Aweigh | Якір підняти! | Морська команда. |
| Gooey Gears | Слизькі шестерні | |
| Chunder Dragon | Дракон-нудотик | Веселковий «вомітінг»; м’яко. |
| Hot Hot Hot | Гаряче, гаряче, гаряче | |
| Water Tower Climb | Підйом водонапірною вежею | |
| Pugilist’s Plunge | Пірнання кулачного бійця | |
| Unarmed Ascent | Беззбройний підйом | |
| Hyper Trowel | Гіперлопатка | Каламбур travel/trowel — шукати кращий. |
| Cog Bounce Chaos | Шестерневий хаос | |
| Dragon Chase Race | Перегони за драконом | |
| Defeat and Conquer | Розбий і володарюй | Пародія на «розділяй і володарюй». |
| Ladder Leaper | Драбинний стрибун | |
| Grave Robber | Розкрадач могил | |
| Fleet Flight | Прудкий політ | |
| Vats all, Folks! | Ось і чан, друзі! | Пародія на «That’s all, folks». |
| Cluster Bomb Clamber | Касетне скелелазіння | |
| Gear Grinder | Шестерня-м’ясорубка | |
| Missile Ride Mayhem | Ракетний безлад | |
| Scrollin’ In The Rain | Скролимо під дощем | Пародія на «Singin’ in the Rain». |
| Pitch’em and Switch’em | Кидай і клацай | |
| Peacetime Climb | Мирний підйом | |
| Diving Dash | Пірнальний ривок | amiibo |
| Anchor Management | Якір-терапія | Пародія на anger management. |
| Bomb Burst Bounce | Вибухові відскоки | |
| Log Toggler | Колодоперемикач | |
| Shadow Boxing | Бій з тінню | |
| goo boogaloo | Слизовий бугі-вугі | |
| Zap ’n’ Flap | Бзик-махик | |
| Fly Fission | Мушачий розпад | |
| Tectonic Plains | Тектонічні рівнини | |
| Plague Invaders | Чумні загарбники | Пародія на Space Invaders. |
| Leaping Lanterns | Стрибучі ліхтарі | |
| money mirror | Грошове дзеркало | |
| hover plume havoc | Безлад із ширяльним пером | |
| Ring around the Birder | Хоровод довкола птахуна | |
| Axolongl Ascent | Аксолонговий підйом | |
| Air to the Thrown | Повітряний престолонаслідник | heir to the throne. |
| Get Rich Quick | Швидке збагачення | |
| whirl lord | Володар виру | |
| Dirt Clod Bash | Таран по грудках | |
| Saber Survival | Виживання з шаблею | |
| Delving Duo / Switch Hitters / Alternating Arsenal / Tandem Travels / Dead Weight | Копальний дует / Перемикачі / Почерговий арсенал / Тандемні мандри / Мертвий вантаж | Кооперативні. |
| Spider Scythe Sniper | Снайпер павучої коси | |
| Dirt Clod Dash | Ривок по грудках | |
| pro scythe slidin’ | Про-ковзання на косі | |
| Streamlined Grind | Обтічне ковзання | |
| Lunkeroth’s sunken Rodeo | Підводне родео Ланкерота | |
| The Floor is Lava | Підлога - це лава | |
| cannonball hall | Зала гарматних ядер | |
| Beeto’s Big Break | Великий прорив Куся | |
| Sickle Striker | Серпоборець | |
| Pipes and Patience | Труби й терпіння | |
| Tranquil Tower | Тиха вежа | |
| Know your Roll | Знай свій перекид | Пародія на know your role. |
| Bubble Frog Bog | Болото бульбашкової жаби | |
| Robot Relay | Робоестафета | |
| Battery bash | Батарейний таран | |
| Rematch: Zitz in the Wookie Hole / Pimple in the Turbo Tunnel / Rash and the ’Toads | Реванш: Зітц у Вукі-норі / Пімпл у Турботунелі / Реш і Жаби | Назви рівнів Battletoads; звірити з правовласником. |
| Rematch: Remnant of Fate / Corrupted Essence / The Big Creep / The Grand Triumvirate / Giga Cardia / Nightmare Reize | Реванш: Залишок Долі / Зіпсована есенція / Великий Страшко / Великий Тріумвірат / Гіга-Кардія / Кошмарний Райз | |

## 7. Shovel of Hope: реліквії, обладунки, удосконалення

| ENG | UKR | Категорія | Примітка |
|---|---|---|---|
| Relic / Relics (tab) | реліквія / РЕЛІКВІЇ | Тип допоміжної зброї SoH | ж. |
| Shovel Blade | Лопата-клинок | Основна зброя | ж. Р.в. Лопати-клинка. |
| Flare Wand | Вогняна паличка | Реліквія | ж. |
| Propeller Dagger | Пропелерний кинджал | Реліквія | ч. |
| Dust Knuckles | Пилові кастети | Реліквія | мн. |
| Fishing Rod | Вудка | Реліквія | ж. |
| Alchemy Coin | Алхімічна монета | Реліквія | ж. |
| Mobile Gear | Рухома шестерня | Реліквія | ж. |
| Phase Locket | Фазовий медальйон | Реліквія | ч. |
| Chaos Sphere | Сфера хаосу | Реліквія | ж. |
| War Horn | Бойовий ріг | Реліквія | ч. |
| Throwing Anchor | Метальний якір | Реліквія | ч. |
| Troupple Chalice | Яблорибний келих | Реліквія | ч. «chalice» самостійно → «келих». |
| Ichor | іхор | Речовина в келиху | ч. Жарт про вимову «EYE-CORE» — див. STYLE_GUIDE §6. |
| Ichor of Renewal / Boldness / Fortune | Іхор відновлення / відваги / фортуни | Іхори | ч. |
| Ichor of Fortitude | Іхор стійкості | Предмет Сутички | ч. |
| Stalwart Plate | Стійкі лати | Обладунок | мн. «stalwart» також прикметник ShoK → «стійкий». |
| Conjurer’s Coat | Плащ заклинача | Обладунок | ч. |
| Dynamo Mail | Динамо-кольчуга | Обладунок | ж. |
| Mail of Momentum | Кольчуга інерції | Обладунок | ж. |
| Ornate Plate | Пишні лати | Обладунок | мн. |
| Final Guard | Остання варта | Обладунок | ж. |
| Toad Gear | Жаб’яче спорядження | Обладунок (Battletoads) | с. |
| Armor of Chaos | Обладунок Хаосу | Обладунок (Kratos) | ч. |
| Charge Handle | Руків’я заряду | Удосконалення | с. |
| Trench Blade | Окопне лезо | Удосконалення | с. |
| Drop Spark / Ground Spark | Іскра падіння / Земна іскра | Удосконалення / техніка | ж. |
| Grave Digger’s Shovel | Лопата гробокопача | Артефакт | ж. |
| Curious Map | Дивна мапа | Артефакт | ж. |
| Healthy Meal / Magic Drink | Ситна страва / Магічний напій | Удосконалення | |
| Health Capacity / Magic Capacity | Запас здоров’я / Запас магії | Спорядження | |
| Meal Ticket | Талон на харчі | Предмет | ч. Мн. талони на харчі. |
| Music Sheet | нотний аркуш | Колекційний предмет | ч. «song scroll» в описі подвигу — той самий предмет → «нотний аркуш». |
| Play Coin | ігрова монета | 3DS-валюта | ж. |
| Apple / Chicken | Яблуко / Курка | Їжа | Турки (turkeys) → «індички». |
| Charge Slash / Dig Slash / Shovel Drop | Заряджений удар / Копальний удар / Лопатне піке | Техніки | Лопатне піке — стрибок лопатою вниз (pogo). |

## 8. Plague of Shadows: алхімія

| ENG | UKR | Категорія | Примітка |
|---|---|---|---|
| Arcana | аркана | Допоміжна зброя PoS | ж. Збірне: «аркана» без мн. у UI. |
| Alchemy / ALCHEMY (tab) | алхімія / АЛХІМІЯ | Система | ж. |
| Alchemy Power / Power Bar / POWER (HUD) | алхімічна енергія / шкала енергії / ЕНЕРГІЯ | Ресурс | ж. Не «снага» — зайнято Vigor. |
| Alchemy Power Upgrade | Підсилення алхімічної енергії | Удосконалення | |
| Bomb / BOMB | бомба / БОМБА | | ж. |
| Bomb burst / BURST | вибуховий ривок / РИВОК | Рух | ч. |
| Case / Casing | оболонка | Частина бомби | ж. |
| Bounce / Float / Lob / Orbit / Drop / Whirl Casing | Відскокова / Ширяльна / Навісна / Орбітальна / Скидна / Вихрова оболонка | Оболонки | |
| Fuse | запал | Частина бомби | ч. |
| Impact / Long / Quick / Remote / Standard / Sentry Fuse | Ударний / Довгий / Швидкий / Дистанційний / Стандартний / Вартовий запал | Запали | |
| Powder | порох | Частина бомби | ч. |
| Black / Cascade / Cluster / Component / Sparkler / Tracer Powder | Чорний / Каскадний / Касетний / Складовий / Бенгальський / Трасувальний порох | Порохи | |
| Basic / Spin / Frost / Float / Bullet Burst | Базовий / Обертовий / Морозний / Ширяльний / Кульовий ривок | Ривки | |
| Big Boom | Великий Бабах | Аркана | ч. |
| Smoke Bomb | Димова бомба | Аркана | ж. |
| Bait Bomb | Бомба-принада | Аркана | ж. |
| Vat | Чан | Аркана | ч. |
| Fleet Flask | Прудка пляшка | Аркана | ж. Алітерація П–П замість F–F. |
| Berserker’s Brew | Варево берсерка | Аркана | с. |
| Leech Liquid | П’явкова рідина | Аркана | ж. |
| Staff of Surging / Staff of Striking | Палиця злету / Палиця ударів | Аркана | ж. |
| Health Tonic / Health Tonic Max / TONIC | Тонік здоров’я / Тонік здоров’я (макс.) / ТОНІК | Зілля | ч. |
| health bubble | бульбашка здоров’я | Ефект тоніка | ж. |
| Tonic Bag / Big Tonic Bag | Торба тоніків / Велика торба тоніків | Спорядження | ж. |
| Cipher Coin | шифрова монета | Валюта досліджень Мони | ж. |
| Scrap Sheet / paper | клапоть паперу / папір | Колекційний предмет (для Персі) | ч. |
| Relic Heap / useless relics | купа реліквій / непотрібні реліквії | Обмін у Честера | ж. |
| Chemical Coated Cloak | Плащ із хімпокриттям | Обладунок | ч. |
| Crystallized Cloak | Кристалізований плащ | Обладунок | ч. |
| Ward Robe | Гард-роба | Обладунок | ж. Каламбур wardrobe → гардероб; «гард» = захист. |
| Dandy Duds | Чепурне лахміття | Обладунок | с. |
| Treasure Trappings | Скарбові шати | Обладунок | мн. |
| Goo Garment | Слизовий одяг | Обладунок | ч. «Одежа» — не літературна форма. |
| Pandemonium Chalice / Pandemonium Cloak | Келих Пандемонію / Плащ Пандемонію | Секретні предмети | ч. |
| Essence / essence of Avarice | есенція / есенція Жадібності | Сюжетний інгредієнт | ж. |
| ultimate potion | абсолютне зілля | Мета PoS | с. |
| Dynamo Decanter | Динамо-декантер | Пристрій Мони | ч. |
| torsion rod | торсійний стрижень | Деталь катапульти | ч. |
| Doctor Knight | Лікар-Лицар | Як Улун кличе PlK | ч. |

## 9. Specter of Torment: дивовижі, плащі, ресурси

| ENG | UKR | Категорія | Примітка |
|---|---|---|---|
| Curio / CURIOS (tab) | дивовижа / ДИВОВИЖІ | Допоміжна зброя SoT | ж. |
| Will / WILL | воля / ВОЛЯ | Здоров’я SpK | ж. |
| Darkness / DARKNESS | темрява / ТЕМРЯВА | Енергія дивовиж | ж. |
| Willful Wisp / Darkness Wisp / wisp | Вогник волі / Вогник темряви / вогник | Удосконалення | ч. |
| wisp chest | скриня вогника | Скриня | ж. |
| Red Skull | червоний череп | Колекційний предмет | ч. |
| Keepsake Locket | Пам’ятний медальйон | Сюжетний артефакт | ч. Не плутати з Phase Locket (Фазовий медальйон). |
| amulet | амулет | Сюжетний артефакт | ч. |
| Throwing Sickle | Метальний серп | Дивовижа | ч. |
| Spider Scythe | Павуча коса | Дивовижа | ж. |
| Dread Talon | Жахливий кіготь | Дивовижа | ч. |
| Bounding Soul | Стрибуча душа | Дивовижа | ж. |
| Shadow Mirror | Тіньове дзеркало | Дивовижа | с. |
| Will Skull | Череп волі | Дивовижа | ч. |
| Barrier Lantern | Бар’єрний ліхтар | Дивовижа | ч. |
| Hover Plume | Ширяльне перо | Дивовижа | с. |
| Judgment Rush | Ривок суду | Дивовижа | ч. |
| Chronos Coin | Монета Хроноса | Дивовижа / предмет Сутички | ж. |
| Skeletal Sentry | Кістяний вартовий | Дивовижа | ч. |
| Caltrops | Шипи-часник | Дивовижа | мн. «часник» — військовий термін. |
| scythe | коса | Зброя SpK | ж. |
| Dash Slash | ривковий удар | Техніка | ч. |
| Crimson Cloak | Багряний плащ | Плащ | ч. |
| Striker’s Shawl | Шаль Нападника | Плащ | ж. Узгоджено з Фантомним Нападником. |
| Rail Mail | Рейколати | Плащ | мн. rail + mail; читається легше, ніж «Рейкольчуга». |
| Raiment of Risk | Шати ризику | Плащ | мн. |
| Cloak of Clemency | Плащ милосердя | Плащ | ч. |
| Ghostly Garb | Примарне вбрання | Плащ | с. |
| Donovan Set | Комплект Донована | Плащ/костюм | ч. |
| Lich Lord (costume) | Ліч-володар | amiibo-костюм | ч. |
| Cold Shoulder | Крижана зневага | Поза очікування | ж. Ідіома give the cold shoulder. |
| bounty (magic mirror) | нагорода за голову | | ж. |

## 10. King of Cards: родові цінності, обладунки, укази

| ENG | UKR | Категорія | Примітка |
|---|---|---|---|
| Heirloom / HEIRLOOMS (tab) | родова цінність / РОДОВІ ЦІННОСТІ | Допоміжна зброя KoC | ж. Не «реліквія» — зайнято Relic. Якщо вкладка не вміщається — «ЦІННОСТІ». |
| Vigor | снага | Енергія цінностей | ж. Р.в. снаги. |
| Health & Vigor | Здоров’я і снага | Спорядження | |
| Hearty Meat Pie / Vigor Cream Pie | Ситний м’ясний пиріг / Кремовий пиріг снаги | Удосконалення від Мами | ч. |
| Merit Medal / hero of merit | медаль за заслуги / герой заслуг | Валюта KoC | ж. |
| Shoulder Bash / shoulder of bashing | плечовий таран / плече тарану | Основна атака KK | ч. / с. |
| roll / Blast Roll | перекид / Вибуховий перекид | Техніка / здібність | ч. |
| spin | обертання | Стан KK після тарану | с. |
| Dueling Glove | Дуельна рукавичка | Цінність | ж. |
| Rat Bombardier | Щур-бомбардир | Цінність | ч. |
| Scepter of Swiftness | Скіпетр стрімкості | Цінність | ч. |
| Scorching Saber | Палюча шабля | Цінність | ж. |
| Horns of Heralding | Сурми глашатая | Цінність | мн. |
| Gyro Boots | Гірочоботи | Цінність | мн. |
| Turn Coat | Плащ-перевертень | Цінність | ч. Каламбур turncoat = зрадник. |
| Propeller Blitzsteed | Пропелерний бліцкінь | Цінність | ч. |
| Bubble Frog | Бульбашкова жаба | Цінність | ж. |
| Healing Hammer | Цілющий молот | Цінність | ч. |
| King’s Costume | Королівський костюм | Обладунок | ч. |
| Lightweight Plate | Полегшені лати | Обладунок | мн. |
| Vestments of Vigor | Ризи снаги | Обладунок | мн. |
| Battery Brigandine | Батарейна бригантина | Обладунок | ж. |
| Rodent Regalia | Щурячі регалії | Обладунок | мн. |
| Resplendent Cape | Сяйна мантія | Обладунок | ж. |
| Ultimate Supreme (costume) | Ультимативний верховний | amiibo-костюм | ч. |
| Impact Sparks / Wealth Whirl / Healing Tears | Ударні іскри / Вир багатства / Цілющі сльози | Здібності корони | |
| Display Overhaul / Original display | Оновлений інтерфейс / Початковий інтерфейс | Розкішні речі | |
| Silver Plating / Gold Plating / Original plating | Срібне / Золоте / Початкове покриття | Розкішні речі | |
| Gilded Deck / original deck | Позолочена колода / початкова колода | Розкішні речі | |
| Family Portrait | Родинний портрет | Розкішна річ | ч. |
| fancy things | розкішні речі | Категорія | |
| Decree | указ | Одноразовий предмет | ч. |
| Decree of Destruction / Rejuvenation / Soaring | Указ руйнування / омолодження / ширяння | Укази | Не «відновлення» — зайнято Ichor of Renewal. |
| King’s Chair | Королівське крісло | Поза очікування | с. |
| True Love’s Rose | Троянда справжнього кохання | Предмет | ж. |
| rat rope | щуряча мотузка | Повернення на дирижабль | ж. |
| Card Crystal | Картковий кристал | Предмет | ч. |

## 11. Джаустус (карткова гра)

| ENG | UKR | Примітка |
|---|---|---|
| Joustus | Джаустус | ч. «Joust» як дієслово/іменник (let’s Joust) → «зіграймо в Джаустус» / «двобій». |
| Joustus Crown | Корона Джаустусу | ж. |
| Joustus judge(s) | суддя / судді Джаустусу | ч. |
| king of cards (title) | король карт | ч. |
| House of Joustus | Дім Джаустусу | ч. |
| champion (of a House) | чемпіон | ч. |
| deck / library / hand | колода / бібліотека / рука | |
| Deck Builder / Edit Deck | Конструктор колоди / Редагувати колоду | |
| gem | самоцвіт | ч. Ідентично загальному «gem». |
| Gem Sweep | Самоцвітна зачистка | ж. |
| push / place | штовхнути / покласти | Дієслова правил. |
| arrow / opposing arrow / pushing arrow | стрілка / зустрічна стрілка / штовхальна стрілка | ж. |
| open square / graveyard square / pit / rock / wall | вільна клітинка / цвинтарна клітинка / яма / камінь / стіна | |
| Standard / Double / Bomb / Switch / Wall / Count(down) / Conveyor / Slam / Grave / Cascade | Стандартна / Подвійна / Бомба / Перемикач / Стіна / Відлік / Конвеєр / Гуп / Цвинтарна / Каскадна | Типи карт і фільтрів. |
| Unique / Common | Унікальна / Звичайна | Рідкісність. |
| Discovered / Sequential / Undiscovered | Відкриті / За номером / Невідкриті | Фільтри. |
| Mystery Card (Level 1–4) | Таємнича карта (рівень 1–4) | ж. |
| Cheat / Cheat Card | Шахрайство / Шахрайська карта | |
| Play ’em all / Gem Thief / Beeto Swap | Усі на стіл! / Злодій самоцвітів / Обмін на Кусів | Шахрайські карти. |
| Reclaim / Reclaim All / Lost Cards Reclaimed | Повернути / Повернути всі / Втрачені карти повернуто | |
| Owner | Власник | |
| Forfeit (game) | Здатися | |
| Boss Power: Transmutation / Meteor Smash / Dire Dig Out / Chrono Shock | Сила боса: Трансмутація / Метеорний удар / Жахливий підкоп / Хроношок | |
| Joustus Colors | Кольори Джаустусу | Налаштування. |
| JOUSTUS FREE PLAY | ДЖАУСТУС: ВІЛЬНА ГРА | |

## 12. Сутичка: типи гри та предмети

| ENG | UKR | Примітка |
|---|---|---|
| Game Type | Тип гри | |
| Treasure Clash | Битва за скарби | ж. |
| Timed Match | Бій на час | ч. |
| Chester’s Choice | Вибір Честера | ч. |
| Stock | Запас | ч. «Single Stock» → «Одне життя». |
| Hazards | Небезпеки | |
| Stage Choice | Вибір арени | |
| Auto-Balance | Автобаланс | |
| Sudden Death | Раптова смерть | |
| Overtime | Додатковий час | |
| Gem Goal | Мета: самоцвіти | |
| KO / K.O. | Нокаут / НОК. | У вузьких колонках — «НОК.». |
| Draw / Stalemate | Нічия / Пат | |
| CPU | ШІ | В іменах слотів `C%i` не змінюємо. |
| Repeller | Відштовхувач | |
| berserker bee | бджола-берсерк | |
| Griffoth egg / Birder egg / fairy egg | яйце грифота / яйце птахуна / яйце феї | |
| Bubble / item Bubbles / item Platters | бульбашка / бульбашки з предметами / таці з предметами | |
| Witherbolt | Гнилоблискавка | |
| Fairy Wand | Паличка феї | |
| bomb / bubble bomb / platter bomb / Siege Bomb | бомба / бульбашкова бомба / бомба на таці / облогова бомба | |
| Chicken Wings | Курячі крильця | Каламбур: літальна курка. |
| warping glass | скло перенесення | Предмет телепортує (див. warp floor, `mirror_play: Warp`). |
| Cube of Zorix | Куб Зорікса | |
| boom basket | бабах-кошик | |
| Propeller Pack | Пропелерний ранець | |
| Slamvil | Гупковадло | slam + anvil. |
| Remnant Spiral | Спіраль Залишку | Відсилка до Remnant of Fate. |
| Cheats: High Jump / fast run / giant characters / slow motion / fast motion / 4X Damage / Ignore Player Damage / Beeto breach / forever fairies / Strong knockback / 2 Health Max / hurricane / KO drops all gems | Високий стрибок / швидкий біг / велетенські персонажі / сповільнення / прискорення / шкода x4 / без шкоди від гравців / навала Кусів / вічні феї / сильне відкидання / макс. 2 серця / ураган / нокаут - втрата всіх самоцвітів | Чит-опції (ASCII `x` і дефіс `-` безпечні для всіх шрифтів). |

## 13. Загальні ігрові терміни та UI

| ENG | UKR | Примітка |
|---|---|---|
| gold / Gold (HUD) | золото / ЗОЛОТО | с. |
| gem(s) | самоцвіт(и) | ч. |
| treasure / riches / loot | скарб / багатства / здобич | |
| health / max health / health heart | здоров’я / макс. здоров’я / серце здоров’я | с. |
| magic / max magic / blue jars | магія / макс. магія / сині глечики | |
| LIFE / ITEM / BOSS (HUD) | ЖИТТЯ / ПРЕДМЕТ / БОС | |
| Subweapon | допоміжна зброя | Узагальнення relic / arcana / curio / heirloom. |
| GEAR (tab) / DIARY (tab) | СПОРЯДЖЕННЯ / ЩОДЕННИК | |
| armor | обладунок | ч. |
| upgrade | удосконалення | с. |
| checkpoint | контрольна точка | ж. |
| dig pile / dirt / dirt clod | купа землі / земля / грудка землі | |
| bottomless pit / spikes / lava | бездонна прірва / шипи / лава | |
| fishing spot (sparkling) | рибне місце (блискуче) | |
| parry | парирування | Дієслово «парирувати». |
| boss / stage / area | бос / рівень / зона | |
| wandering travelers | мандрівники | Мандрівні суперники на мапі. |
| Encounter | зустріч | |
| Clear! / Uncleared! / Cleared! | Пройдено! / Не пройдено! / Пройдено! | |
| -READY- / -READY?- / -READY?!- | -ГОТУЙСЯ- / -ГОТОВИЙ?- / -ГОТОВИЙ?!- | Інтро рівнів (`level_intro_*`) зберігають рамку з дефісів і великі літери. |
| Profile / -Profile Select- | профіль / -Вибір профілю- | |
| Options / Controls / Game / Video / Audio / Accessibility | Налаштування / Керування / Гра / Відео / Звук / Доступність | |
| Rumble / Screen Shake / Screen Flash | Вібрація / Трясіння екрана / Спалахи екрана | |
| Colorblind Mode | Режим для дальтоніків | |
| Stream Mode | Режим трансляції | |
| Resume / Retry / Return to Map | Продовжити / Повторити / На мапу | |
| Return to Tower / Return to Airship | До Вежі / На дирижабль | |
| Saving... | Збереження... | Три крапки ASCII. |
| Sound Volume / Music Volume | Гучність звуків / Гучність музики | |
| BGM Type / Stage / Theme Shuffle | Тип музики / Арена / Мікс тем | |
| Unlock / Unlockables / Palette Set / Costume | Відкрити / Відкриваний вміст / Набір палітр / Костюм | |
| Moves List | Список прийомів | |
| Leave game | Вийти з гри | Для гравця 2 у коопі. |
| Hiragana / Katakana / ABC | Хірагана / Катакана / ABC | Розкладки вводу імені. |
| Steam Sync | Синхронізація Steam | |

## 14. Що свідомо НЕ внесено до глосарію (і чому)

Ці групи є у файлі, але це одноразові назви, які перекладаються на етапі рядків з опорою на §6 `STYLE_GUIDE.md`. Їх не пропущено мовчки — нижче перелік ключів.

- Назви подвигів: `achievement_name_1`–`105`, `battle_unlock_name_*`, `Trophy_*` — найскладніші розібрано в `STYLE_GUIDE.md` §6.
- Назви музичних треків: `songscroll_*_name` (SoH 1–46, bt 1–5, kr 1, pl 1–15, spk 1–25, kk 1–32, battle 1–7).
- Назви прийомів Сутички: `battle_moves_*`.
- Варіанти «Вибору Честера» та аркадних боїв: `battle_roulette_*`, `battle_arcade_*`.
- Предмети/ефекти Власного лицаря (amiibo): `playerCustom_Item_*` — окрім тих, що вже є вище (Bomb Burst, Chronos Coin тощо).
- Назви кінцівок: `ending_*_title/desc`.
- Ролі в титрах: `[CREDITS] row_*` (заголовки на кшталт «QA Testers», «Special Thanks» — стандартна термінологія титрів).
- Назви мов у `language_*` — пишуться самоназвою мови, не перекладаються.

## 15. Відхилені варіанти (do-not-use для пайплайну)

Ці варіанти запропонували альтернативні чорновики, рецензенти або редактор. Їх розглянуто й відхилено. Якщо модель видасть щось із цього списку, QA-скрипт має позначити рядок як помилку.

| ENG | Відхилено | Прийнято | Причина |
|---|---|---|---|
| Shovel Knight / Shield Knight / Plague Knight / Specter Knight / King Knight / Mole / Treasure / Tinker / Propeller Knight | Лопатолицар, Щитолицарка, Чумолицар, Примаролицар, Королелицар, Кротолицар, Скарболицар, Майстролицар, Пропелеролицар | Лицар Лопати, Лицарка Щита, Чумний Лицар, Примарний Лицар, Король-Лицар, Лицар-Кріт, Лицар Скарбів, Лицар-Механік, Пропелерний Лицар | Схема непослідовна: Black і Polar Knight лишаються двослівними. «Королелицар» і «Примаролицар» неприродні. Складні слова гірше відмінюються в кольорових тегах. Перевага складних слів — довжина (−3–5 символів); до неї повернемося, лише якщо вендор підтвердить жорсткі ліміти. |
| Feats | Звитяги | Подвиги | «Звитяги» гравцеві менш зрозуміле; прийнято «Подвиги». |
| The Enchantress | Чарівниця, Чародійка, Відьма | Чаклунка | «Чарівниця» і «Чародійка» звучать м’яко; «Відьма» — гег Бабці Трясовини («I’M NOT A WITCH!»), у Чаклунки це слово дало б плутанину. |
| Troupple / Troupple King | Трупель, труплі, Король Труплів, Форяблук | Яблориб, Король Яблориб | «Трупель» асоціюється з «труп». «Форяблук» звучить штучно, а «фор-» ні з чим не асоціюється. |
| Gastronomer | Гастроном, Гурман | Кухмістер | «Гастроном» — це крамниця; «Гурман» куштує, а цей NPC готує. |
| Magicist | Магіст | Магічка | Персонажка жіночого роду, а «Магіст» — ч.р. «Магічка» — розмовне гравецьке слово, вибір власника проєкту. |
| Showdown | Двобій | Сутичка | У режимі грає до 4 бійців, «двобій» означає бій двох. |
| Heirloom | Регалія | Родова цінність | Конфлікт з обладунком Rodent Regalia (Щурячі регалії); heirloom — це родинна річ, а не символ влади. |
| Curio | Курйоз | Дивовижа | «Курйоз» в українській означає кумедний випадок. |
| Phantom Striker | Примарний Мисливець | Фантомний Нападник | «Примарний» зайнято Specter Knight; striker ≠ мисливець. |
| Body Swap | Зміна тіла | Обмін тілами | Режим міняє тіла між героями, тому «обмін». |
| Caltrops | Кальтропи | Шипи-часник | «Часник» — усталений військовий термін; «кальтропи» гравцю незрозумілі. |
| Fairy_KK (fairy of royalty) | фея королівства | фея королівськості | royalty — це не kingdom. |
| Meal Ticket | Талон на обід | Талон на харчі | Кухмістер дає їжу будь-коли, а не саме обід. |
| Lich Yard | Кладовище Лічів | Ліч-цвинтар | Зберігає гру lich + churchyard. Варіант конкурента прийнятний, якщо гра слів не є пріоритетом. |
| Remnant of Fate | Уламок Долі | Залишок Долі | Обидва прийнятні. Залишаємо, бо «Спіраль Залишку» в Сутичці посилається саме на це слово. |
| Shovelry | лопатарство | лопатство | «Лопатство» точніше римується з «лицарство». |
| Terrorpin | Жахопаха | Жахерепаха | «Паха» — частина тіла, небажана асоціація. |
| Boneclang | Кісткотрус | Кістобряз | «Трус» читається як «боягуз»; «бряз» передає звук зброї. |
| The Big Creep | Гіга-страшко, Велике Страховисько | Великий Страшко | Префікс «Гіга-» закріплений за Гіга-Кардією й ключами giga*. |
| Flarey | Спалахуйчик, Спалахун | Спалахчик | «Спалахуйчик» утворено від наказової форми, складно вимовити. |
| Goo Garment | Слизова одежа | Слизовий одяг | «Одежа» — не літературна форма. |
| Armor Outpost | Обладункова застава | Застава обладунків | Прикметник «обладунковий» важкий. |
| Ledge farmer | Фермер з уступу | Фермер із кручі | «Уступ» сприймається як калька, «круча» — природніше слово. |