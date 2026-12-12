"""Offline unit tests for the declarative API registry, schema alignment, and payload builder."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

_SRC_DIR = str(Path(__file__).resolve().parent.parent / "src")
if _SRC_DIR not in sys.path:
    sys.path.insert(0, _SRC_DIR)

from request_processor.enums.api_enum import APIEnum, CLASS_MATRIX  # noqa: E402
from request_processor.models.api_models import RequestModel  # noqa: E402
from request_processor.service.apis.base_api import BasePointApi, BasePolygonApi  # noqa: E402
from request_processor.service.apis.declarative_apis import DECLARATIVE_API_SPECS  # noqa: E402
from tools.multi_api import API_SPEC  # noqa: E402
from utils.const import LIBRARY_API_URL  # noqa: E402
from utils.payload import build_payload  # noqa: E402

_DUMMY_CONVERTED = {
    "lat": 35.681236,
    "lon": 139.767125,
    "x": 29100,
    "y": 12900,
    "x_frac": 0.5,
    "y_frac": 0.5,
    "muni_cd": "13101",
    "lv_01_nm": "丸の内",
}


class TestApiRegistry(unittest.TestCase):
    def test_all_30_apis_registered_and_instantiable(self):
        self.assertEqual(len(CLASS_MATRIX), 30)
        for code in range(1, 31):
            api_enum = APIEnum.from_code(code)
            self.assertIn(api_enum, CLASS_MATRIX)
            instance = api_enum.get_instance({"distance": 425}, _DUMMY_CONVERTED)
            self.assertEqual(instance.__class__.__name__, f"RealEstateApi{code}")
            self.assertTrue(instance.API_CONFIG.get("name"))
            self.assertIn(instance.API_CONFIG.get("response_type"), ("json", "geojson"))

    def test_declarative_api_endpoints_and_base_classes(self):
        spec_by_code = {spec.code: spec for spec in DECLARATIVE_API_SPECS}
        self.assertEqual(len(spec_by_code), 26)
        self.assertNotIn(1, spec_by_code)
        self.assertNotIn(2, spec_by_code)
        self.assertNotIn(3, spec_by_code)
        self.assertNotIn(29, spec_by_code)

        for code, spec in spec_by_code.items():
            instance = APIEnum.from_code(code).get_instance({}, _DUMMY_CONVERTED)
            expected_base = BasePointApi if spec.kind == "point" else BasePolygonApi
            self.assertIsInstance(instance, expected_base)
            self.assertEqual(instance.API_CONFIG["path"], f"{LIBRARY_API_URL}/{spec.endpoint}")

        self.assertEqual(
            APIEnum.API11.get_instance({}, _DUMMY_CONVERTED).API_CONFIG["path"],
            f"{LIBRARY_API_URL}/XKT010",
        )
        self.assertEqual(
            APIEnum.API12.get_instance({}, _DUMMY_CONVERTED).API_CONFIG["path"],
            f"{LIBRARY_API_URL}/XKT011",
        )
        self.assertEqual(
            APIEnum.API30.get_instance({}, _DUMMY_CONVERTED).API_CONFIG["path"],
            f"{LIBRARY_API_URL}/XKT031",
        )

    def test_optional_param_mapping_and_api19_lstrip_zeros(self):
        api7 = APIEnum.API7.get_instance({"administrative_area_code": ["13101", "13102"]}, _DUMMY_CONVERTED)
        self.assertEqual(api7._build_params()["administrativeAreaCode"], "13101,13102")

        api12 = APIEnum.API12.get_instance(
            {
                "administrative_area_code": "13101",
                "welfare_facility_class_code": ["01", "05"],
                "welfare_facility_middle_class_code": ["0101"],
                "welfare_facility_minor_class_code": ["010101"],
            },
            _DUMMY_CONVERTED,
        )
        params12 = api12._build_params(29100, 12900)
        self.assertEqual(params12["administrativeAreaCode"], "13101")
        self.assertEqual(params12["welfareFacilityClassCode"], "01,05")
        self.assertEqual(params12["welfareFacilityMiddleClassCode"], "0101")
        self.assertEqual(params12["welfareFacilityMinorClassCode"], "010101")

        api19 = APIEnum.API19.get_instance(
            {"prefecture_code": ["08", "13"], "district_code": ["01", "12"]},
            _DUMMY_CONVERTED,
        )
        params19 = api19._build_params()
        self.assertEqual(params19["prefectureCode"], "8,13")
        self.assertEqual(params19["districtCode"], "1,12")

        api21 = APIEnum.API21.get_instance(
            {"prefecture_code": ["13"], "administrative_area_code": ["13104"]},
            _DUMMY_CONVERTED,
        )
        params21 = api21._build_params()
        self.assertEqual(params21["prefectureCode"], "13")
        self.assertEqual(params21["administrativeAreaCode"], "13104")

    def test_request_model_distance_conditional_field(self):
        coords = [{"lat": 35.681236, "lon": 139.767125}]
        for api_code in [1, 2, 3, 9, 10, 11, 12, 15, 17, 18, 29]:
            req = RequestModel(coordinates=coords, target_apis=[api_code], distance=300)
            self.assertEqual(req.distance, 300, f"API {api_code} should keep distance")

        poly_req = RequestModel(coordinates=coords, target_apis=[4, 5], distance=300)
        self.assertIsNone(poly_req.distance)

    def test_build_payload_preserves_welfare_facility_minor_class_code(self):
        payload = build_payload(
            spec=API_SPEC,
            args={
                "lat": 35.681236,
                "lon": 139.767125,
                "target_apis": [12],
                "welfare_facility_minor_class_code": ["010101"],
            },
        )
        self.assertEqual(payload["welfare_facility_minor_class_code"], ["010101"])


if __name__ == "__main__":
    unittest.main()
