import pathlib
import re
import sys
import unittest
from unittest.mock import MagicMock, patch

_SRC_DIR = str(pathlib.Path(__file__).resolve().parent.parent / "src")
if _SRC_DIR not in sys.path:
    sys.path.insert(0, _SRC_DIR)

from request_processor.common import change_address, requester  # noqa: E402
from utils import geocoder, reverse_geocoder  # noqa: E402


class TestHttpSecurity(unittest.TestCase):
    def test_requester_get_enforces_tls_verify_and_timeout(self):
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"data": [{"ok": True}]}
        with patch("request_processor.common.requester.requests.get", return_value=mock_resp) as mock_get:
            res = requester.get("https://example.com/api", params={"a": "1"})

        self.assertEqual(res, {"data": [{"ok": True}]})
        _, kwargs = mock_get.call_args
        self.assertIs(kwargs["verify"], True)
        self.assertIsInstance(kwargs["timeout"], (int, float))
        self.assertGreater(kwargs["timeout"], 0)
        mock_resp.raise_for_status.assert_called_once()

    def test_change_address_get_libraryapi_enforces_tls_verify_timeout_and_raise_for_status(self):
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"data": [{"id": "13101", "name": "千代田区"}]}
        with patch("request_processor.common.change_address.requests.get", return_value=mock_resp) as mock_get:
            res = change_address.get_libraryapi("13")

        self.assertEqual(res["data"][0]["name"], "千代田区")
        _, kwargs = mock_get.call_args
        self.assertIs(kwargs["verify"], True)
        self.assertIsInstance(kwargs["timeout"], (int, float))
        self.assertGreater(kwargs["timeout"], 0)
        mock_resp.raise_for_status.assert_called_once()

    def test_geocoder_get_latlon_uses_params_tls_verify_and_timeout(self):
        mock_resp = MagicMock()
        mock_resp.json.return_value = [{"geometry": {"coordinates": [139.7671, 35.6812]}}]
        with patch("utils.geocoder.requests.get", return_value=mock_resp) as mock_get:
            coords = geocoder.get_latlon("東京都千代田区丸の内1丁目&bad=param")

        self.assertEqual(coords, [139.7671, 35.6812])
        args, kwargs = mock_get.call_args
        self.assertNotIn("?", args[0])
        self.assertEqual(kwargs["params"], {"q": "東京都千代田区丸の内1丁目&bad=param"})
        self.assertIs(kwargs["verify"], True)
        self.assertIsInstance(kwargs["timeout"], (int, float))
        self.assertGreater(kwargs["timeout"], 0)
        mock_resp.raise_for_status.assert_called_once()

    def test_reverse_geocoder_get_citycd_uses_params_tls_verify_and_timeout(self):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {"results": {"muniCd": "13101", "lv01Nm": "丸の内一丁目"}}
        with patch("utils.reverse_geocoder.requests.get", return_value=mock_resp) as mock_get:
            muni_cd, lv_01_nm = reverse_geocoder.get_citycd(35.6812, 139.7671)

        self.assertEqual((muni_cd, lv_01_nm), ("13101", "丸の内一丁目"))
        args, kwargs = mock_get.call_args
        self.assertNotIn("?", args[0])
        self.assertEqual(kwargs["params"], {"lat": 35.6812, "lon": 139.7671})
        self.assertIs(kwargs["verify"], True)
        self.assertIsInstance(kwargs["timeout"], (int, float))
        self.assertGreater(kwargs["timeout"], 0)

    def test_no_verify_false_in_src(self):
        src_root = pathlib.Path(__file__).resolve().parent.parent / "src"
        offenders = [
            str(p.relative_to(src_root))
            for p in src_root.rglob("*.py")
            if re.search(r"verify\s*=\s*(?:False|0)(?!\.\d)\b", p.read_text(encoding="utf-8", errors="ignore"))
        ]
        self.assertEqual(
            offenders,
            [],
            f"Found forbidden TLS verify disabled (verify=False/0) in: {offenders}",
        )


if __name__ == "__main__":
    unittest.main()
