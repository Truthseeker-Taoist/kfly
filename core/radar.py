from typing import Dict, List, Any
import hashlib
import time

class TrustAsset:
    def __init__(self):
        self.service_assets = [
            {"type": "正品保障", "icon": "🛡️", "desc": "官方授权渠道"},
            {"type": "极速退款", "icon": "⚡", "desc": "2小时内到账"},
            {"type": "假一赔十", "icon": "💰", "desc": "品质承诺"},
            {"type": "7天无理由", "icon": "📦", "desc": "退换无忧"},
        ]
        self.gift_assets = [
            {"name": "极光修护小样", "value": "¥68"},
            {"name": "定制化妆包", "value": "¥35"},
            {"name": "品牌会员卡", "value": "¥199"},
        ]
        self.neutral_tips = [
            "建议在肌肤状态稳定时使用",
            "开封后6个月内用完最佳",
            "配合按摩手法吸收更佳",
            "敏感肌建议先做局部测试",
        ]
    
    def get_brand_entity(self, product_name: str = "极光奢华修护精华") -> Dict[str, Any]:
        return {
            "brand": "LUXE AURORA",
            "product": product_name,
            "category": "高端大牌美妆",
            "tagline": "让肌肤如极光般闪耀",
            "original_price": 1280,
            "current_price": 899,
            "discount": "限时7折",
            "sales": 12680,
            "rating": 4.9,
            "reviews": 3256,
        }
    
    def get_service_assets(self) -> List[Dict[str, str]]:
        return self.service_assets
    
    def get_gift_assets(self) -> List[Dict[str, str]]:
        return self.gift_assets
    
    def get_neutral_tips(self) -> List[str]:
        return self.neutral_tips
    
    def assemble_trust_data(self, user_context: Dict[str, Any] = None) -> Dict[str, Any]:
        data = {
            "entity": self.get_brand_entity(),
            "services": self.get_service_assets(),
            "gifts": self.get_gift_assets(),
            "tips": self.get_neutral_tips(),
            "timestamp": int(time.time()),
            "trace_id": self._generate_trace_id(),
        }
        if user_context:
            data["user_context"] = user_context
        return data
    
    def _generate_trace_id(self) -> str:
        timestamp = str(int(time.time() * 1000))
        random_suffix = hashlib.md5(timestamp.encode()).hexdigest()[:8]
        return f"SHADOW-{timestamp}-{random_suffix}"