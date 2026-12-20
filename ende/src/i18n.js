
/* UI-only localisation. Course content and progress are not modified. */
window.UI = (() => {
  const key = 'er-ui-language';
  const locales = {ru:'ru-RU', en:'en-GB', uk:'uk-UA'};
  let language = 'ru';
  try { const saved = localStorage.getItem(key); if (Object.hasOwn(locales,saved)) language=saved; } catch {}
  const dictionary = new Map([
    ["Язык интерфейса", "Interface language", "Мова інтерфейсу"],
    ["К содержанию", "Skip to content", "До вмісту"],
    ["English Reactivation — главная", "English Reactivation — home", "English Reactivation — головна"],
    ["Оглавление", "Contents", "Зміст"],
    ["Настройки", "Settings", "Налаштування"],
    ["Навигация по курсу", "Course navigation", "Навігація курсом"],
    ["Открываем вашу студию…", "Opening your studio…", "Відкриваємо вашу студію…"],
    ["Ваша персональная практика", "Your personal practice", "Ваша особиста практика"],
    ["Локальный прогресс", "Local progress", "Локальний прогрес"],
    ["Прогресс сохранён на устройстве", "Progress saved on this device", "Прогрес збережено на пристрої"],
    ["Локальное хранилище", "Local storage", "Локальне сховище"],
    ["Без постоянного хранения", "Progress is not saved permanently", "Без постійного збереження"],
    ["Закрыть оглавление", "Close contents", "Закрити зміст"],
    ["ПРОСТРАНСТВО ПРАКТИКИ", "YOUR PRACTICE SPACE", "ПРОСТІР ПРАКТИКИ"],
    ["Основная навигация", "Main navigation", "Основна навігація"],
    ["Текущий урок", "Current lesson", "Поточний урок"],
    ["Все модули", "All modules", "Усі модулі"],
    ["Повторение", "Review", "Повторення"],
    ["Мой прогресс", "My progress", "Мій прогрес"],
    ["Мои записи", "My recordings", "Мої записи"],
    ["Мой курс", "My course", "Мій курс"],
    ["Содержание урока", "Lesson contents", "Зміст уроку"],
    ["Блоки урока", "Lesson sections", "Блоки уроку"],
    ["Только вы и ваш английский.", "Just you and your English.", "Лише ви та ваша англійська."],
    ["Записи остаются на устройстве.", "Recordings stay on your device.", "Записи залишаються на пристрої."],
    ["Пройдено упражнений", "Completed exercises", "Виконані вправи"],
    ["Разговорный английский для взрослых", "Spoken English for adults", "Розмовна англійська для дорослих"],
    ["Вы уже учили английский. Теперь вернём способность говорить: от знакомых слов к самостоятельной речи, в вашем темпе.", "You have learned English before. Now rebuild your speaking skills: from familiar words to independent speech, at your own pace.", "Ви вже вивчали англійську. Тепер повернімо здатність говорити: від знайомих слів до самостійного мовлення, у вашому темпі."],
    ["Начать первый урок →", "Start the first lesson →", "Почати перший урок →"],
    ["Начать урок →", "Start lesson →", "Почати урок →"],
    ["Продолжить урок →", "Continue lesson →", "Продовжити урок →"],
    ["Открыть итог урока", "View lesson summary", "Переглянути підсумок уроку"],
    ["Слушайте. Говорите. Возвращайте уверенность.", "Listen. Speak. Rebuild confidence.", "Слухайте. Говоріть. Повертайте впевненість."],
    ["Урок завершён. Можно повторить практику.", "Lesson complete. You can practise again.", "Урок завершено. Можна повторити практику."],
    ["Ваш прогресс", "Your progress", "Ваш прогрес"],
    ["Прогресс урока", "Lesson progress", "Прогрес уроку"],
    ["Заданий пройдено", "Tasks completed", "Завдань виконано"],
    ["Доступно моделей", "Language patterns available", "Доступних мовних моделей"],
    ["Повторить сейчас", "Ready for review", "Повторити зараз"],
    ["Пройдено", "Completed", "Виконано"],
    ["Вы здесь", "You are here", "Ви тут"],
    ["Как проходит практика", "How practice works", "Як відбувається практика"],
    ["Сначала говорите, затем проверяйте. Подсказки появляются только по запросу. Можно остановиться в любом месте и продолжить позже.", "Speak first, then check. Hints appear only when requested. Pause anywhere and continue later.", "Спочатку говоріть, потім перевіряйте. Підказки з’являються лише на запит. Можна зупинитися будь-де й продовжити пізніше."],
    ["Запись голоса необязательна, а результаты основаны на вашей самооценке. Без регистрации и встроенного ИИ.", "Voice recording is optional. Results are based on your self-assessment. No sign-up or built-in AI.", "Запис голосу необов’язковий, а результати ґрунтуються на вашій самооцінці. Без реєстрації та вбудованого ШІ."],
    ["Доступны диагностика и 40 уроков. Выберите модуль и занимайтесь в своём темпе.", "A diagnostic session and 40 lessons are available. Choose a module and practise at your own pace.", "Доступні діагностика та 40 уроків. Виберіть модуль і займайтеся у своєму темпі."],
    ["Все модули курса", "All course modules", "Усі модулі курсу"],
    ["Диагностика и 40 уроков · выбирайте подходящий этап", "Diagnostic session and 40 lessons · choose your starting point", "Діагностика та 40 уроків · виберіть відповідний етап"],
    ["Диагностика и полный курс разговорной практики.", "Diagnostic session and a complete speaking course.", "Діагностика та повний курс розмовної практики."],
    ["Обзор", "Overview", "Огляд"],
    ["Начать", "Start", "Почати"],
    ["Продолжить", "Continue", "Продовжити"],
    ["Первая речевая попытка", "First speaking attempt", "Перша мовленнєва спроба"],
    ["Что я ещё помню?", "What do I still remember?", "Що я ще пам’ятаю?"],
    ["Аудирование: Meet Alex", "Listening: Meet Alex", "Аудіювання: Meet Alex"],
    ["Реактивация выражений", "Reactivating expressions", "Відновлення виразів"],
    ["Построение предложений", "Building sentences", "Побудова речень"],
    ["Повторный монолог", "Repeated monologue", "Повторний монолог"],
    ["Знакомство и диалог", "Introductions and dialogue", "Знайомство та діалог"],
    ["Самопроверка", "Self-check", "Самоперевірка"],
    ["Итоговая речь", "Final speaking task", "Підсумкове мовлення"],
    ["Воспроизведение", "Recall", "Відтворення"],
    ["Реактивация", "Reactivation", "Відновлення"],
    ["Аудиовопросы", "Spoken questions", "Аудіозапитання"],
    ["Расширение фраз", "Expanding phrases", "Розширення фраз"],
    ["Грамматика", "Grammar", "Граматика"],
    ["Аудирование и пересказ", "Listening and retelling", "Аудіювання та переказ"],
    ["Беглость речи", "Speaking fluency", "Плавність мовлення"],
    ["Устное задание", "Speaking task", "Усне завдання"],
    ["Самооценка", "Self-assessment", "Самооцінка"],
    ["Внешняя практика", "External practice", "Зовнішня практика"],
    ["Описание изображения", "Picture description", "Опис зображення"],
    ["Диалог", "Dialogue", "Діалог"],
    ["Работа с ошибкой", "Error correction", "Виправлення помилки"],
    ["ИНДИВИДУАЛЬНОЕ ПОВТОРЕНИЕ", "PERSONALISED REVIEW", "ІНДИВІДУАЛЬНЕ ПОВТОРЕННЯ"],
    ["Recall & review", "Recall & review", "Пригадування та повторення"],
    ["К повторениям", "Back to reviews", "До повторень"],
    ["К содержанию урока", "Back to lesson contents", "До змісту уроку"],
    ["Маршрут", "Learning route", "Навчальний маршрут"],
    ["Маршрут сложности", "Difficulty route", "Маршрут складності"],
    ["R1 · С поддержкой", "R1 · Supported", "R1 · З підтримкою"],
    ["R2 · Стандарт", "R2 · Standard", "R2 · Стандартний"],
    ["R3 · Продвинутый", "R3 · Advanced", "R3 · Поглиблений"],
    ["По желанию", "Optional", "За бажанням"],
    ["Контрольное задание", "Assessment task", "Контрольне завдання"],
    ["Ответьте вслух", "Answer aloud", "Дайте відповідь уголос"],
    ["Практика с внешним собеседником", "Practice with an external partner", "Практика із зовнішнім співрозмовником"],
    ["Предпочитаете живой диалог?", "Prefer a live conversation?", "Віддаєте перевагу живому діалогу?"],
    ["Открыть внешний промпт", "Open external prompt", "Відкрити зовнішній промпт"],
    ["← Назад", "← Back", "← Назад"],
    ["Пропустить задание", "Skip task", "Пропустити завдання"],
    ["Сначала говорите, затем проверяйте. Не торопитесь.", "Speak first, then check. Take your time.", "Спочатку говоріть, потім перевіряйте. Не поспішайте."],
    ["Все карточки пройдены", "All cards completed", "Усі картки пройдено"],
    ["Завершить упражнение", "Finish exercise", "Завершити вправу"],
    ["Самостоятельная попытка", "Independent attempt", "Самостійна спроба"],
    ["Повтор без эталона", "Repeat without the model", "Повтор без зразка"],
    ["Новая ситуация", "New situation", "Нова ситуація"],
    ["Ответьте вслух. Откройте пример только после попытки.", "Answer aloud. Open the example only after trying.", "Дайте відповідь уголос. Відкрийте приклад лише після спроби."],
    ["Я ответил — проверить", "I have answered — check", "Я відповів — перевірити"],
    ["Подсказка", "Hint", "Підказка"],
    ["Не вспомнил", "Could not recall", "Не пригадав"],
    ["Возможный ответ", "Possible answer", "Можлива відповідь"],
    ["Вы открыли эталон до самостоятельного ответа. Отметьте, было ли выражение знакомо.", "You opened the model before answering independently. Indicate whether the expression was familiar.", "Ви відкрили зразок до самостійної відповіді. Зазначте, чи був вираз знайомим."],
    ["Оцените именно ответ до открытия примера. Другие естественные формулировки тоже могут передавать смысл.", "Assess your answer before opening the example. Other natural expressions may also convey the meaning.", "Оцініть саме відповідь до відкриття прикладу. Інші природні формулювання також можуть передавати зміст."],
    ["Узнал выражение", "Recognised the expression", "Упізнав вираз"],
    ["Не узнал", "Did not recognise it", "Не впізнав"],
    ["Не уверен", "Not sure", "Не впевнений"],
    ["Вспомнил целевую модель уверенно", "Recalled the target pattern confidently", "Упевнено пригадав цільову модель"],
    ["Вспомнил, но с трудом", "Recalled it with difficulty", "Пригадав, але із труднощами"],
    ["Передал смысл иначе", "Expressed the meaning differently", "Передав зміст інакше"],
    ["Не получилось, но выражение знакомо", "Could not answer, but the expression is familiar", "Не вдалося, але вираз знайомий"],
    ["Не получилось и не узнал", "Could not answer or recognise it", "Не вдалося й не впізнав"],
    ["Эталон скрыт. Произнесите ещё раз.", "The model is hidden. Say it again.", "Зразок приховано. Скажіть ще раз."],
    ["Получилось", "Succeeded", "Вдалося"],
    ["Пока нет", "Not yet", "Поки ні"],
    ["Используйте английский в новой ситуации.", "Use English in a new situation.", "Використайте англійську в новій ситуації."],
    ["Использовал целевую модель", "Used the target pattern", "Використав цільову модель"],
    ["Пока не удалось", "Not successful yet", "Поки не вдалося"],
    ["Произнесите ответ своими словами. Допустима вымышленная роль.", "Answer in your own words. You may use a fictional role.", "Дайте відповідь своїми словами. Можна обрати вигадану роль."],
    ["Я ответил — самопроверка", "I have answered — self-check", "Я відповів — самоперевірка"],
    ["Оцените выполненную попытку, а не пример.", "Assess your attempt, rather than the example.", "Оцініть власну спробу, а не приклад."],
    ["Сохранить самооценку", "Save self-assessment", "Зберегти самооцінку"],
    ["Услышьте свой английский", "Listen to your English", "Почуйте свою англійську"],
    ["Запись по желанию · только на вашем устройстве", "Optional recording · stays on your device", "Запис за бажанням · лише на вашому пристрої"],
    ["Записать голос", "Record voice", "Записати голос"],
    ["Записать ещё", "Record another", "Записати ще"],
    ["Записать заново", "Record again", "Записати знову"],
    ["Сохранить запись", "Save recording", "Зберегти запис"],
    ["Запрашиваем разрешение…", "Requesting permission…", "Запитуємо дозвіл…"],
    ["● Идёт запись", "● Recording", "● Триває запис"],
    ["Остановить", "Stop", "Зупинити"],
    ["Скорость", "Speed", "Швидкість"],
    ["Скорость аудио", "Audio speed", "Швидкість аудіо"],
    ["Аудио к заданию", "Task audio", "Аудіо до завдання"],
    ["Аудиофайл не найден.", "Audio file not found.", "Аудіофайл не знайдено."],
    ["Нужна транскрипция", "Show transcript", "Показати транскрипцію"],
    ["Скрыть текст", "Hide text", "Приховати текст"],
    ["Я пересказал — проверить", "I have retold it — check", "Я переказав — перевірити"],
    ["Скрыть текст и пересказать снова", "Hide text and retell again", "Приховати текст і переказати знову"],
    ["Текст скрыт. Повторите пересказ своими словами.", "The text is hidden. Retell it again in your own words.", "Текст приховано. Повторіть переказ своїми словами."],
    ["Я пересказал", "I have retold it", "Я переказав"],
    ["Завершить", "Finish", "Завершити"],
    ["Ответьте вслух, не читая готовый ответ.", "Answer aloud without reading a model answer.", "Дайте відповідь уголос, не читаючи готової відповіді."],
    ["Сохранить и продолжить", "Save and continue", "Зберегти й продовжити"],
    ["Со смысловым планом", "With an outline", "Зі змістовим планом"],
    ["Без плана", "Without an outline", "Без плану"],
    ["Без ограничения времени", "No time limit", "Без обмеження часу"],
    ["Старт", "Start", "Почати"],
    ["Пауза", "Pause", "Пауза"],
    ["Сброс", "Reset", "Скинути"],
    ["Таймер считает время речи, не оценивает её.", "The timer tracks speaking time; it does not assess speech.", "Таймер відлічує час мовлення, а не оцінює його."],
    ["Завершить раунды", "Finish rounds", "Завершити раунди"],
    ["Следующий раунд", "Next round", "Наступний раунд"],
    ["Сохранить результат", "Save result", "Зберегти результат"],
    ["Ориентир достигнут. Можно спокойно завершить мысль.", "Suggested time reached. Take your time to finish your thought.", "Орієнтовний час минув. Можна спокійно завершити думку."],
    ["Сравните свои записи или оцените речь по памяти. Нет данных — не применимо.", "Compare your recordings or assess your speech from memory. Choose not applicable when no data is available.", "Порівняйте свої записи або оцініть мовлення з пам’яті. Якщо даних немає, виберіть «Не застосовується»."],
    ["Что повторить?", "What should you review?", "Що повторити?"],
    ["Выберите не более трёх уже проверенных выражений.", "Choose up to three expressions you have already practised.", "Виберіть не більше трьох уже перевірених виразів."],
    ["Проверенных выражений пока нет.", "No expressions have been assessed yet.", "Перевірених виразів поки немає."],
    ["Нет данных", "No data", "Немає даних"],
    ["Да", "Yes", "Так"],
    ["Нет", "No", "Ні"],
    ["Не применимо", "Not applicable", "Не застосовується"],
    ["Завершено", "Completed", "Завершено"],
    ["Внешнее выполнение", "Completed externally", "Виконано зовнішньо"],
    ["Пропущено", "Skipped", "Пропущено"],
    ["Результат сохранён", "Result saved", "Результат збережено"],
    ["Можно вернуться к заданию", "You can return to this task", "Можна повернутися до завдання"],
    ["Следующее задание →", "Next task →", "Наступне завдання →"],
    ["Пройти заново", "Try again", "Пройти знову"],
    ["Необязательно. Вы можете выполнить связанные тренировочные задания в книге. Сайт ничего не отправляет во внешний ИИ.", "Optional. You can complete the related practice tasks here. This site sends nothing to an external AI.", "Необов’язково. Пов’язані тренувальні завдання можна виконати тут. Сайт нічого не надсилає до зовнішнього ШІ."],
    ["Промпт содержит задания текущего урока и инструкции собеседнику.", "The prompt contains this lesson’s tasks and instructions for your partner.", "Промпт містить завдання поточного уроку та інструкції співрозмовнику."],
    ["Текст промпта", "Prompt text", "Текст промпту"],
    ["Копировать промпт", "Copy prompt", "Копіювати промпт"],
    ["Пропустить внешнюю практику", "Skip external practice", "Пропустити зовнішню практику"],
    ["Если вы уже прошли связанные задания во внешнем голосовом ИИ, отметьте это отдельно. Текстовый ИИ не заменяет устную речь.", "If you completed the related tasks with an external voice AI, record that separately. Text AI does not replace speaking aloud.", "Якщо ви виконали пов’язані завдання в зовнішньому голосовому ШІ, позначте це окремо. Текстовий ШІ не замінює усного мовлення."],
    ["Связанные задания выполнены голосом во внешнем ИИ", "Related tasks completed with an external voice AI", "Пов’язані завдання виконано голосом у зовнішньому ШІ"],
    ["Учебная иллюстрация к заданию", "Illustration for the task", "Навчальна ілюстрація до завдання"],
    ["Текстовое описание изображения", "Text description of the image", "Текстовий опис зображення"],
    ["Изображение недоступно.", "Image unavailable.", "Зображення недоступне."],
    ["Завершить диалог", "Finish dialogue", "Завершити діалог"],
    ["К самооценке", "Go to self-assessment", "До самооцінки"],
    ["Следующая реплика", "Next turn", "Наступна репліка"],
    ["Я ответил вслух", "I have answered aloud", "Я відповів уголос"],
    ["Исправьте вслух. После попытки ошибочная форма будет скрыта.", "Correct it aloud. The incorrect form will be hidden after your attempt.", "Виправте вголос. Після спроби помилкову форму буде приховано."],
    ["Скрыть ошибку и проверить", "Hide the error and check", "Приховати помилку й перевірити"],
    ["Исправил самостоятельно", "Corrected it independently", "Виправив самостійно"],
    ["Нужна была помощь", "Needed help", "Потрібна була допомога"],
    ["Произнесите правильный вариант без текста.", "Say the correct version without looking at the text.", "Скажіть правильний варіант без тексту."],
    ["Сохраните первую устную попытку. Эталоны откроются в блоке самопроверки, после независимых проб.", "Save your first spoken attempt. Models appear in the self-check section after the independent tasks.", "Збережіть першу усну спробу. Зразки відкриються в блоці самоперевірки після незалежних проб."],
    ["Зафиксировать попытку", "Save attempt", "Зафіксувати спробу"],
    ["Не получилось", "Could not complete it", "Не вдалося"],
    ["Эталоны после независимых попыток", "Models after independent attempts", "Зразки після незалежних спроб"],
    ["Отметьте узнавание после просмотра эталонов. Оно не означает самостоятельное извлечение.", "Assess recognition after viewing the models. Recognition is different from independent recall.", "Позначте впізнавання після перегляду зразків. Воно не означає самостійного пригадування."],
    ["Сохранить первую попытку", "Save first attempt", "Зберегти першу спробу"],
    ["Повторения внутри курса · максимум 10 доступных заданий за блок", "Course review · up to 10 available tasks per session", "Повторення в межах курсу · до 10 доступних завдань за блок"],
    ["Новый смысловой контекст", "A new context", "Новий змістовий контекст"],
    ["Вспомнить", "Recall", "Пригадати"],
    ["Курс завершён. Новые повторения не назначаются.", "The course is complete. No new reviews are scheduled.", "Курс завершено. Нові повторення не призначаються."],
    ["На данный момент нет назначенных повторений. Продолжайте урок.", "No reviews are due at the moment. Continue your lesson.", "Наразі призначених повторень немає. Продовжуйте урок."],
    ["История повторений", "Review history", "Історія повторень"],
    ["Запланировано", "Scheduled", "Заплановано"],
    ["Очередь появится после первых попыток.", "Your review queue will appear after your first attempts.", "Черга повторень з’явиться після перших спроб."],
    ["Повторяйте не более десяти карточек за блок. После L40 учебная очередь останавливается.", "Review up to ten cards per session. The review queue stops after L40.", "Повторюйте не більше десяти карток за блок. Після L40 навчальна черга зупиняється."],
    ["Для рекомендации нужно пять проверенных ответов.", "Five assessed answers are needed for a recommendation.", "Для рекомендації потрібно п’ять перевірених відповідей."],
    ["Попробуйте более простой маршрут или дополнительные подсказки.", "Try an easier route or additional hints.", "Спробуйте простіший маршрут або додаткові підказки."],
    ["Можно попробовать меньше подсказок или более сложный маршрут.", "You can try fewer hints or a more challenging route.", "Можна спробувати менше підказок або складніший маршрут."],
    ["Текущий маршрут пока подходит.", "Your current route seems suitable.", "Поточний маршрут поки підходить."],
    ["Рекомендация основана на самооценке.", "This recommendation is based on self-assessment.", "Рекомендація ґрунтується на самооцінці."],
    ["Прохождение и доступность языка — разные показатели.", "Completion and language availability measure different things.", "Проходження та доступність мови — різні показники."],
    ["Уверенных ответов без помощи", "Confident answers without help", "Упевнених відповідей без допомоги"],
    ["Зафиксировано попыток", "Attempts recorded", "Зафіксованих спроб"],
    ["Доступность выражений", "Expression availability", "Доступність виразів"],
    ["Модель", "Pattern", "Модель"],
    ["История попыток", "Attempt history", "Історія спроб"],
    ["Устные ответы не распознаются автоматически. Результаты — самоотчёт, а не оценка CEFR.", "Spoken answers are not transcribed automatically. Results are self-reported, not a CEFR assessment.", "Усні відповіді не розпізнаються автоматично. Результати є самозвітом, а не оцінкою CEFR."],
    ["Время", "Time", "Час"],
    ["Этап", "Stage", "Етап"],
    ["Результат", "Result", "Результат"],
    ["Помощь", "Help", "Допомога"],
    ["Недоступно", "Not available", "Недоступно"],
    ["Узнаю", "Recognise", "Упізнаю"],
    ["С помощью", "With help", "З допомогою"],
    ["Самостоятельно", "Independently", "Самостійно"],
    ["В новой ситуации", "In a new situation", "У новій ситуації"],
    ["Закреплено", "Consolidated", "Закріплено"],
    ["Первая", "Initial", "Перша"],
    ["Повтор", "Retry", "Повтор"],
    ["Перенос", "Transfer", "Перенесення"],
    ["Контроль", "Assessment", "Контроль"],
    ["Целевая модель", "Target pattern", "Цільова модель"],
    ["С трудом", "With difficulty", "Із труднощами"],
    ["Иначе", "Alternative", "Інакше"],
    ["Не удалось", "Unsuccessful", "Не вдалося"],
    ["Все учебные данные сохраняются в вашем браузере.", "All learning data is saved in your browser.", "Усі навчальні дані зберігаються у вашому браузері."],
    ["Маршрут обучения", "Learning route", "Навчальний маршрут"],
    ["R1 — с поддержкой, R2 — стандарт, R3 — более развёрнутая речь. Изменение действует на новые задания.", "R1 offers support, R2 is standard, and R3 encourages more extended speech. Changes apply to new tasks.", "R1 — з підтримкою, R2 — стандартний, R3 — розгорнутіше мовлення. Зміни діють для нових завдань."],
    ["Резервная копия", "Backup", "Резервна копія"],
    ["Экспортируйте прогресс перед очисткой браузера или сменой устройства. Аудио скачивается отдельно.", "Export your progress before clearing your browser or changing devices. Download audio separately.", "Експортуйте прогрес перед очищенням браузера або зміною пристрою. Аудіо завантажується окремо."],
    ["Экспорт JSON", "Export JSON", "Експорт JSON"],
    ["Импорт JSON", "Import JSON", "Імпорт JSON"],
    ["Удаление данных", "Delete data", "Видалення даних"],
    ["Удалить прогресс и записи", "Delete progress and recordings", "Видалити прогрес і записи"],
    ["только текущий сеанс", "current session only", "лише поточний сеанс"],
    ["Аудио хранится только на устройстве.", "Audio is stored only on your device.", "Аудіо зберігається лише на пристрої."],
    ["Загрузка…", "Loading…", "Завантаження…"],
    ["Сохранённых записей пока нет.", "No recordings saved yet.", "Збережених записів поки немає."],
    ["Запишите ответ во время практики, чтобы переслушать его и заметить свой прогресс.", "Record an answer during practice to listen back and notice your progress.", "Запишіть відповідь під час практики, щоб переслухати її та помітити свій прогрес."],
    ["К практике →", "Go to practice →", "До практики →"],
    ["Запись", "Recording", "Запис"],
    ["Скачать", "Download", "Завантажити"],
    ["Удалить", "Delete", "Видалити"],
    ["Курс завершён", "Course complete", "Курс завершено"],
    ["Практика урока сохранена", "Lesson practice saved", "Практику уроку збережено"],
    ["Следующий урок →", "Next lesson →", "Наступний урок →"],
    ["Урок завершён", "Lesson complete", "Урок завершено"],
    ["Вспомните выражение", "Recall the expression", "Пригадайте вираз"],
    ["Вспомните выражение в новом контексте.", "Recall the expression in a new context.", "Пригадайте вираз у новому контексті."],
    ["Скажите ответ вслух, не открывая эталон.", "Answer aloud without opening the model.", "Дайте відповідь уголос, не відкриваючи зразок."],
    ["Сначала завершите запись голоса.", "Finish your voice recording first.", "Спочатку завершіть запис голосу."],
    ["Сначала остановите запись.", "Stop the recording first.", "Спочатку зупиніть запис."],
    ["Не удалось сохранить прогресс. Экспортируйте резервную копию.", "Could not save progress. Export a backup.", "Не вдалося зберегти прогрес. Експортуйте резервну копію."],
    ["Аудио недоступно. Можно открыть транскрипцию.", "Audio unavailable. You can open the transcript.", "Аудіо недоступне. Можна відкрити транскрипцію."],
    ["Микрофон недоступен. Используйте HTTPS или localhost; можно отвечать без записи.", "Microphone unavailable. Use HTTPS or localhost; you can answer without recording.", "Мікрофон недоступний. Використовуйте HTTPS або localhost; можна відповідати без запису."],
    ["нет разрешения на микрофон", "microphone permission denied", "немає дозволу на мікрофон"],
    ["Запись сохранена", "Recording saved", "Запис збережено"],
    ["Не удалось сохранить запись", "Could not save the recording", "Не вдалося зберегти запис"],
    ["Удалить все локальные результаты и записи?", "Delete all local results and recordings?", "Видалити всі локальні результати та записи?"],
    ["Удалить аудиозапись?", "Delete this recording?", "Видалити аудіозапис?"],
    ["Пропустить задание? Это не считается ошибкой.", "Skip this task? It will not count as an error.", "Пропустити завдання? Це не вважається помилкою."],
    ["Промпт скопирован", "Prompt copied", "Промпт скопійовано"],
    ["Текст выделен — скопируйте вручную.", "Text selected — copy it manually.", "Текст виділено — скопіюйте вручну."],
    ["Подтвердите, что вы действительно выполнили связанные задания голосом во внешнем ИИ.", "Confirm that you completed the related tasks aloud with an external AI.", "Підтвердьте, що ви справді виконали пов’язані завдання голосом у зовнішньому ШІ."],
    ["Повторение учтено в сеансе", "Review recorded for this session", "Повторення враховано в сеансі"],
    ["Повторение сохранено", "Review saved", "Повторення збережено"],
    ["Результат учтён в текущем сеансе", "Result recorded for this session", "Результат враховано в поточному сеансі"],
    ["Несовместимый файл", "Incompatible file", "Несумісний файл"],
    ["Заменить текущий прогресс резервной копией? Аудиозаписи не изменятся.", "Replace current progress with this backup? Recordings will remain unchanged.", "Замінити поточний прогрес резервною копією? Аудіозаписи не зміняться."],
    ["Прогресс импортирован", "Progress imported", "Прогрес імпортовано"],
    ["Маршрут изменится со следующего задания.", "The route will change from the next task.", "Маршрут зміниться з наступного завдання."],
    ["Выберите максимум три выражения.", "Choose up to three expressions.", "Виберіть не більше трьох виразів."],
    ["Компонент не реализован в этом прототипе.", "This component is not available in this version.", "Цей компонент недоступний у цій версії."],
    ["Модуль {module} · Урок {lesson}", "Module {module} · Lesson {lesson}", "Модуль {module} · Урок {lesson}"],
    ["{done} из {total} заданий · {percent}%", "{done} of {total} tasks · {percent}%", "{done} із {total} завдань · {percent}%"],
    ["Урок {lesson} · {minutes} минут", "Lesson {lesson} · {minutes} min", "Урок {lesson} · {minutes} хв"],
    ["{count} блоков · {minutes} минут практики", "{count} sections · {minutes} minutes of practice", "{count} блоків · {minutes} хвилин практики"],
    ["{minutes} мин · {done} / {total} заданий", "{minutes} min · {done} / {total} tasks", "{minutes} хв · {done} / {total} завдань"],
    ["{count} уроков", "{count} lessons", "{count} уроків"],
    ["Блок {section} из {total}", "Section {section} of {total}", "Блок {section} із {total}"],
    ["Задание {task} / {total}", "Task {task} / {total}", "Завдання {task} / {total}"],
    ["Карточка {card} / {total}", "Card {card} / {total}", "Картка {card} / {total}"],
    ["Проба {task} / {total}", "Attempt {task} / {total}", "Проба {task} / {total}"],
    ["Вопрос {question} из {total}", "Question {question} of {total}", "Запитання {question} із {total}"],
    ["Подсказка {number}", "Hint {number}", "Підказка {number}"],
    ["Другие варианты: {variants}", "Other options: {variants}", "Інші варіанти: {variants}"],
    ["Раунд {round} из {total}", "Round {round} of {total}", "Раунд {round} із {total}"],
    ["Ориентир {seconds} сек", "Suggested time: {seconds} sec", "Орієнтир: {seconds} с"],
    ["Готовы к повторению · {count}", "Ready for review · {count}", "Готові до повторення · {count}"],
    ["Карточка {number}", "Card {number}", "Картка {number}"],
    ["Выполнено {done} из {total}. Пропущено: {skipped}.", "Completed {done} of {total}. Skipped: {skipped}.", "Виконано {done} із {total}. Пропущено: {skipped}."],
    ["Хранилище: {storage}.", "Storage: {storage}.", "Сховище: {storage}."],
    ["Ошибка: {error}", "Error: {error}", "Помилка: {error}"],
    ["Импорт не выполнен: {error}", "Import failed: {error}", "Імпорт не виконано: {error}"],
    ["Запись недоступна: {error}", "Recording unavailable: {error}", "Запис недоступний: {error}"],
    ["Не удалось открыть книгу: {error}", "Could not open the course: {error}", "Не вдалося відкрити курс: {error}"],
    ["{number} мин", "{number} min", "{number} хв"],
    ["{number}м", "{number}m", "{number}хв"],
    ["· {number} сек", "· {number} sec", "· {number} с"],
    ["Listening · {locale}", "Listening · {locale}", "Аудіювання · {locale}"],
    ["LESSON {number} · {title}", "LESSON {number} · {title}", "УРОК {number} · {title}"],
    ["Lesson {number} completed", "Lesson {number} completed", "Урок {number} завершено"],
    ["{advice} Рекомендация основана на самооценке.", "{advice} This recommendation is based on self-assessment.", "{advice} Рекомендація ґрунтується на самооцінці."],
    ["{title} · {minutes} мин", "{title} · {minutes} min", "{title} · {minutes} хв"],
    ["{page} · English Reactivation", "{page} · English Reactivation", "{page} · English Reactivation"],
    ["Focus Practice", "Focus Practice", "Зосереджена практика"],
    ["Повторить попытку", "Try again", "Повторити спробу"],
    ["Ответьте вслух; затем выберите смысловую ветку.", "Answer aloud, then choose the branch that matches your answer.", "Дайте відповідь уголос, а потім виберіть відповідну змістову гілку."],
    ["Ответьте и задайте встречный вопрос.", "Answer and ask a question in return.", "Дайте відповідь і поставте зустрічне запитання."],
    ["Ответьте и уточните при необходимости.", "Answer and ask for clarification if needed.", "Дайте відповідь і за потреби уточніть."],
    ["1 уроков", "1 lesson", "1 урок"],
    ["Перевод отсутствует или устарел. Показан русский текст.", "Translation missing or outdated. Russian text is shown.", "Переклад відсутній або застарілий. Показано російський текст."]
  ].map(([source,en,uk]) => [source,{en,uk}]));
  const escapeRegExp = s => s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
  const patterns = [...dictionary].map(([source,values])=>[source,values.en,values.uk]).filter(([source])=>source.includes('{')).map(([source,en,uk])=>{
    const names=[]; let cursor=0, expression='^';
    for (const match of source.matchAll(/\{(\w+)\}/g)) {
      expression+=escapeRegExp(source.slice(cursor,match.index))+'(.+?)';
      names.push(match[1]);cursor=match.index+match[0].length;
    }
    return {regex:new RegExp(expression+escapeRegExp(source.slice(cursor))+'$'),names,en,uk};
  });
  function text(value) {
    const input=String(value??''); if(language==='ru')return input;
    const clean=input.trim(); let result=dictionary.get(clean)?.[language];
    if(result==null)for(const pattern of patterns){
      const match=clean.match(pattern.regex);if(!match)continue;
      const values=Object.fromEntries(pattern.names.map((name,i)=>[name,match[i+1]]));
      result=pattern[language].replace(/\{(\w+)\}/g,(_,name)=>text(values[name]));break;
    }
    return result==null?input:input.slice(0,input.indexOf(clean))+result+input.slice(input.indexOf(clean)+clean.length);
  }
  // Retain original strings for reversible switching without replacing controls.
  // Course text has explicit inline locale values. Never look it up by wording.
  const courseValues = new Map();
  const isLocalized = value => value !== null && typeof value === 'object' && typeof value.ru === 'string';
  const escapeHTML = value => String(value).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  function courseLocale(value){
    return isLocalized(value) && language!=='ru' && value.$available?.includes(language) && value[language]?.trim() ? language : 'ru';
  }
  function courseText(value){
    return isLocalized(value) ? value[courseLocale(value)] : String(value??'');
  }
  function courseHTML(value){
    if(!isLocalized(value))return escapeHTML(value??'');
    if(!value.$key)throw new Error('Localized course text has no compiled field key. Rebuild the course.');
    courseValues.set(value.$key,value);
    return `<span class="course-localized" data-course-l10n="${escapeHTML(value.$key)}" lang="${courseLocale(value)}">${escapeHTML(courseText(value))}</span>`;
  }
  function courseTransform(value,transform,suffix){
    if(!isLocalized(value))return transform(String(value??''));
    return {...value,$key:value.$key+'/'+suffix,ru:transform(value.ru),en:value.en==null?null:transform(value.en),uk:value.uk==null?null:transform(value.uk)};
  }
  function applyCourse(root){
    const nodes=[...(root.matches?.('[data-course-l10n]')?[root]:[]),...root.querySelectorAll('[data-course-l10n]')];
    for(const node of nodes){
      const value=courseValues.get(node.dataset.courseL10n);if(!value)continue;
      node.textContent=courseText(value);node.lang=courseLocale(value);
      const fallback=language!=='ru'&&node.lang==='ru';
      node.toggleAttribute('data-l10n-fallback',fallback);
      if(fallback)node.title=text('Перевод отсутствует или устарел. Показан русский текст.');else node.removeAttribute('title');
    }
    const warning=document.getElementById('course-l10n-warning');
    if(warning){
      const count=document.querySelectorAll('[data-l10n-fallback]').length;
      warning.hidden=count===0;
      warning.textContent=language==='uk'?'Деякі переклади відсутні або застаріли. Ці тексти показано російською.':language==='en'?'Some translations are missing or outdated. These texts are shown in Russian.':'Некоторые переводы отсутствуют или устарели. Показан русский текст.';
    }
  }
  const sources=new WeakMap();
  function localise(node,property,current,setter){
    let records=sources.get(node);if(!records){records={};sources.set(node,records)}
    const previous=records[property];
    const source=previous&&current===previous.last?previous.source:current;
    const translated=text(source);records[property]={source,last:translated};
    if(current!==translated)setter(translated);
  }
  function apply(root=document.documentElement){
    if(!root)return;
    document.documentElement.lang=language;
    const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
    for(let node=walker.nextNode();node;node=walker.nextNode()){
      if(node.parentElement?.closest('script,style,textarea,.course-content,[data-course-l10n],#course-l10n-warning,[lang="en"]:not(html), [data-i18n-ignore]'))continue;
      localise(node,'text',node.nodeValue,value=>node.nodeValue=value);
    }
    const elements=[root,...root.querySelectorAll('[aria-label],[title],time[datetime]')];
    for(const element of elements){
      if(element.closest('.course-content'))continue;
      for(const attr of ['aria-label','title'])if(element.hasAttribute(attr))localise(element,attr,element.getAttribute(attr),value=>element.setAttribute(attr,value));
      if(element.matches('time[datetime]'))element.textContent=new Date(element.dateTime).toLocaleString(locales[language],{dateStyle:'short',timeStyle:'short'});
    }
    const picker=document.getElementById('ui-language');if(picker)picker.value=language;
    applyCourse(root);
  }
  function set(value){
    if(!Object.hasOwn(locales,value))return;
    language=value;try{localStorage.setItem(key,value)}catch{}
    apply();
  }
  document.getElementById('ui-language')?.addEventListener('change',event=>set(event.target.value));
  apply();
  return {text,apply,set,isLocalized,courseText,courseHTML,courseTransform,language:()=>language,locale:()=>locales[language]};
})();
