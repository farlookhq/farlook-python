# Farlook Python SDK

Python 3.10+ client for the Farlook REST API.

```python
import os
from farlook import Farlook

client = Farlook(os.environ["FARLOOK_API_KEY"], os.environ["FARLOOK_BASE_URL"])
print(client.usage())
print(client.extract("https://example.com/", formats=["text"]))
```

Background operations return a job ID. Use `client.job(id)` to retrieve its
status and result. `FarlookError` exposes the HTTP status and response body.
Keep API keys in server-side environment variables.
