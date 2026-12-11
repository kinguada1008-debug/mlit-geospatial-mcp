from enum import IntEnum

from request_processor.service.apis.declarative_apis import DECLARATIVE_API_CLASSES
from request_processor.service.apis.real_estate_api1 import RealEstateApi1
from request_processor.service.apis.real_estate_api2 import RealEstateApi2
from request_processor.service.apis.real_estate_api3 import RealEstateApi3
from request_processor.service.apis.real_estate_api29 import RealEstateApi29


class APIEnum(IntEnum):
    # APIコードとクラスを関連付けるEnum
    API1 = 1
    API2 = 2
    API3 = 3
    API4 = 4
    API5 = 5
    API6 = 6
    API7 = 7
    API8 = 8
    API9 = 9
    API10 = 10
    API11 = 11
    API12 = 12
    API13 = 13
    API14 = 14
    API15 = 15
    API16 = 16
    API17 = 17
    API18 = 18
    API19 = 19
    API20 = 20
    API21 = 21
    API22 = 22
    API23 = 23
    API24 = 24
    API25 = 25
    API26 = 26
    API27 = 27
    API28 = 28
    API29 = 29
    API30 = 30

    def get_instance(
        self,
        req_body: dict,
        converted: dict,
    ):
        # APIコードに対応するクラスをインスタンス化して返す
        cls = CLASS_MATRIX.get(self)
        if not cls:
            raise ValueError(f"存在しないAPIコード：{self}")

        return cls(req_body, converted)

    @classmethod
    def from_code(cls, code: int):
        # 数字のコードからEnumを取得
        try:
            return APIEnum(code)
        except ValueError:
            raise ValueError(f"存在しないAPIコード：{code}")


# マトリクス（コード→クラスの対応表）
CLASS_MATRIX = {
    APIEnum.API1: RealEstateApi1,
    APIEnum.API2: RealEstateApi2,
    APIEnum.API3: RealEstateApi3,
    **{APIEnum(code): cls for code, cls in DECLARATIVE_API_CLASSES.items() if code != 29},
    APIEnum.API29: RealEstateApi29,
}
