<p align="center">
  <img src="assets/banner.png" alt="Memento: time travel for your AI agent" width="100%">
</p>

<p align="center">
  <b>The web forgets. Your agent doesn't have to.</b><br>
  A Claude Code skill to explore the past of any web page and track how it changed.
</p>

<p align="center">
  <b>English</b> · <a href="README.ru.md">Русский</a>
</p>

## Install

```bash
claude plugin marketplace add maksimnovikov-cloud/memento
claude plugin install memento@memento-web
```

You need Python 3 and internet access. To read PDFs, install `pdftotext` or `pypdf`.

## Ask in plain language

- *"What changed in these terms since 2018?"*
- *"When did this price go up?"*
- *"Find the article they deleted."*
- *"What was on this domain before?"*
- *"Go through sites.csv and collect what each one said about delivery."*

## Why Memento

| | |
|---|---|
| **Receipts included** | Facts come with a date, a quote and a snapshot link |
| **Easy on tokens** | Only matching lines reach the model |
| **Cached and resumable** | Reruns cost no archive requests; long lists continue where they stopped |
| **More than one archive** | Wayback Machine, Arquivo.pt, and Common Crawl on demand |
| **Your machine, your limits** | Requests are paced and never bypass archive rate limits |

## Commands

The skill runs these for you; you can also run them yourself from
`plugins/memento/skills/memento/`.

| Command | What it does |
|---|---|
| `captures` | Lists the pages an archive has for a site |
| `changes` | Shows when a page changed |
| `compare` | Shows the difference between two years |
| `timeline` | Reads one snapshot per year |
| `batch` | Runs the same question over a CSV of URLs |
| `inflation` | Fetches the consumer price index (World Bank) |

## Status and limits

**Early release (v0.1).** Tested against a fake archive; not yet verified on live sites.
Bug reports are welcome in [Issues](https://github.com/maksimnovikov-cloud/memento/issues).

- No snapshot does not mean the page never existed.
- Pages built with JavaScript may be saved without their text.

Not affiliated with the Internet Archive or the Memento protocol (RFC 7089).

## Development

```bash
python tests/test_memento.py
```

## Author

**Maksim Novikov** ([@maksimnovikov-cloud](https://github.com/maksimnovikov-cloud)). MIT License.
