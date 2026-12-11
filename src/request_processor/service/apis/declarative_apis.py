"""Declarative MLIT Real Estate Library API definitions (APIs 4-28 and 30)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from request_processor.service.apis.base_api import (
    BasePointApi,
    BasePolygonApi,
    BaseRealEstateApi,
)
from utils.const import LIBRARY_API_URL


@dataclass(frozen=True)
class DeclarativeApiSpec:
    """Declarative specification for a standard point or polygon MLIT API."""

    code: int
    name: str
    endpoint: str
    kind: Literal["point", "polygon"]
    optional_params: tuple[tuple[str, str], ...] = ()
    strip_leading_zeros: bool = False
    response_type: str = "geojson"


DECLARATIVE_API_SPECS: tuple[DeclarativeApiSpec, ...] = (
    DeclarativeApiSpec(4, "都市計画決定GISデータ（都市計画区域_区域区分）", "XKT001", "polygon"),
    DeclarativeApiSpec(5, "都市計画決定GISデータ（用途地域）", "XKT002", "polygon"),
    DeclarativeApiSpec(6, "都市計画決定GISデータ（立地適正化計画）", "XKT003", "polygon"),
    DeclarativeApiSpec(
        7,
        "国土数値情報（小学校区）",
        "XKT004",
        "polygon",
        optional_params=(("administrativeAreaCode", "administrative_area_code"),),
    ),
    DeclarativeApiSpec(
        8,
        "国土数値情報（中学校区）",
        "XKT005",
        "polygon",
        optional_params=(("administrativeAreaCode", "administrative_area_code"),),
    ),
    DeclarativeApiSpec(9, "国土数値情報（学校）", "XKT006", "point"),
    DeclarativeApiSpec(10, "国土数値情報（保育園・幼稚園等）", "XKT007", "point"),
    DeclarativeApiSpec(11, "国土数値情報（医療機関）", "XKT010", "point"),
    DeclarativeApiSpec(
        12,
        "国土数値情報（福祉施設）",
        "XKT011",
        "point",
        optional_params=(
            ("administrativeAreaCode", "administrative_area_code"),
            ("welfareFacilityClassCode", "welfare_facility_class_code"),
            ("welfareFacilityMiddleClassCode", "welfare_facility_middle_class_code"),
            ("welfareFacilityMinorClassCode", "welfare_facility_minor_class_code"),
        ),
    ),
    DeclarativeApiSpec(13, "国土数値情報（将来推計人口250mメッシュ）", "XKT013", "polygon"),
    DeclarativeApiSpec(14, "都市計画決定GISデータ（防火・準防火地域）", "XKT014", "polygon"),
    DeclarativeApiSpec(15, "国土数値情報（駅別乗降客数）", "XKT015", "point"),
    DeclarativeApiSpec(
        16,
        "国土数値情報（災害危険区域）",
        "XKT016",
        "polygon",
        optional_params=(("administrativeAreaCode", "administrative_area_code"),),
    ),
    DeclarativeApiSpec(
        17,
        "国土数値情報（図書館）",
        "XKT017",
        "point",
        optional_params=(("administrativeAreaCode", "administrative_area_code"),),
    ),
    DeclarativeApiSpec(18, "国土数値情報（市区町村役場及び集会施設等）", "XKT018", "point"),
    DeclarativeApiSpec(
        19,
        "国土数値情報（自然公園地域）",
        "XKT019",
        "polygon",
        optional_params=(
            ("prefectureCode", "prefecture_code"),
            ("districtCode", "district_code"),
        ),
        strip_leading_zeros=True,
    ),
    DeclarativeApiSpec(20, "国土数値情報（大規模盛土造成地マップ）", "XKT020", "polygon"),
    DeclarativeApiSpec(
        21,
        "国土数値情報（地すべり防止地区）",
        "XKT021",
        "polygon",
        optional_params=(
            ("prefectureCode", "prefecture_code"),
            ("administrativeAreaCode", "administrative_area_code"),
        ),
    ),
    DeclarativeApiSpec(
        22,
        "国土数値情報（急傾斜地崩壊危険区域）",
        "XKT022",
        "polygon",
        optional_params=(
            ("prefectureCode", "prefecture_code"),
            ("administrativeAreaCode", "administrative_area_code"),
        ),
    ),
    DeclarativeApiSpec(23, "都市計画決定GISデータ（地区計画）", "XKT023", "polygon"),
    DeclarativeApiSpec(24, "都市計画決定GISデータ（高度利用地区）", "XKT024", "polygon"),
    DeclarativeApiSpec(25, "国土交通省都市局（地形区分に基づく液状化の発生傾向図）", "XKT025", "polygon"),
    DeclarativeApiSpec(26, "国土数値情報（洪水浸水想定区域（想定最大規模））", "XKT026", "polygon"),
    DeclarativeApiSpec(27, "国土数値情報（高潮浸水想定区域）", "XKT027", "polygon"),
    DeclarativeApiSpec(28, "国土数値情報（津波浸水想定）", "XKT028", "polygon"),
    DeclarativeApiSpec(
        30,
        "国土数値情報（人口集中地区）",
        "XKT031",
        "polygon",
        optional_params=(("administrativeAreaCode", "administrative_area_code"),),
    ),
)


def _build_declarative_api_class(spec: DeclarativeApiSpec) -> type[BaseRealEstateApi]:
    base_cls = BasePointApi if spec.kind == "point" else BasePolygonApi
    return type(
        f"RealEstateApi{spec.code}",
        (base_cls,),
        {
            "__module__": __name__,
            "API_CONFIG": {
                "name": spec.name,
                "path": f"{LIBRARY_API_URL}/{spec.endpoint}",
                "response_type": spec.response_type,
            },
            "OPTIONAL_PARAM_MAPPING": dict(spec.optional_params),
            "STRIP_LEADING_ZEROS": spec.strip_leading_zeros,
        },
    )


DECLARATIVE_API_CLASSES: dict[int, type[BaseRealEstateApi]] = {
    spec.code: _build_declarative_api_class(spec) for spec in DECLARATIVE_API_SPECS
}
