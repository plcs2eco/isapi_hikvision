# getimage01.py
import requests
from requests.auth import HTTPDigestAuth
import hashlib
import uuid
import datetime
import pytz
import xml.etree.ElementTree as ET
import os
import json
# 接続情報（adminアカウントを使用）
NVR = json.loads(os.getenv('HIKVISION'))
NVR_IP = NVR['ip']+':65008'
USER = NVR['camera_user']     
PASSWORD = NVR['camera_password']  
# ポート80は省略してURLを構築

# タイムアウト回避のため、非常に狭い検索範囲を維持
start_time_str = "2025-11-20T00:00:00Z"
end_time_str = "2025-11-21T18:20:00Z" 
search_uuid = str(uuid.uuid4())

# =========================================================
# ★★★ ISAPI ファイル検索 (POST) - 画像 (PicSegment) ★★★
# =========================================================

# 1. 検索用XMLの定義 (画像検索に修正)
SEARCH_XML_DATA = f"""<?xml version="1.0" encoding="utf-8"?>
<CMSearchDescription>
  <searchID>{search_uuid}</searchID>
  <trackList>
    <trackID>801</trackID>
  </trackList>
  <timeSpanList>
    <timeSpan>
      <startTime>{start_time_str}</startTime>
      <endTime>{end_time_str}</endTime>
    </timeSpan>
  </timeSpanList>
  <maxResults>100</maxResults>
  <searchResultPosition>0</searchResultPosition>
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
        # print("--- 検索結果XML ---")
        # print(search_response.text) 
        # print("--------------------")
    elif search_response.status_code == 400:
        print(f"❌ 検索リクエスト失敗: HTTP 400 Bad Request (XMLエラー)")
        print(f"エラー応答全文:\n{search_response.text}")
    else:
        print(f"❌ 検索リクエスト失敗: HTTPステータスコード {search_response.status_code}")
        print(f"エラー応答全文:\n{search_response.text}")
        
except requests.exceptions.Timeout as e:
    print(f"\n❌ エラー: Read timed out。XML受理後にNVRが切断しました。")
    print("問題は XML の内容ではなく、NVRの検索サービスが不安定である可能性が高いです。")

try:
    # 1. XML文字列を解析
    root = ET.fromstring(search_response.text)
    
    non_video_items= []
    
    # 2. すべての検索結果アイテム (<matchList>の下にある<searchMatchItem>) を反復処理
    # .//searchMatchItem はXML全体からこのタグを探します
    for item in root.findall('.//searchMatchItem'):
        
        # 3. mediaSegmentDescriptor の中にある contentType タグを探す
        content_type_element = item.find('./mediaSegmentDescriptor/contentType')
        
        # 4. contentType が存在し、かつ "video" ではない場合、情報を抽出
        if content_type_element is not None and content_type_element.text != 'video':
            
            # タイムスタンプを取得
            start_time = item.find('./timeSpan/startTime').text
            end_time = item.find('./timeSpan/endTime').text
            
            # <playbackURI> (ダウンロードに必要な情報が含まれる可能性あり) を取得
            playback_uri_element = item.find('./mediaSegmentDescriptor/playbackURI')
            playback_uri = playback_uri_element.text if playback_uri_element is not None else "N/A"
            
            non_video_items.append({
                'type': content_type_element.text,
                'start_time': start_time,
                'end_time': end_time,
                'uri': playback_uri
            })
    
    # 5. 結果の表示
    if non_video_items:
        print("\n=======================================================")
        print(f"✅ Video 以外のコンテンツを発見: 合計 {len(non_video_items)} 件")
        print("=======================================================")
        
        for i, item in enumerate(non_video_items):
            print(f"--- アイテム {i+1} ---")
            print(f"  ContentType: **{item['type']}**")
            print(f"  時刻範囲: {item['start_time']} から {item['end_time']}")
            print(f"  URI (DL/再生): {item['uri']}")
            
    else:
        print("\n--- 検索範囲内に Video 以外の ContentType (pic, eventなど) は見つかりませんでした。---")
        
except ET.ParseError as e:
    print(f"\n❌ XML解析エラーが発生しました: {e}")
    print("NVRからのXMLレスポンスが不正な形式である可能性があります。")
# ----------------------------------------------------