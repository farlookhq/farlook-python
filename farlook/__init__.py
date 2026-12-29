"""Farlook API client."""

import json
import re
from urllib.error import HTTPError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


class FarlookError(Exception):
    def __init__(self, status: int, body: object):
        self.status = status
        self.body = body
        super().__init__(f"Farlook API returned HTTP {status}")


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class Data:
    """Discover methods for this key and call one page at a time."""

    def __init__(self, client: "Farlook"):
        self._client = client

    def _list(self, resource, filters):
        if filters.keys() - {"category", "platform", "q", "limit", "cursor"}:
            raise ValueError("Unknown catalog filter")
        query = urlencode({k: v for k, v in filters.items() if v is not None})
        return self._client._request("GET", f"/v1/data/{resource}" + ("?" + query if query else ""))

    def categories(self, **filters):
        return self._list("categories", filters)

    def platforms(self, **filters):
        return self._list("platforms", filters)

    def methods(self, **filters):
        return self._list("methods", filters)

    def platform(self, platform: str):
        if not re.fullmatch(r"[a-z][a-z0-9_]{0,39}", platform):
            raise ValueError("Invalid platform")
        return self._client._request("GET", f"/v1/data/platforms/{platform}")

    @staticmethod
    def _path(method_id: str) -> str:
        if not re.fullmatch(r"[a-z][a-z0-9_]{0,39}\.[a-z][a-z0-9_]{0,79}", method_id):
            raise ValueError("Expected platform.method")
        return method_id.replace(".", "/")

    def method(self, method_id: str):
        return self._client._request("GET", "/v1/data/methods/" + self._path(method_id))

    def call(self, method_id: str, params: dict, *, idempotency_key: str | None = None):
        if not isinstance(params, dict):
            raise ValueError("Data input must be a JSON object")
        return self._client._request("POST", "/v1/data/" + self._path(method_id), params, idempotency_key)


class Farlook:
    def __init__(self, api_key: str, base_url: str, timeout: float = 150):
        url = urlsplit(base_url)
        if (not api_key or not url.hostname or url.username is not None or url.password is not None
                or url.query or url.fragment
                or (url.scheme != "https" and not (url.scheme == "http" and url.hostname in ("localhost", "127.0.0.1")))):
            raise ValueError("Provide an API key and HTTPS base URL (local HTTP is supported).")
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._opener = build_opener(_NoRedirect())
        self.data = Data(self)

    def _request(self, method, path, payload=None, idempotency_key=None):
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Accept": "application/json",
            "User-Agent": "Farlook-Python/0.3.0 (+https://farlook.dev/docs)",
        }
        data = None
        if payload is not None:
            data = json.dumps(payload).encode()
            headers["Content-Type"] = "application/json"
        if idempotency_key is not None:
            headers["Idempotency-Key"] = idempotency_key
        request = Request(self._base_url + path, data=data, headers=headers, method=method)
        try:
            with self._opener.open(request, timeout=self._timeout) as response:
                return json.load(response)
        except HTTPError as error:
            try:
                body = json.load(error)
            except ValueError:
                body = None
            raise FarlookError(error.code, body) from None

    def search(self, query: str, *, idempotency_key=None, **options):
        return self._request("POST", "/v1/search", {"query": query, **options}, idempotency_key)

    def extract(self, url: str, *, snapshot_as_of: str | None = None, idempotency_key=None, **options):
        if snapshot_as_of is not None:
            options["snapshotAsOf"] = snapshot_as_of
        return self._request("POST", "/v1/extract", {"url": url, **options}, idempotency_key)

    def contents(self, ids: list[str], snapshot_as_of: str, *, idempotency_key=None, **options):
        return self._request("POST", "/v1/contents", {**options, "ids": ids, "snapshotAsOf": snapshot_as_of}, idempotency_key)

    def rewind(self, url: str, snapshot_as_of: str | None = None, *, compare_as_of: str | None = None, idempotency_key=None, **options):
        if snapshot_as_of is not None:
            options["snapshotAsOf"] = snapshot_as_of
        if compare_as_of is not None:
            options["compareAsOf"] = compare_as_of
        return self._request("POST", "/v1/rewind", {**options, "url": url}, idempotency_key)

    def batch_extract(self, urls: list[str], *, idempotency_key=None, **options):
        return self._request("POST", "/v1/batch-extract", {"urls": urls, **options}, idempotency_key)

    def map(self, url: str, *, idempotency_key=None, **options):
        return self._request("POST", "/v1/map", {"url": url, **options}, idempotency_key)

    def crawl(self, url: str, *, idempotency_key=None, **options):
        return self._request("POST", "/v1/crawl", {"url": url, **options}, idempotency_key)

    def research(self, query: str, *, idempotency_key=None, **options):
        return self._request("POST", "/v1/research", {"query": query, **options}, idempotency_key)

    @staticmethod
    def _job_path(job_id: str):
        if len(job_id) != 32 or any(c not in "0123456789abcdef" for c in job_id):
            raise ValueError("Invalid job ID")
        return "/v1/jobs/" + quote(job_id, safe="")

    def job(self, job_id: str):
        return self._request("GET", self._job_path(job_id))

    def cancel_job(self, job_id: str):
        return self._request("POST", self._job_path(job_id) + "/cancel")

    def register_webhook(self, job_id: str, url: str, secret: str):
        return self._request("POST", self._job_path(job_id) + "/webhook", {"url": url, "secret": secret})

    def webhook_status(self, job_id: str):
        return self._request("GET", self._job_path(job_id) + "/webhook")

    def usage(self):
        return self._request("GET", "/v1/usage")

    def jobs(self, **filters):
        return self._request("GET", "/v1/jobs?" + urlencode(filters))

    def logs(self, **filters):
        return self._request("GET", "/v1/logs?" + urlencode(filters))
