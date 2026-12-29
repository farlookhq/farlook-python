import json
import unittest
from io import BytesIO
from unittest.mock import patch

from farlook import Farlook


class DataTest(unittest.TestCase):
    def test_catalog_and_call(self):
        data = Farlook("fixture", "https://farlook.invalid").data
        with patch.object(data._client._opener, "open", side_effect=lambda *a, **kw: BytesIO(b'{"data":[]}')) as send:
            data.categories()
            data.platforms(category="demo")
            data.platform("store")
            data.methods(q="a&b", cursor="25")
            data.method("store.item")
            data.call("store.item", {"sku": "001", "cursor": "a+b="}, idempotency_key="demo")
            data.call("twitter.search", {})
            requests = [call.args[0] for call in send.call_args_list]
            self.assertEqual([r.selector for r in requests], [
                "/v1/data/categories", "/v1/data/platforms?category=demo", "/v1/data/platforms/store",
                "/v1/data/methods?q=a%26b&cursor=25", "/v1/data/methods/store/item",
                "/v1/data/store/item", "/v1/data/twitter/search",
            ])
            self.assertEqual(json.loads(requests[5].data), {"sku": "001", "cursor": "a+b="})
            self.assertEqual(requests[5].get_header("Idempotency-key"), "demo")
            self.assertEqual(requests[6].data, b"{}")
            for invalid in ["../usage", "store.a/b", "store.item?x", "store..item"]:
                with self.assertRaises(ValueError):
                    data.call(invalid, {})
            self.assertEqual(send.call_count, 7)
