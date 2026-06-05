$body = @"
{
    "user_id": "U12345",
    "session_id": "S98765",
    "page_type": "product_detail",
    "action_type": "exit_intent",
    "exit_intent": true,
    "cart_value": 899.0,
    "time_on_page": 156,
    "device_type": "mobile"
}
"@

$result = Invoke-RestMethod -Uri "http://localhost:9999/api/v1/shadow-card" -Method POST -Body $body -ContentType "application/json"

Write-Host "========================================"
Write-Host "【狂风·掠影】信任截留引擎 - 测试结果"
Write-Host "========================================"
Write-Host "成功：$($result.success)"
Write-Host "响应时间：$($result.response_time_ms)ms"
Write-Host "追踪 ID: $($result.trace_id)"
Write-Host "防伪戳：$($result.hash_stamp)"
Write-Host "消息：$($result.message)"
Write-Host "图片大小：$($result.image_base64.Length) bytes"
Write-Host "========================================"