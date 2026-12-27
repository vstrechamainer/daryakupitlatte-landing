# Лендинг DaryaKupitLatte

Одностраничный сайт для селлеров: белая закупка в Китае. Все кнопки ведут в WhatsApp.

## Что где лежит

- `index.html` — готовая страница, шрифт и картинки уже внутри. Собирается скриптом, руками не правится.
- `og.png` — картинка для превью ссылки.
- `src/page.html` — тексты, стили и скрипты. Правки вносятся здесь.
- `src/scene.svg` — анимированная схема в блоке «Как это работает».
- `src/img/` — 3D-картинки, `src/scene3d.py` — сцена Blender, из которой они отрендерены (нужен пакет `bpy`).
- `src/og.html` — шаблон для `og.png`.

## Сборка

```bash
cd src && python3 build.py
```

Нужен только Python 3. Скрипт обновит `index.html` и создаст временный `src/og-ready.html`: это страница 1200×630, с которой снимается `og.png`.

## Публикация

Сайт открывается через GitHub Pages из ветки `main`: https://vstrechamainer.github.io/daryakupitlatte-landing/

Для другого хостинга нужны только `index.html` и `og.png`.

## Перед запуском

Настройки собраны в объекте `SITE` в `src/page.html`.

- [ ] Настоящий номер WhatsApp и телефон (сейчас временный +7 777 777 77 77)
- [ ] Telegram
- [ ] БИН и адрес в Казахстане
- [ ] Название компании в Китае
- [ ] Срок оплаты фабрике
- [ ] Номера счётчиков аналитики
- [ ] Свой домен: заменить адрес GitHub Pages в `og:url` и `og:image`
- [ ] `draft: false`, чтобы скрыть пометки черновика

## Сайт с тигром

Папка `tiger/`, стиль — бумажная вырезка:

- [Лендинг «Работай правильно»](https://vstrechamainer.github.io/daryakupitlatte-landing/tiger/) — `tiger/index.html`
- [Айдентика](https://vstrechamainer.github.io/daryakupitlatte-landing/tiger/identity/) — логотип, маскот, цвета, шрифты, фактуры, правила; предметы в SVG лежат в `tiger/identity/svg/`
- [Постер](https://vstrechamainer.github.io/daryakupitlatte-landing/tiger/poster/) — первый вариант хедера, ключевая иллюстрация

Сборка: `cd tiger/src && python3 build.py` (нужен пакет `shapely`). Фигуры и фактуры рисует `art.py`, композиции собирает `scene.py`, тексты и стили — в `page.html`, `identity.html` и `poster.html`. Шрифт Dela Gothic One, лицензия OFL. Предметы для блоков рисует `props.py`.

Номер WhatsApp, Telegram, БИН, адрес и срок оплаты задаются в объекте `SITE` в `tiger/src/page.html`; пустые поля на странице скрыты. Номер сейчас временный, индексация закрыта (`meta robots`).
