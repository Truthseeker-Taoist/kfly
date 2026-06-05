import requests
import json

url = "http://localhost:9999/api/v1/shadow-card"
payload = {
    "user_id": "U12345",
    "session_id": "S98765",
    "page_type": "product_detail",
    "action_type": "exit_intent",
    "exit_intent": True,
    "cart_value": 899.0,
    "time_on_page": 156,
    "device_type": "mobile"
}

print("=" * 50)
print("【狂风·掠影】信任截留引擎 - 测试结果")
print("=" * 50)

try:
    response = requests.post(url, json=payload)
    result = response.json()
    
    print(f"成功：{result.get('success')}")
    print(f"响应时间：{result.get('response_time_ms')}ms")
    print(f"追踪 ID: {result.get('trace_id')}")
    print(f"防伪戳：{result.get('hash_stamp')}")
    print(f"消息：{result.get('message')}")
    if result.get('image_base64'):
        print(f"图片大小：{len(result['image_base64'])} bytes")
    print("=" * 50)
except Exception as e:
    print(f"错误：{e}")