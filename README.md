<p align="center">
  <img src="assets/banner.png" alt="Memento: time travel for your AI agent" width="100%">
</p>

<p align="center">
  <b>The web forgets. Your agent doesn't have to.</b><br>
  A Claude Code and Codex skill to explore the past of any web page and track how it changed.
</p>

<p align="center">
  <b>English</b> · <a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <img src="assets/demo.gif" alt="Animated illustration: a question about the GitHub home page and a year-by-year answer" width="90%">
</p>

## Real example

*"How did the GitHub home page change since 2012?"* A shortened, translated answer from a live run:

| Snapshot | Headline | What the page said |
|---|---|---|
| [2012](https://web.archive.org/web/20120612150442/https://github.com/) | GitHub is the best way to collaborate with others | Explains what git is; public repositories are free |
| [2016](https://web.archive.org/web/20160602012102/https://github.com/) | How people build software | Unlimited private repositories on paid plans |
| [2020](https://web.archive.org/web/20200601004049/https://github.com/) | Built for developers | 50M developers; more focus on Enterprise |
| [2024](https://web.archive.org/web/20240601000114/https://github.com/) | Let's build from here | Copilot comes first; 100M+ developers |
| [2026](https://web.archive.org/web/20260601001858/https://github.com/) | The future of building happens together | Developers, agents and code on one platform |

## Install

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

Start a new session after installing. Codex may block network access in its sandbox:
approve it when asked, the archives cannot be reached without it.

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

**Early release (v0.1).** It works: a yearly timeline from the Wayback Machine has been run on a live site.
Other commands and sources are covered by offline tests only so far.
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
