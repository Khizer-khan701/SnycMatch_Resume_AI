from pydantic_settings import BaseSettings,SettingsConfigDict

class Setting(BaseSettings):
    GOOGLE_API_KEY :str
    
    model_config=SettingsConfigDict(env_file=".env",extra="ignore")

settings=Setting()
