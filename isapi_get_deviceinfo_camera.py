# getimage01.py
import requests
from requests.auth import HTTPDigestAuth
from datetime import datetime
import hashlib
import os
import json
# レコーダーのIPアドレス、ユーザー名、パスワード、チャンネル番号を設定
NVR = json.loads(os.getenv('HIKVISION'))
NVR_IP = NVR['ip']+':65008'
USER = NVR['camera_user']     
PASSWORD = NVR['camera_password']  
channel_number = "801"

# 現在の日時を取得
current_time = datetime.now()
formatted_time = current_time.strftime("%Y%m%d%H%M%S")

# ハッシュ値を生成（ここでは単純な例として現在時刻のMD5ハッシュを使用）
hash_value = hashlib.md5(formatted_time.encode()).hexdigest()

# ハッシュ値の最初の5文字を取得
hash_value_short = hash_value[:5]

# ファイル名を生成（ファイル名は年月日＋5桁のハッシュ値）
filename = f"{formatted_time}_{hash_value_short}.jpg"

# スクリーンショット取得用のURL
url = f"http://{NVR_IP}/ISAPI/System/deviceInfo"
# url = f"http://{ip_address}/ISAPI/Streaming/channels/{channel_number}/picture"

# リクエストの送信（Digest認証を使用）
response = requests.get(url, auth=HTTPDigestAuth(USER, PASSWORD))
print(response.text)
# スクリーンショットの保存
if response.status_code == 200:
    with open(filename, 'wb') as file:
        file.write(response.content)
else:
    print(f"Error: {response}")