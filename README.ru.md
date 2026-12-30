<p align="center">
  <img src="assets/banner.png" alt="Memento: машина времени для вашего ИИ-агента" width="100%">
</p>

<p align="center"><a href="README.md">English</a> · <b>Русский</b></p>

Скилл для Claude Code и Codex: что было на любой странице раньше и как она менялась.

<p align="center">
  <img src="assets/demo.gif" alt="Анимация: вопрос про главную GitHub и ответ по годам" width="90%">
</p>

## Живой пример

*«Как менялась главная страница GitHub с 2012 года?»* Сокращённый ответ из настоящего запуска:

| Снимок | Заголовок | Что было на странице |
|---|---|---|
| [2012](https://web.archive.org/web/20120612150442/https://github.com/) | GitHub is the best way to collaborate with others | Объясняется, что такое git; публичные репозитории бесплатны |
| [2016](https://web.archive.org/web/20160602012102/https://github.com/) | How people build software | Безлимитные приватные репозитории на платных планах |
| [2020](https://web.archive.org/web/20200601004049/https://github.com/) | Built for developers | 50 млн разработчиков; больше внимания Enterprise |
| [2024](https://web.archive.org/web/20240601000114/https://github.com/) | Let's build from here | Copilot на первом месте; 100+ млн разработчиков |
| [2026](https://web.archive.org/web/20260601001858/https://github.com/) | The future of building happens together | Разработчики, агенты и код на одной платформе |

## Установка

**Claude Code**

```bash
claude plugin marketplace add maksimnovikov-cloud/memento
claude plugin install memento@memento-web
```

**Codex**

```bash
codex plugin marketplace add maksimnovikov-cloud/memento
codex plugin add memento@memento-web
```

После установки начните новую сессию. Codex может закрывать доступ в сеть:
разрешите его, когда спросит, без этого архивы недоступны.

Нужны Python 3 и интернет. Для PDF: `pdftotext` или `pypdf`.

## Примеры запросов

- Что изменилось в этих условиях с 2018 года?
- Когда подорожало?
- Найди удалённую статью.
- Что было на этом домене раньше?
- Пройди по sites.csv и собери, что каждый сайт писал о доставке.

## Статус

**Ранняя версия 0.1.** Работает: хронология по годам из Wayback Machine проверена на настоящем сайте.
Остальные команды и источники пока проверены только офлайн-тестами.
Нет снимка не значит, что страницы не было.

Автор: **Maksim Novikov**. Лицензия MIT.
