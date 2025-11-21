# getimage01.py
import requests
from requests.auth import HTTPDigestAuth
import hashlib
import uuid
import datetime
import pytz
import os
import json
# 接続情報（adminアカウントを使用）
NVR = json.loads(os.getenv('HIKVISION'))
NVR_IP = NVR['ip']+':65008'
USER = NVR['camera_user']     
PASSWORD = NVR['camera_password']  
# ポート80は省略してURLを構築

# タイムアウト回避のため、非常に狭い検索範囲を維持
start_time_str = "2025-11-21T08:00:00Z"
end_time_str = "2025-11-21T09:05:00Z" 
search_uuid = str(uuid.uuid4())

# =========================================================
# ★★★ ISAPI ファイル検索 (POST) - ver20 / PicSegment ★★★
# =========================================================

# 1. 検索用XMLの定義 (ver20形式で画像検索)
SEARCH_XML_DATA = f"""<?xml version: "1.0" encoding="utf-8"?>
<CMSearchDescription>
<searchID>C92DC285-8F30-0001-40C6-F0EFA8FB18B5</searchID>
<trackList>
<trackID>801</trackID></trackList>
<timeSpanList>
<timeSpan>
<startTime>2025-11-21T00:00:00Z</startTime>
<endTime>2025-11-21T09:10:59Z</endTime>
</timeSpan>
</timeSpanList>
<maxResults>100</maxResults>
<searchResultPostion>0</searchResultPostion>
<metadataList>
<metadataDescriptor>//recordType.meta.std-cgi.com</metadataDescriptor>
</metadataList>
</CMSearchDescription>"""

# 2. 実行する ISAPI のパスと完全な URL を設定 (ポート省略)
ISAPI_PATH = "/ISAPI/ContentMgmt/search"
ISAPI_URL = f"http://{NVR_IP}{ISAPI_PATH}" # ポート番号を省略

print(f"\n🚀 ファイル検索を実行 (POST {ISAPI_PATH}) - ver20...")

# 3. requests.post を使って XML データを送信
try:
    search_response = requests.post(
        ISAPI_URL,
        data=SEARCH_XML_DATA,
        headers={'Content-Type': 'application/xml; charset=UTF-8'}, 
        auth=HTTPDigestAuth(USER, PASSWORD), # 確定したDigest認証
        timeout=60 
    )
    
    # 4. 結果の確認
    if search_response.status_code == 200:
        print("🎉 ISAPI画像検索成功 (HTTP 200 OK)！")
        print("--- 検索結果XML ---")
        print(search_response.text) 
        print("--------------------")
    elif search_response.status_code == 400:
        print(f"❌ 検索リクエスト失敗: HTTP 400 Bad Request (XMLエラー)")
        print(f"エラー応答全文:\n{search_response.text}")
    else:
        print(f"❌ 検索リクエスト失敗: HTTPステータスコード {search_response.status_code}")
        print(f"エラー応答全文:\n{search_response.text}")
        
except requests.exceptions.Timeout as e:
    print(f"\n❌ エラー: Read timed out。XML受理後にNVRが切断しました。")
    print("問題は XML の内容ではなく、NVRの検索サービスが不安定である可能性が高いです。")