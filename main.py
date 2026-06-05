from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, Optional
import asyncio
import time
import traceback
import logging
from core.radar import TrustAsset
from core.canvas import DynamicCanvas

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="狂风·掠影 - 用户流失逆转与信任截留引擎",
    description="基于FastAPI异步架构的高情商信任卡生成服务",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class UserBehavior(BaseModel):
    user_id: str
    session_id: str
    page_type: str
    action_type: str
    product_id: Optional[str] = None
    cart_value: Optional[float] = None
    time_on_page: Optional[int] = None
    exit_intent: Optional[bool] = False
    device_type: Optional[str] = "mobile"
    os_type: Optional[str] = None

class ShadowCardResponse(BaseModel):
    success: bool
    trace_id: str
    hash_stamp: str
    image_base64: Optional[str] = None
    message: str
    response_time_ms: int

trust_asset = TrustAsset()
canvas = DynamicCanvas()

def generate_shadow_card_sync(user_context: Dict[str, Any]) -> tuple:
    try:
        logger.debug("Assembling trust data...")
        trust_data = trust_asset.assemble_trust_data(user_context)
        logger.debug("Rendering shadow card...")
        image_buffer, hash_stamp = canvas.render_shadow_card(trust_data)
        logger.debug(f"Generated hash stamp: {hash_stamp}")
        return image_buffer, hash_stamp, trust_data["trace_id"]
    except Exception as e:
        logger.error(f"Error in generate_shadow_card_sync: {e}")
        logger.error(traceback.format_exc())
        raise

@app.post("/api/v1/shadow-card", response_model=ShadowCardResponse)
async def create_shadow_card(request: Request, behavior: UserBehavior):
    start_time = time.time()
    trace_id = f"API-{int(time.time() * 1000)}-{hash(behavior.user_id) % 10000}"
    logger.debug(f"Received request with trace_id: {trace_id}")
    
    try:
        user_context = behavior.dict()
        logger.debug(f"User context: {user_context}")
        
        loop = asyncio.get_event_loop()
        image_buffer, hash_stamp, data_trace_id = await asyncio.wait_for(
            loop.run_in_executor(None, generate_shadow_card_sync, user_context),
            timeout=1.0
        )
        
        import base64
        image_base64 = base64.b64encode(image_buffer.read()).decode('utf-8')
        
        response_time_ms = int((time.time() - start_time) * 1000)
        logger.debug(f"Response time: {response_time_ms}ms")
        
        return ShadowCardResponse(
            success=True,
            trace_id=data_trace_id,
            hash_stamp=hash_stamp,
            image_base64=image_base64,
            message="信任卡生成成功",
            response_time_ms=response_time_ms
        )
    
    except asyncio.TimeoutError:
        response_time_ms = int((time.time() - start_time) * 1000)
        logger.error(f"Timeout error, response_time: {response_time_ms}ms")
        raise HTTPException(
            status_code=503,
            detail={
                "success": False,
                "trace_id": trace_id,
                "message": "服务暂时繁忙，请稍后重试",
                "response_time_ms": response_time_ms,
                "error_type": "timeout"
            }
        )
    except Exception as e:
        response_time_ms = int((time.time() - start_time) * 1000)
        error_trace = traceback.format_exc()
        logger.error(f"Internal error: {e}")
        logger.error(f"Traceback: {error_trace}")
        raise HTTPException(
            status_code=500,
            detail={
                "success": False,
                "trace_id": trace_id,
                "message": str(e),
                "response_time_ms": response_time_ms,
                "error_type": "internal_error"
            }
        )

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "shadow-card-engine"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        workers=4
    )