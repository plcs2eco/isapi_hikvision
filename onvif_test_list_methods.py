from zeep.exceptions import Fault
from onvif import ONVIFCamera
import os
import json
# カメラの接続情報
NVR = json.loads(os.getenv('HIKVISION'))
NVR_IP = NVR['ip']
PORT = 80
USER = NVR['onvif_user']     
PASSWORD = NVR['onvif_password']  

def get_device_information(ip, port, user, password):
    try:
        camera = ONVIFCamera(ip, port, user, password)
        # device_service = camera.devicemgmt
        device_service = camera.create_devicemgmt_service()
        device_info = device_service.GetDeviceInformation()
        print(device_info)

    except Fault as e:
        print(e)
    except Exception as e:
        print(e)
        
    # 3. ★ 実行メソッドが格納されている内部クライアントを取得 ★
    execution_client = device_service.ws_client
    
    print("--- ✅ Device Management Service メソッド一覧 ---")
    
    # 4. 実行クライアントに dir() を適用し、SOAPメソッドを抽出
    methods = dir(execution_client)
    onvif_methods = [
            m for m in methods 
            if not m.startswith('_') and m[0].isupper()
        ] 

    for method_name in onvif_methods:
        print(method_name)
if __name__ == "__main__":
    get_device_information(NVR_IP, PORT, USER, PASSWORD)