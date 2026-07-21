"""
Configuration management for Jarvis
Loads and validates settings from environment and config files
"""

import os
from pathlib import Path
from typing import Optional
from pydantic import BaseSettings, Field
from dotenv import load_dotenv


# Load .env file
load_dotenv()


class Settings(BaseSettings):
    """Application settings"""
    
    # API Keys
    gemini_api_key: str = Field(default="", env="GEMINI_API_KEY")
    openai_api_key: str = Field(default="", env="OPENAI_API_KEY")
    
    # Smart Home
    kasa_username: str = Field(default="", env="KASA_USERNAME")
    kasa_password: str = Field(default="", env="KASA_PASSWORD")
    
    # Messaging
    whatsapp_api_token: str = Field(default="", env="WHATSAPP_API_TOKEN")
    telegram_bot_token: str = Field(default="", env="TELEGRAM_BOT_TOKEN")
    
    # Google Services
    weather_api_key: str = Field(default="", env="WEATHER_API_KEY")
    news_api_key: str = Field(default="", env="NEWS_API_KEY")
    
    # System Configuration
    language: str = Field(default="en", env="LANGUAGE")
    voice_speed: float = Field(default=1.0, env="VOICE_SPEED")
    theme: str = Field(default="dark", env="THEME")
    wake_word: str = Field(default="jarvis", env="WAKE_WORD")
    location: str = Field(default="New York", env="LOCATION")
    timezone: str = Field(default="America/New_York", env="TIMEZONE")
    
    # Feature Flags
    enable_voice: bool = Field(default=True, env="ENABLE_VOICE")
    enable_avatar: bool = Field(default=True, env="ENABLE_AVATAR")
    enable_smart_home: bool = Field(default=True, env="ENABLE_SMART_HOME")
    enable_web_search: bool = Field(default=True, env="ENABLE_WEB_SEARCH")
    enable_news: bool = Field(default=True, env="ENABLE_NEWS")
    enable_weather: bool = Field(default=True, env="ENABLE_WEATHER")
    enable_system_monitor: bool = Field(default=True, env="ENABLE_SYSTEM_MONITOR")
    
    # LLM Configuration
    llm_provider: str = Field(default="gemini", env="LLM_PROVIDER")
    ollama_base_url: str = Field(default="http://localhost:11434", env="OLLAMA_BASE_URL")
    local_model: str = Field(default="mistral", env="LOCAL_MODEL")
    
    # Debug & Logging
    debug: bool = Field(default=False, env="DEBUG")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_file: str = Field(default="logs/jarvis.log", env="LOG_FILE")
    
    # Paths
    data_dir: Path = Field(default_factory=lambda: Path("data"))
    logs_dir: Path = Field(default_factory=lambda: Path("logs"))
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    def __init__(self, **data):
        super().__init__(**data)
        # Create necessary directories
        self.data_dir.mkdir(exist_ok=True)
        self.logs_dir.mkdir(exist_ok=True)


_config: Optional[Settings] = None


def load_config() -> Settings:
    """Load and cache configuration"""
    global _config
    if _config is None:
        _config = Settings()
    return _config


def get_config() -> Settings:
    """Get cached configuration"""
    return load_config()