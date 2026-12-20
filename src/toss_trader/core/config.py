"""
설정 관리 모듈
"""
import json, os
from dataclasses import dataclass, field
@dataclass
class APIConfig:
    base_url: str = "https://openapi.tossinvest.com"
    token_url: str = "/oauth2/token"
@dataclass
class CredentialConfig:
    client_id: str = ""
    client_secret: str = ""
    account_seq: str = "1"
@dataclass
class TradingConfig:
    api: APIConfig = field(default_factory=APIConfig)
    credentials: CredentialConfig = field(default_factory=CredentialConfig)
    token_refresh_threshold_seconds: int = 50
    max_retries: int = 3
    retry_delay_seconds: int = 1
    default_market: str = "KR"
    @classmethod
    def from_file(cls, config_path: str) -> 'TradingConfig':
        with open(config_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        config = cls()
        if 'api' in data:
            api_data = data['api']
            config.api.base_url = api_data.get('base_url', config.api.base_url)
            config.api.token_url = api_data.get('token_url', config.api.token_url)
        if 'credentials' in data:
            cred_data = data['credentials']
            config.credentials.client_id = cred_data.get('client_id', '')
            config.credentials.client_secret = cred_data.get('client_secret', '')
            config.credentials.account_seq = cred_data.get('account_seq', '1')
        if 'trading' in data:
            trade_data = data['trading']
            config.token_refresh_threshold_seconds = trade_data.get('token_refresh_threshold_seconds', config.token_refresh_threshold_seconds)
            config.max_retries = trade_data.get('max_retries', config.max_retries)
            config.retry_delay_seconds = trade_data.get('retry_delay_seconds', config.retry_delay_seconds)
            config.default_market = trade_data.get('default_market', config.default_market)
        return config
    @classmethod
    def from_env(cls) -> 'TradingConfig':
        config = cls()
        config.credentials.client_id = os.getenv('TOSS_CLIENT_ID', '')
        config.credentials.client_secret = os.getenv('TOSS_CLIENT_SECRET', '')
        config.credentials.account_seq = os.getenv('TOSS_ACCOUNT_SEQ', '1')
        base_url = os.getenv('TOSS_API_BASE_URL')
        if base_url: config.api.base_url = base_url
        return config
    def validate(self) -> bool:
        errors = []
        if not self.credentials.client_id: errors.append("client_id가 설정되지 않았습니다.")
        if not self.credentials.client_secret: errors.append("client_secret가 설정되지 않았습니다.")
        if not self.credentials.account_seq: errors.append("account_seq가 설정되지 않았습니다.")
        if errors:
            for error in errors: print(f"  [ERROR] {error}")
            return False
        return True