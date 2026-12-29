<p align="center">
  <a href="https://farlook.dev"><img src="https://raw.githubusercontent.com/farlookhq/farlook-python/main/banner.png" width="100%" alt="Farlook for Python"></a>
</p>

<p align="center">
  <strong>Python 3.10+</strong> &nbsp;·&nbsp; <a href="#install">Quickstart</a> &nbsp;·&nbsp; <a href="https://github.com/farlookhq/farlook-python/blob/main/farlook/__init__.py">Client reference</a> &nbsp;·&nbsp; <a href="https://farlook.dev/docs/search">API docs</a> &nbsp;·&nbsp; <a href="https://github.com/farlookhq/farlook-python/releases">Releases</a> &nbsp;·&nbsp; <a href="https://farlook.dev/docs/sdks">All SDKs</a>
</p>

With Farlook, you can find and read web pages in Python without writing a scraper for each site.

- Search the web and get links with short excerpts.
- Turn a page into Markdown or extract specific fields as JSON.
- Read up to 20 URLs in one background job.
- Compare two archived versions of a pricing page.
- Generate a research report with links to the sources.

## Install

```bash
python -m pip install farlook-sdk
```

## Connect your workspace

For the examples below, create a [workspace key](https://farlook.dev/dashboard/keys) with `usage` and `extract` access. Set these variables on your server:

```bash
export FARLOOK_BASE_URL="https://farlook.dev"
export FARLOOK_API_KEY="your-workspace-key"
```

> [!TIP]
> Use the origin without `/v1`. Keep the key out of browser bundles, mobile apps and source control.

## Read your balance

Run this first to verify authentication. **Cost: 0 credits.**

```python
import os
from farlook import Farlook

client = Farlook(os.environ["FARLOOK_API_KEY"], os.environ["FARLOOK_BASE_URL"])
balance = client.usage()
print(f"{balance['plan']}: {balance['credits']} credits remaining")
```

## Extract Markdown

Use the same client to get the PostgreSQL overview as Markdown. A successful request costs **1 credit**.

```python
response = client.extract("https://www.postgresql.org/about/", formats=["markdown"])
print(response["data"][0]["content"]["markdown"])
```

Catch `FarlookError` to inspect the HTTP `status` and response `body`.

## What you can build

| Task | Python methods | Returns |
| :--- | :--- | :--- |
| [Find relevant pages](https://farlook.dev/docs/search) | `search` | Ranked results and excerpts |
| [Read one page](https://farlook.dev/docs/extract) | `extract` | Markdown, text, HTML or structured JSON |
| [Compare past versions](https://farlook.dev/docs/rewind) | `rewind` | Timeline, archived page or diff |
| [Read archived pages](https://farlook.dev/docs/contents) | `contents` | Text and per-URL status for up to 10 URLs |
| [Discover URLs](https://farlook.dev/docs/map) | `map` | Background job |
| [Read multiple pages](https://farlook.dev/docs/crawl) | `crawl` · `batch_extract` | Background job |
| [Write a sourced report](https://farlook.dev/docs/research) | `research` | Background job |
| [Manage jobs](https://farlook.dev/docs/async-jobs) | `jobs` · `job` · `cancel_job` | Status, results or cancellation |
| [Track delivery](https://farlook.dev/docs/register-webhook) | `register_webhook` · `webhook_status` | Webhook delivery status |
| [Check usage](https://farlook.dev/docs/usage) | `usage` · `logs` | Balance and request history |

## Farlook Data

```python
methods = client.data.methods(category='social', platform='twitter')
info = client.data.method('twitter.search')['data']
if info['available']:
    page = client.data.call(info['id'], {'query': 'OpenAI'})
```

The [catalog](https://farlook.dev/docs/data) is free to read and filtered by your key's
permissions (for example `social`). Inspect `available`, `price` and `input_schema`
before calling a method. Each call returns one page and may spend credits.
For the next page, keep the input, add `cursor` from `pagination.next_cursor` and
use a new idempotency key. Reuse a key only for retries of identical input.
Catalog cursors belong to the original list and filters.

## Read a past version

With the `extract` scope, pass `snapshot_as_of` (for example, `2025-01-01`) to
`extract` to read the latest available capture at or before 00:00 UTC
on that date. If there's no capture, Farlook won't fetch the live page.
Each timeline or returned page costs 1 credit. A comparison costs 2 credits.
Generated summaries and semantic highlights together add at most 1 credit per page.

## From request to report

```mermaid
flowchart LR
    A["research"] --> B["job.id"]
    B --> C["job"]
    C -->|pending| C
    C -->|succeeded| D["job.result"]
    C -->|failed or cancelled| E["Stop"]
```

Save the job ID and use a key with the `jobs` scope. Wait between checks or
[register a webhook](https://farlook.dev/docs/register-webhook) to receive the result.
The same pattern applies to map, crawl and batch extraction.

<details>
<summary><strong>Troubleshooting and safe retries</strong></summary>

| HTTP | What to check |
| --- | --- |
| `401` / `403` | Verify the key is active and has the [required scope](https://farlook.dev/docs/authentication). |
| `402` | Check the workspace balance and [credit costs](https://farlook.dev/docs/credits). |
| `429` | Wait for `Retry-After` before retrying. |

For retries of the same submission, reuse its `Idempotency-Key` and keep the payload identical.
Use a fresh key for a new submission. [Error reference](https://farlook.dev/docs/errors)

</details>

<p align="center">
  <a href="https://farlook.dev">Farlook</a> · <a href="https://farlook.dev/pricing">Pricing</a> · <a href="https://github.com/farlookhq/farlook-python/issues">Report an issue</a> · <a href="https://github.com/farlookhq">More integrations</a>
</p>
