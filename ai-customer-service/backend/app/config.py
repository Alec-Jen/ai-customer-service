import os
from pathlib import Path
from typing import Optional
import yaml
from functools import lru_cache


class Settings:
    """
    应用配置类
    
    支持从环境变量读取配置，也支持从config.yaml文件读取
    """
    
    def __init__(self):
        """从环境变量和配置文件初始化配置"""
        # 应用信息
        self.app_name = os.getenv("APP_NAME", "AI智能客服平台")
        self.app_version = os.getenv("APP_VERSION", "1.0.0")
        self.debug = os.getenv("DEBUG", "true").lower() == "true"
        
        # 服务器
        self.host = os.getenv("HOST", "0.0.0.0")
        self.port = int(os.getenv("PORT", "8000"))
        
        # MongoDB配置
        self.mongodb_url = os.getenv(
            "MONGODB_URL", 
            f"mongodb://{os.getenv('MONGODB_HOST', 'localhost')}:{os.getenv('MONGODB_PORT', '27017')}"
        )
        self.mongodb_database = os.getenv("MONGODB_DATABASE", "ai_customer_service")
        
        # 安全配置
        self.secret_key = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
        self.algorithm = os.getenv("ALGORITHM", "HS256")
        self.access_token_expire_minutes = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))
        
        # AI配置
        self.ai_default_provider = os.getenv("AI_DEFAULT_PROVIDER", "litellm")
        self.ai_timeout = int(os.getenv("AI_TIMEOUT", "60"))
        self.ai_max_retries = int(os.getenv("AI_MAX_RETRIES", "3"))
        
        # LiteLLM配置
        self.litellm_api_base = os.getenv("LITELLM_API_BASE", "http://localhost:4000")
        
        # Ollama配置
        self.ollama_api_base = os.getenv("OLLAMA_API_BASE", "http://localhost:11434")
        
        # DeepSeek配置
        self.deepseek_api_key = os.getenv("DEEPSEEK_API_KEY", "")
        self.deepseek_api_base = os.getenv("DEEPSEEK_API_BASE", "https://api.deepseek.com")
        
        # 通义千问配置
        self.qwen_api_key = os.getenv("QWEN_API_KEY", "")
        self.qwen_api_base = os.getenv("QWEN_API_BASE", "https://dashscope.aliyuncs.com/compatible-mode/v1")
        
        # 用户配置
        self.user_guest_message_limit = int(os.getenv("USER_GUEST_MESSAGE_LIMIT", "10"))
        
        # 上传配置
        self.upload_max_size = int(os.getenv("UPLOAD_MAX_SIZE", "10485760"))
        self.upload_dir = os.getenv("UPLOAD_DIR", "./data/uploads")
        
        # 企业微信通知配置
        self.wecom_webhook_url = os.getenv("WECOM_WEBHOOK_URL", "")
        
        # ComfyUI配置（图像生成）
        self.comfyui_enabled = os.getenv("COMFYUI_ENABLED", "false").lower() == "true"
        self.comfyui_api_url = os.getenv("COMFYUI_API_URL", "http://localhost:8188")
        self.comfyui_api_key = os.getenv("COMFYUI_API_KEY", "")
        
        # 从config.yaml加载额外配置
        self._load_yaml_config()
    
    def _load_yaml_config(self):
        """加载YAML配置文件（如果存在）"""
        yaml_path = Path("config/config.yaml")
        if yaml_path.exists():
            try:
                with open(yaml_path, 'r', encoding='utf-8') as f:
                    yaml_config = yaml.safe_load(f) or {}
                    # 合并YAML配置（环境变量优先级更高）
                    if 'ai' in yaml_config:
                        ai_cfg = yaml_config['ai']
                        if 'litellm' in ai_cfg:
                            if not self.litellm_api_base:
                                self.litellm_api_base = ai_cfg['litellm'].get('api_base', self.litellm_api_base)
                    if 'notify' in yaml_config:
                        notify_cfg = yaml_config['notify']
                        if 'wecom' in notify_cfg.get('channels', []):
                            wecom = next((c for c in notify_cfg['channels'] if c.get('id') == 'wecom'), None)
                            if wecom and not self.wecom_webhook_url:
                                self.wecom_webhook_url = wecom.get('config', {}).get('webhook_url', '')
            except Exception:
                pass


def load_yaml_config(config_path: str) -> dict:
    """加载YAML配置文件"""
    path = Path(config_path)
    if path.exists():
        with open(path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f) or {}
    return {}


# 获取配置的函数
def get_settings() -> Settings:
    """获取配置实例"""
    return Settings()


# 全局配置实例
settings = Settings()
