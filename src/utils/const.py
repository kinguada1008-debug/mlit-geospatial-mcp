import os

ZOOM = 15
MAP_URL_ZOOM = 16
SURVER_YEAR = 2025

####### 不動産ライブラリに関する定数定義 #######
# API情報
LIBRARY_API_KEY = os.getenv("LIBRARY_API_KEY")
LIBRARY_API_URL = "https://www.reinfolib.mlit.go.jp/ex-api/external"

####### 逆ジオコーダ（国土地理院） #######
RE_RGEOCODER_URL = "https://mreversegeocoder.gsi.go.jp/reverse-geocoder/LonLatToAddress"

####### ジオコーダ（国土地理院） #######
RGEOCODER_URL = "https://msearch.gsi.go.jp/address-search/AddressSearch"
