# Раскладка глав Mesopotamia, РУССКАЯ версия — те же сцены, что в layout_src.py, границы привязаны к русским фразам.
# Фразы и таймкоды — timing_ru.json (vo_align_asr.py: распознавание речи, слова с таймкодами).
#   i        — начало фразы i (середина паузы перед ней; для i=1 — 0)
#   (i,'..') — внутри фразы i, перед словами '..' (по таймкоду распознанного слова)
# Строка сегмента: «описание (англ. надпись) || РУССКАЯ НАДПИСЬ». На экран идёт часть после «||» (film/chapters.py, AIM_LANG=ru).
# Запуск: python3 layout_src_ru.py  → ../layout_ru.json
import json,os,math,re
H=os.path.dirname(os.path.abspath(__file__)); E=os.path.dirname(H)
T=json.load(open(f'{E}/timing_ru.json'))

L={
0:[(1, 'CLIP', 'R11', 'Астроном на крыше ночью. 60 SECONDS · 60 MINUTES || 60 СЕКУНД · 60 МИНУТ'),
(3, 'CLIP', 'R02', 'Канал и поле ячменя. SOUTHERN IRAQ · 4,000 YEARS AGO || ЮГ ИРАКА · 4000 ЛЕТ НАЗАД'),
(4, 'CLIP', 'R03', 'Урук сверху. THE FIRST CITIES · THE FIRST WRITTEN LAWS · THE OLDEST EPIC POEM || ПЕРВЫЕ ГОРОДА · ПЕРВЫЕ ПИСАНЫЕ ЗАКОНЫ · ДРЕВНЕЙШАЯ ЭПИЧЕСКАЯ ПОЭМА'),
(5, 'CLIP', 'R04', 'Писец давит знаки в глину. AN ACCOUNTANT || БУХГАЛТЕР'),
((6, 'о младенце'), 'CLIP', 'R07', 'Корзина в тростнике на реке. A BABY IN A BASKET || МЛАДЕНЕЦ В КОРЗИНЕ'),
((6, 'о древнейшей'), 'CLIP', 'R09', 'Двор медника. THE OLDEST CUSTOMER COMPLAINT || ДРЕВНЕЙШАЯ ЖАЛОБА ПОКУПАТЕЛЯ'),
((6, 'о пире'), 'CLIP', 'R13', 'Ворота дворца с ламассу, гости. 69,000 GUESTS || 69 000 ГОСТЕЙ'),
((6, 'о библиотеке'), 'CLIP', 'R16', 'Горящий дворец ночью. A LIBRARY THAT SURVIVED BECAUSE IT BURNED || БИБЛИОТЕКА, КОТОРУЮ СПАС ПОЖАР'),
((6, 'и о той'), 'CLIP', 'R17', 'Вавилон сверху, зиккурат. THE TOWER OF BABEL || ВАВИЛОНСКАЯ БАШНЯ'),
(7, 'CLIP', 'R01', 'Тростниковые дома и лодки на болотах. MUD AND REEDS → MESOPOTAMIA · IT TAKES TWENTY MINUTES || ГЛИНА И ТРОСТНИК → МЕСОПОТАМИЯ · У НАС ДВАДЦАТЬ МИНУТ')],
1:[(1, 'MAP', '01a', 'Горы Турции → две реки → залив. EUPHRATES · TIGRIS · PERSIAN GULF · MESOPOTAMIA — BETWEEN THE RIVERS · IRAQ || ЕВФРАТ · ТИГР · ПЕРСИДСКИЙ ЗАЛИВ · МЕСОПОТАМИЯ — МЕЖДУРЕЧЬЕ · ИРАК'),
(6, 'PLATE', 'p1a', 'ALMOST NO RAIN · NO STONE · NO TIMBER · NO METAL || ПОЧТИ НЕТ ДОЖДЕЙ · НЕТ КАМНЯ · НЕТ ЛЕСА · НЕТ МЕТАЛЛОВ'),
(9, 'CLIP', 'R01', 'Болота. WATER, MUD AND REEDS || ВОДА, ГЛИНА И ТРОСТНИК'),
(10, 'PLATE', 'p1b', 'NILE · SUMMER · ON TIME ↔ TIGRIS & EUPHRATES · APRIL–MAY · THE BARLEY IS RIPENING || НИЛ · ЛЕТОМ · ПО РАСПИСАНИЮ ↔ ТИГР И ЕВФРАТ · АПРЕЛЬ — МАЙ · СОЗРЕВАЕТ ЯЧМЕНЬ'),
(14, 'CLIP', 'R02', 'Крестьяне поднимают вал канала, вода идёт в поле. CANALS · BANKS || КАНАЛЫ · ДАМБЫ'),
(16, 'MAP', '01b', 'Юг: сеть каналов зеленеет. THE RICHEST FARMLAND ON EARTH || САМЫЕ ПЛОДОРОДНЫЕ ПОЧВЫ НА СВЕТЕ'),
(17, 'MAP', '01c', 'Точки деревень по югу, затем Эриду у берега залива. 5000 BC · ERIDU || 5000 ДО Н. Э. · ЭРИДУ'),
(20, 'PLATE', 'p1c', 'Ряды-слои растут снизу вверх (18 полос). EIGHTEEN TEMPLES || ВОСЕМНАДЦАТЬ ХРАМОВ')],
2:[(1, 'MAP', '02a', 'Наезд на Урук на Евфрате. 3500 BC · URUK || 3500 ДО Н. Э. · УРУК'),
(3, 'CLIP', 'R03', 'Урук сверху. 3100 BC · 50,000 PEOPLE · THE LARGEST CITY ON EARTH || 3100 ДО Н. Э. · 50 000 ЖИТЕЛЕЙ · САМЫЙ БОЛЬШОЙ ГОРОД НА ЗЕМЛЕ'),
(5, 'MAP', '02b', 'План Урука: два храмовых квартала. AN · INANNA || АН · ИНАННА'),
(6, 'INS', 'V01', 'Ваза из Варки. BARLEY · OIL · BEER || ЯЧМЕНЬ · МАСЛО · ПИВО'),
(7, 'PLATE', 'p2a', 'Ряды точек. THOUSANDS OF JARS · HUNDREDS OF WORKERS || ТЫСЯЧИ КУВШИНОВ · СОТНИ РАБОТНИКОВ'),
(10, 'CLIP', 'R04', 'Писец давит знаки в мокрую глину. 3300 BC || 3300 ДО Н. Э.'),
(11, 'INS', 'V02', 'Протоклинописная табличка. A SHEEP · A JAR · BARLEY · NUMBERS || ОВЦА · КУВШИН · КОЛОС · ЧИСЛА'),
(15, 'MAP', '02c', 'Урук и Египет на одной карте. THE OLDEST WRITING ON EARTH · TO KEEP ACCOUNTS || ДРЕВНЕЙШАЯ ПИСЬМЕННОСТЬ НА ЗЕМЛЕ · ДЛЯ ОТЧЁТНОСТИ'),
(17, 'INS', 'V03', 'Клинописная табличка крупно, клинья. CUNEIFORM · CUNEUS — WEDGE · 3,000 YEARS || КЛИНОПИСЬ · 3000 ЛЕТ'),
(19, 'INS', 'V04', 'Табличка Кушима. 29,086 · 37 MONTHS · KUSHIM → A NAME OR A JOB TITLE? · AN ACCOUNTANT || 29 086 · 37 МЕСЯЦЕВ · КУШИМ → ИМЯ ИЛИ ДОЛЖНОСТЬ? · БУХГАЛТЕР')],
3:[(1, 'MAP', '03a', 'Шумер: города по словам озвучки. UR · LAGASH · UMMA · KISH · NIPPUR · SUMERIAN || УР · ЛАГАШ · УММА · КИШ · НИППУР · ШУМЕРСКИЙ ЯЗЫК'),
(4, 'PLATE', 'p3a', "EACH CITY BELONGS TO ITS GOD · THE RULER — THE GOD'S STEWARD || У КАЖДОГО ГОРОДА СВОЙ БОГ · ПРАВИТЕЛЬ — ЕГО УПРАВЛЯЮЩИЙ"),
(6, 'CLIP', 'R05', 'Зиккурат над городом. ZIGGURAT || ЗИККУРАТ'),
(7, 'MAP', '03b', "Лагаш и Умма, полоса Гуэдены. GU'EDENA — THE EDGE OF THE PLAIN · THE EARLIEST WAR BETWEEN STATES || ГУЭДЕНА — «КРАЙ РАВНИНЫ» · ПЕРВАЯ ВОЙНА МЕЖДУ ГОСУДАРСТВАМИ"),
(11, 'INS', 'V05', 'Стела коршунов целиком. 2450 BC · EANNATUM · LAGASH || 2450 ДО Н. Э. · ЭАННАТУМ · ЛАГАШ'),
(12, 'CLIP', 'R06', 'Строй Лагаша перед боем: щиты сомкнуты, копья вперёд'),
(13, 'INS', 'V05', 'Стела коршунов, фрагмент со строем. THE STELE OF THE VULTURES · THE OLDEST WAR MONUMENT || СТЕЛА КОРШУНОВ · ДРЕВНЕЙШИЙ ПАМЯТНИК ВОЙНЕ'),
(15, 'MAP', '03b', 'Граница проведена, дважды нарушена. AGAIN · AND AGAIN || ЕЩЁ РАЗ · И ЕЩЁ'),
(19, 'PLATE', 'p3b', 'GILGAMESH · KING OF URUK · NO INSCRIPTION FOUND || ГИЛЬГАМЕШ · ЦАРЬ УРУКА · НИ ОДНОЙ НАДПИСИ'),
(21, 'MAP', '02b', "План Урука, обводится стена. URUK'S GREAT WALL · THE OLDEST GREAT STORY || ВЕЛИКАЯ СТЕНА УРУКА · ДРЕВНЕЙШИЙ ВЕЛИКИЙ ЭПОС")],
4:[(1, 'MAP', '04a', 'Север, Киш; Аккад — область, не точка. 2334 BC || 2334 ДО Н. Э.'),
(2, 'INS', 'V06', 'Бронзовая голова аккадского царя. SARGON — TRUE KING || САРГОН · «ИСТИННЫЙ ЦАРЬ»'),
(4, 'CLIP', 'R07', 'Корзина из тростника плывёт по реке'),
(6, 'PLATE', 'p4a', 'AKKI · A WATER-DRAWER · A GARDENER || АККИ · ВОДОНОС · САДОВНИК'),
(9, 'MAP', '04b', 'Киш → Урук → Ниппур. CUPBEARER · LUGALZAGESI · THE GATE OF ENLIL || ВИНОЧЕРПИЙ · ЛУГАЛЬЗАГЕСИ · ВОРОТА ЭНЛИЛЯ'),
(12, 'MAP', '04c', 'Аккад и Шумер одним цветом; знак вопроса на месте Аккада. AKKAD + SUMER · NEVER FOUND || АККАД + ШУМЕР · ТАК И НЕ НАЙДЕН'),
(15, 'INS', 'V07', 'Диск Энхедуанны. UR · ENHEDUANNA · THE FIRST AUTHOR KNOWN BY NAME || УР · ЭНХЕДУАННА · ПЕРВЫЙ АВТОР, ЧЬЁ ИМЯ ИЗВЕСТНО'),
(19, 'INS', 'V08', 'Стела Нарам-Сина. NARAM-SIN · KING OF THE FOUR QUARTERS · A GOD || НАРАМ-СИН · ЦАРЬ ЧЕТЫРЁХ СТОРОН СВЕТА · БОГ'),
(22, 'CLIP', 'R08', 'Потрескавшиеся поля, пустая деревня. 2200 BC · DROUGHT || 2200 ДО Н. Э. · ЗАСУХА'),
(24, 'MAP', '04d', 'Гутии с гор Загроса. GUTIANS || ГУТИИ'),
(25, 'PLATE', 'p4b', 'THE CURSE OF AKKAD: THE GREAT FIELDS GAVE NO GRAIN… THE FLOODED FIELDS GAVE NO FISH || «ПРОКЛЯТИЕ АККАДА» · БОЛЬШИЕ ПОЛЯ НЕ ДАВАЛИ ЗЕРНА… · ЗАЛИТЫЕ ПОЛЯ — РЫБЫ')],
5:[(1, 'MAP', '05a', 'Ур подсвечен. UR || УР'),
(2, 'CLIP', 'R05', 'Зиккурат Ура. 2112 BC · UR-NAMMU || 2112 ДО Н. Э. · УР-НАММУ'),
(3, 'INS', 'V09', 'Фото зиккурата Ура сегодня. STILL STANDS TODAY || СТОИТ ДО СИХ ПОР'),
(4, 'INS', 'V10', 'Табличка законов Ур-Намму. THE OLDEST LAW CODE · 300 YEARS BEFORE HAMMURABI || ДРЕВНЕЙШИЕ ЗАКОНЫ · НА 300 ЛЕТ СТАРШЕ ХАММУРАПИ'),
(5, 'PLATE', 'p5a', 'SURPRISINGLY MILD → A TOOTH = 2 SHEKELS OF SILVER || НА УДИВЛЕНИЕ МЯГКИЕ → ЗУБ = 2 СИКЛЯ СЕРЕБРА'),
(8, 'INS', 'V11', 'Закладная фигура Шульги. SHULGI · 48 YEARS || ШУЛЬГИ · 48 ЛЕТ'),
(9, 'PLATE', 'p5b', 'ROADS · WEIGHTS · CALENDAR · ARMY || ДОРОГИ · МЕРЫ ВЕСА · КАЛЕНДАРЬ · АРМИЯ'),
(10, 'INS', 'V12', 'Хозяйственная табличка Ура III. TENS OF THOUSANDS OF TABLETS || ДЕСЯТКИ ТЫСЯЧ ТАБЛИЧЕК'),
(12, 'MAP', '05b', 'Ниппур → Ур и обратно, линия бега. A GOD · 160 KM · AND BACK · ONE DAY || БОГ · 160 КМ · И ОБРАТНО · ЗА ОДИН ДЕНЬ'),
(14, 'MAP', '05c', 'Амореи с запада, Элам на Ур. AMORITES · GRAIN ×60 · 2004 BC · ELAM || АМОРЕИ · ЗЕРНО ×60 · 2004 ДО Н. Э. · ЭЛАМ'),
(18, 'PLATE', 'p5c', 'SUMERIAN → THE SCHOOLS · 2,000 YEARS · LIKE LATIN || ШУМЕРСКИЙ → ШКОЛЫ · 2000 ЛЕТ · КАК ЛАТЫНЬ')],
6:[(1, 'MAP', '06a', 'Вавилон на Евфрате. AMORITES · BABYLON || АМОРЕИ · ВАВИЛОН'),
(4, 'INS', 'V13', 'Стела Хаммурапи, верх: царь перед Шамашем. 1792 BC · HAMMURABI || 1792 ДО Н. Э. · ХАММУРАПИ'),
(5, 'MAP', '06b', 'Вавилон забирает весь юг. ALL OF SOUTHERN MESOPOTAMIA · CAPITAL FOR 1,000+ YEARS || ВЕСЬ ЮГ МЕСОПОТАМИИ · СТОЛИЦА БОЛЬШЕ 1000 ЛЕТ'),
(7, 'INS', 'V13', 'Стела целиком, проход сверху вниз. 2 METRES · SHAMASH · 282 LAWS || 2 МЕТРА · ШАМАШ · 282 ЗАКОНА'),
(10, 'PLATE', 'p6a', 'AN EYE FOR AN EYE · THE BUILDER SHALL BE PUT TO DEATH || ОКО ЗА ОКО · СТРОИТЕЛЯ ДОЛЖНО УБИТЬ'),
(13, 'PLATE', 'p6b', 'EQUAL → AN EYE · COMMONER → 1 MINA OF SILVER · SLAVE → HALF HIS PRICE · WHO YOU WERE || ТОЛЬКО МЕЖДУ РАВНЫМИ · ПРОСТОЛЮДИН → 1 МИНА СЕРЕБРА · РАБ → ПОЛОВИНА ЕГО ЦЕНЫ · ВСЁ ЗАВИСЕЛО ОТ ТОГО, КТО ТЫ'),
(18, 'INS', 'V14', 'Старовавилонское частное письмо. LETTERS ON CLAY || ПИСЬМА НА ГЛИНЕ'),
(19, 'CLIP', 'R09', 'Двор медника: слитки, гонец с табличкой. 1750 BC · UR · NANNI · EA-NASIR || 1750 ДО Н. Э. · УР · НАННИ · ЭА-НАСИР'),
(20, 'INS', 'V15', 'Табличка с жалобой Эа-насиру + строки цитаты. FINE COPPER · BAD INGOTS · CONTEMPT · FINE QUALITY || ХОРОШАЯ МЕДЬ · НЕГОДНЫЕ СЛИТКИ · ПРЕЗРЕНИЕ · ТОЛЬКО ПЕРВОСОРТНАЯ'),
(23, 'CLIP', 'R09', 'Тот же двор. THE HOUSE OF EA-NASIR? || ДОМ ЭА-НАСИРА?'),
(24, 'INS', 'V15', 'Табличка жалобы. THE OLDEST CUSTOMER COMPLAINT ON RECORD || ДРЕВНЕЙШАЯ ПРЕТЕНЗИЯ ПОКУПАТЕЛЯ')],
7:[(1, 'CLIP', 'R10', 'Дом табличек: ученики пишут, учитель. THE TABLET HOUSE || ДОМ ТАБЛИЧЕК'),
(3, 'INS', 'V16', 'Школьная табличка. COPYING · CANED FOR MISTAKES || ПЕРЕПИСЫВАНИЕ · ПАЛКОЙ ЗА ОШИБКИ'),
(4, 'PLATE', 'p7a', '60 → 2 · 3 · 4 · 5 · 6 · 10 · 12 · 15 · 20 · 30 (по словам) || 60 → 2 · 3 · 4 · 5 · 6 · 10 · 12 · 15 · 20 · 30'),
(7, 'PLATE', 'p7b', '60 MINUTES · 60 SECONDS · 360° || 60 МИНУТ · 60 СЕКУНД · 360°'),
(8, 'INS', 'V17', 'YBC 7289. √2 = 1.414213 || √2 = 1,414213'),
(10, 'INS', 'V18', 'Плимптон 322. RIGHT-ANGLED TRIANGLES · WHOLE NUMBERS || ПРЯМОУГОЛЬНЫЕ ТРЕУГОЛЬНИКИ · ЦЕЛЫЕ ЧИСЛА'),
(11, 'PLATE', 'p7c', 'Шкала: 1800 BC → PYTHAGORAS · 1,000+ YEARS LATER || 1800 ДО Н. Э. → ПИФАГОР · СПУСТЯ БОЛЬШЕ 1000 ЛЕТ'),
(13, 'CLIP', 'R11', 'Астроном на крыше ночью, табличка в руках. THE MOON AND THE PLANETS || ЛУНА И ПЛАНЕТЫ'),
(15, 'PLATE', 'p7d', 'OMENS → THE LONGEST SERIES OF OBSERVATIONS IN THE ANCIENT WORLD · GREEK ASTRONOMERS || ЗНАМЕНИЯ → САМЫЙ ДОЛГИЙ РЯД НАБЛЮДЕНИЙ В ДРЕВНЕМ МИРЕ · ГРЕЧЕСКИЕ АСТРОНОМЫ')],
8:[(1, 'MAP', '08a', 'Царство Хаммурапи сжимается; хетты: Хаттуса → Вавилон → домой. 1595 BC · MURSILI · MARDUK || 1595 ДО Н. Э. · МУРСИЛИ · МАРДУК'),
(4, 'MAP', '08b', 'Касситы с Загроса. KASSITES · 400+ YEARS || КАССИТЫ · 400+ ЛЕТ'),
(6, 'INS', 'V19', 'Касситский кудурру. MORE BABYLONIAN THAN THE BABYLONIANS || БОЛЬШЕ ВАВИЛОНЯНЕ, ЧЕМ САМИ ВАВИЛОНЯНЕ'),
(7, 'MAP', '08c', 'Великие державы и линии писем. EGYPT · HITTITES · MITANNI · ASSYRIA · BABYLON · AKKADIAN || ЕГИПЕТ · ХЕТТЫ · МИТАННИ · АССИРИЯ · ВАВИЛОН · АККАДСКИЙ'),
(11, 'INS', 'V20', 'Письмо из Амарны (не EA 7 — оно утрачено). BURNA-BURIASH → AKHENATEN · 40 MINAS → NOT EVEN 10 || БУРНА-БУРИАШ → ЭХНАТОН · 40 МИН ЗОЛОТА → НЕ НАБРАЛОСЬ И 10'),
(12, 'MAP', '08d', 'Элам: Сузы → Вавилон и обратно; на карте врезки V08 и V13 едут в Сузы. 1158 BC · SHUTRUK-NAHHUNTE · SUSA → IRAN · THE LOUVRE || 1158 ДО Н. Э. · ШУТРУК-НАХХУНТЕ · СУЗЫ → ИРАН · ЛУВР')],
9:[(1, 'MAP', '09a', 'Ашшур на Тигре. ASHUR · ASSYRIANS || АШШУР · АССИРИЙЦЫ'),
(3, 'MAP', '09a', 'Стрелки походов каждый год. 900s BC || X ВЕК ДО Н. Э.'),
(4, 'CLIP', 'R12', 'Две колесницы на равнине. CHARIOTS · CAVALRY · SIEGE ENGINES · IRON || КОЛЕСНИЦЫ · КОННИЦА · ОСАДНЫЕ МАШИНЫ · ЖЕЛЕЗО'),
(5, 'MAP', '09a', 'Нимруд. ASHURNASIRPAL II · NIMRUD || АШШУРНАСИРПАЛ II · НИМРУД'),
(6, 'INS', 'V21', 'Ламассу из Нимруда'),
(7, 'CLIP', 'R13', 'Ворота дворца, гости с факелами'),
((7, 'и перечисляет'), 'INS', 'V22', 'Стела пира. 69,574 GUESTS · TEN DAYS || 69 574 ГОСТЯ · ДЕСЯТЬ ДНЕЙ'),
(8, 'PLATE', 'p9a', '10,000 JARS OF BEER · 10,000 SKINS OF WINE || 10 000 КУВШИНОВ ПИВА · 10 000 БУРДЮКОВ ВИНА'),
(9, 'PLATE', 'p9b', 'FEAR · THE CITIES THEY BURNED · THE REBELS THEY PUNISHED || СТРАХ · СОЖЖЁННЫЕ ГОРОДА · РАСПРАВЫ НАД МЯТЕЖНИКАМИ'),
(11, 'INS', 'V23', 'Рельеф Тиглатпаласара III. TIGLATH-PILESER III || ТИГЛАТПАЛАСАР III'),
(12, 'CLIP', 'R14', 'Колонна переселенцев: семья, повозка, двое конвойных'),
(13, 'MAP', '09b', 'Стрелки переселений по державе; Самария. ≈ 4,000,000 · 720s BC · ISRAEL · THE TEN LOST TRIBES || ≈ 4 000 000 · 720-Е ДО Н. Э. · ИЗРАИЛЬ · ДЕСЯТЬ ПОТЕРЯННЫХ КОЛЕН'),
(16, 'MAP', '09c', 'Иудея. 701 BC · SENNACHERIB · LACHISH || 701 ДО Н. Э. · СИНАХХЕРИБ · ЛАХИШ'),
(17, 'INS', 'V24', 'Рельеф осады Лахиша (только штурм стен)'),
(18, 'MAP', '09c', 'Иерусалим в кольце. JERUSALEM || ИЕРУСАЛИМ'),
(19, 'INS', 'V25', 'Призма Синаххериба. HEZEKIAH · LIKE A BIRD IN A CAGE || ЕЗЕКИЯ · КАК ПТИЦУ В КЛЕТКЕ'),
(20, 'MAP', '09c', 'Стрелка домой. NEVER TOOK THE CITY · TRIBUTE || ГОРОД НЕ ВЗЯТ · ДАНЬ')],
10:[(1, 'INS', 'V26', 'Рельеф: Ашшурбанапал на колеснице (без раненых львов). ASHURBANIPAL · 668 BC || АШШУРБАНАПАЛ · 668 ДО Н. Э.'),
(3, 'MAP', '10a', 'Ассирия в наибольших границах. THE NILE → THE MOUNTAINS OF IRAN || ОТ НИЛА → ДО ГОР ИРАНА'),
(4, 'INS', 'V26', 'Тот же рельеф. NINEVEH · LIONS || НИНЕВИЯ · ЛЬВЫ'),
(5, 'PLATE', 'p10a', 'HE COULD READ · AND HE COLLECTED || ОН УМЕЛ ЧИТАТЬ · И СОБИРАЛ'),
(7, 'CLIP', 'R15', 'Писцы раскладывают таблички по корзинам. OMENS · SPELLS · MEDICINE · DICTIONARIES · EPICS || ПРЕДСКАЗАНИЯ · ЗАКЛИНАНИЯ · МЕДИЦИНА · СЛОВАРИ · ЭПОСЫ'),
(8, 'MAP', '10b', 'Ниневия. THE GREATEST LIBRARY OF THE ANCIENT NEAR EAST || ВЕЛИЧАЙШАЯ БИБЛИОТЕКА ДРЕВНЕГО БЛИЖНЕГО ВОСТОКА'),
(9, 'MAP', '10c', '631 BC; вавилоняне и мидяне на Ниневию; держава гаснет. 612 BC · BABYLONIANS · MEDES || 612 ДО Н. Э. · ВАВИЛОНЯНЕ · МИДЯНЕ'),
(12, 'CLIP', 'R16', 'Горящий дворец ночью, крыша рушится. THE FIRE SAVED THE LIBRARY || ПОЖАР СПАС БИБЛИОТЕКУ'),
(14, 'PLATE', 'p10b', '30,000+ TABLETS · THE 1850s · THE BRITISH MUSEUM || 30 000+ ТАБЛИЧЕК · 1850-Е · БРИТАНСКИЙ МУЗЕЙ'),
(15, 'INS', 'V27', 'Фото Джорджа Смита. 1872 · GEORGE SMITH || 1872 · ДЖОРДЖ СМИТ'),
(16, 'INS', 'V28', 'Табличка о потопе. A BOAT · A FLOOD · A MOUNTAIN · BIRDS · OLDER THAN THE BIBLE || КОРАБЛЬ · ПОТОП · ГОРА · ПТИЦЫ · ДРЕВНЕЕ БИБЛИИ'),
(21, 'PLATE', 'p10c', 'HE JUMPED UP… AND BEGAN TO TAKE OFF HIS CLOTHES || ВСКОЧИЛ… И НАЧАЛ СРЫВАТЬ С СЕБЯ ОДЕЖДУ'),
(22, 'INS', 'V28', 'Табличка о потопе. TABLET XI · THE EPIC OF GILGAMESH || ТАБЛИЧКА XI · ЭПОС О ГИЛЬГАМЕШЕ'),
(23, 'MAP', '02b', 'План Урука со стеной. ENKIDU · NEVER TO DIE || ЭНКИДУ · БЕССМЕРТИЕ'),
(24, 'CLIP', 'R03', 'Урук сверху, стена. THE WALL OF HIS CITY || СТЕНА ЕГО ГОРОДА')],
11:[(1, 'MAP', '11a', 'Вавилония в наибольших границах. 605 BC · NEBUCHADNEZZAR II || 605 ДО Н. Э. · НАВУХОДОНОСОР II'),
(3, 'CLIP', 'R18', 'Ворота Иштар: синий кирпич, быки и драконы'),
(4, 'INS', 'V29', 'Лев с дороги процессий. THE PROCESSIONAL WAY || ДОРОГА ПРОЦЕССИЙ'),
((4, 'ведёт к храму'), 'CLIP', 'R17', 'Вавилон сверху, Этеменанки. ETEMENANKI · 91 M × 91 M × 91 M || ЭТЕМЕНАНКИ · 91 М × 91 М × 91 М'),
(6, 'INS', 'V31', '«Вавилонская башня» Брейгеля (1563). THE TOWER OF BABEL || ВАВИЛОНСКАЯ БАШНЯ'),
(7, 'PLATE', 'p11a', 'THE HANGING GARDENS? · NO CUNEIFORM TEXT · NEVER FOUND || ВИСЯЧИЕ САДЫ? · НИ ОДНОГО КЛИНОПИСНОГО ТЕКСТА · ТАК И НЕ НАЙДЕНЫ'),
(9, 'MAP', '11b', "Вавилон и Ниневия. SENNACHERIB'S GARDENS? || САДЫ СИНАХХЕРИБА?"),
(11, 'MAP', '11c', 'Иерусалим → Вавилон. 587 BC || 587 ДО Н. Э.'),
(12, 'PLATE', 'p11b', 'BY THE RIVERS OF BABYLON, THERE WE SAT DOWN AND WEPT || «ПРИ РЕКАХ ВАВИЛОНА, ТАМ СИДЕЛИ МЫ И ПЛАКАЛИ»'),
(13, 'INS', 'V30', 'Стела Набонида. NABONIDUS || НАБОНИД'),
(14, 'MAP', '11d', 'Оазис Тейма в Аравии. TEN YEARS · BELSHAZZAR || ДЕСЯТЬ ЛЕТ · ВАЛТАСАР'),
(15, 'PLATE', 'p11c', 'Шкала: NARAM-SIN ~2250 BC ← NABONIDUS ~550 BC · THE FIRST ARCHAEOLOGIST || НАРАМ-СИН ~2250 ДО Н. Э. ← НАБОНИД ~550 ДО Н. Э. · ПЕРВЫЙ АРХЕОЛОГ'),
(18, 'MAP', '11e', 'Персы, Вавилон открывает ворота. 539 BC · CYRUS || 539 ДО Н. Э. · КИР')],
12:[(1, 'MAP', '12a', 'Александр → Вавилон. 331 BC · JUNE 323 BC || 331 ДО Н. Э. · ИЮНЬ 323 ДО Н. Э.'),
(3, 'CLIP', 'R11', 'Астроном на крыше. THEIR DIARY OF THE SKY || ДНЕВНИК НАБЛЮДЕНИЙ'),
(4, 'MAP', '12b', 'Селевкия на Тигре, Вавилон бледнеет. SELEUCIA || СЕЛЕВКИЯ'),
(5, 'PLATE', 'p12a', 'CLAY AND WEDGES → INK AND THE ALPHABET || ГЛИНА И КЛИНЫШКИ → ЧЕРНИЛА И АЛФАВИТ'),
(7, 'CLIP', 'R19', 'Последний писец Урука при лампе. AD 79 · URUK || 79 Н. Э. · УРУК'),
(8, 'PLATE', 'p12b', 'Шкала: 3300 BC URUK → AD 79 URUK || 3300 ДО Н. Э. · УРУК → 79 Н. Э. · УРУК'),
(10, 'PLATE', 'p12c', 'APRIL 2003 · THE IRAQ MUSEUM · 15,000 OBJECTS || АПРЕЛЬ 2003 · НАЦИОНАЛЬНЫЙ МУЗЕЙ ИРАКА · 15 000 ПРЕДМЕТОВ'),
(12, 'INS', 'V01', 'Ваза из Варки. 5,000 YEARS · IN PIECES · RESTORED || 5000 ЛЕТ · РАЗБИТА · ОТРЕСТАВРИРОВАНА'),
(15, 'INS', 'V02', 'Протоклинописная табличка. WRITING || ПИСЬМЕННОСТЬ'),
(17, 'INS', 'V13', 'Стела Хаммурапи. WRITTEN LAW || ПИСАНЫЕ ЗАКОНЫ'),
(18, 'PLATE', 'p12d', '60 MINUTES · 360° || 60 МИНУТ · 360°'),
(19, 'INS', 'V28', 'Табличка о потопе. A FLOOD · THE FEAR OF DEATH || ПОТОП · СТРАХ СМЕРТИ'),
(20, 'CLIP', 'R01', 'Болота на рассвете. A PLAIN OF MUD BETWEEN TWO RIVERS || ГЛИНЯНАЯ РАВНИНА МЕЖДУ ДВУМЯ РЕКАМИ'),
(21, 'CARD', 'outro', 'Аутро-карточка: SUBSCRIBE · WHICH CIVILIZATION NEXT?; затемнение || ПОДПИШИТЕСЬ · КАКУЮ ЦИВИЛИЗАЦИЮ ДАЛЬШЕ?')],
}

