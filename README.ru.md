<p align="center">
  <img src="assets/banner.png" alt="Memento: машина времени для вашего ИИ-агента" width="100%">
</p>

<p align="center"><a href="README.md">English</a> · <b>Русский</b></p>

Скилл для Claude Code: что было на любой странице раньше и как она менялась.

## Установка

```bash
claude plugin marketplace add maksimnovikov-cloud/memento
claude plugin install memento@memento-web
```

Нужны Python 3 и интернет. Для PDF: `pdftotext` или `pypdf`.

## Примеры запросов

- Что изменилось в этих условиях с 2018 года?
- Когда подорожало?
- Найди удалённую статью.
- Что было на этом домене раньше?
- Пройди по sites.csv и собери, что каждый сайт писал о доставке.

## Статус

**Ранняя версия 0.1.** Проверена на поддельном архиве, на настоящих сайтах ещё нет.
Нет снимка не значит, что страницы не было.

Автор: **Maksim Novikov**. Лицензия MIT.
