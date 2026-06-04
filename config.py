import os

STORAGE_DIR = os.environ.get('STORAGE_DIR','storage')
META_FILE = 'metadata.json'
API_FILE = os.environ.get('API_FILE','api_keys.json')
FILE_LIFETIME = int(os.environ.get('FILE_LIFETIME', 3600 * 24))   # 24h Default
DEFAULT_LIMIT = 100 * 1024 * 1024   # 100MB
ALLOWED_EXTS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'txt', 'mp4', 'mp3'}