N=lambda s: s.lower().replace('\u0301','').replace('ё','е')
def bnd(k,b):
    rows={r['i']:r for r in T[str(k)]['rows']}
    if isinstance(b,tuple):
        i,w=b; r=rows[i]; p=N(r['text']).find(N(w)); assert p>=0,(k,b)
        t=r['start']+(r['end']-r['start'])*p/len(r['text'])
        ws=[s for x,s,e in T[str(k)]['asr'] if r['start']-0.05<=s<=r['end'] and x]
        t=min(ws,key=lambda s: abs(s-t)) if ws else t
        return round(t-0.1,2)
    if b==1: return 0.0
    return round((rows[b-1]['end']+rows[b]['start'])/2,2)

out={}; clips={}; ins={}; plates=[]; maps=set()
for k,segs in L.items():
    dur=T[str(k)]['dur']; t=[bnd(k,s[0]) for s in segs]+[dur]
    assert t==sorted(t),(k,t)
    out[k]={'dur':dur,'segs':[[t[j],t[j+1],*segs[j][1:]] for j in range(len(segs))]}
    for t0,t1,ty,i,d in out[k]['segs']:
        w=round(t1-t0,2)
        if ty=='CLIP': clips.setdefault(i,[]).append((k,t0,t1,w,d))
        if ty=='INS': ins.setdefault(i,[]).append((k,t0,t1,w,d))
        if ty=='PLATE': plates.append(i)
        if ty=='MAP': maps.add(i)
json.dump(out,open(f'{E}/layout_ru.json','w'),indent=1,ensure_ascii=False)
sh=lambda xs: sum(x[3] for x in xs)
inch=sum(sh([x for x in v if x[0]!=0]) for v in clips.values())
print('CLIPS files',len(clips),'shows',sum(len(v) for v in clips.values()),'sec in chapters',round(inch,1),'cold open',round(sum(sh([x for x in v if x[0]==0]) for v in clips.values()),1))
for i in sorted(clips):
    v=clips[i]; mx=max(x[3] for x in v)
    print(i,'len',math.ceil(mx+1),'| '+' ; '.join(f'гл{x[0]} {x[1]}–{x[2]} ({x[3]})' for x in v))
print('INS',len(ins),'shows',sum(len(v) for v in ins.values()),'sec',round(sum(sh(v) for v in ins.values()),1))
print('PLATES',len(plates),'MAPS',len(maps),sorted(maps))
