# Memento

Explore the past of any web page and track how it changed, using public web archives.
Ask in plain language, for example "What changed in these terms since 2018?" or
"Find the article they deleted". Answers come with dates, quotes and snapshot links.

## Install

```
/plugin install memento --marketplace maksimnovikov-cloud/memento
```

## What it runs and connects to

The skill runs one Python 3 script (standard library only) on your machine. It sends requests to:

- web.archive.org (Internet Archive Wayback Machine)
- arquivo.pt
- index.commoncrawl.org and data.commoncrawl.org, when Common Crawl is selected
- api.worldbank.org, for the inflation command
- the current page you ask about, when a live comparison is requested

The page addresses you ask about are sent to those services. The plugin author receives nothing.
Downloaded pages are cached in `~/.cache/memento` (change with `MEMENTO_CACHE`).
Reading PDFs uses `pdftotext` or `pypdf` if installed.

## License

MIT, see LICENSE.
