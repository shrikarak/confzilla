import os
from pathlib import Path
from . import parsers

class DotDict(dict):
    def __getattr__(self, item):
        if item in self:
            value = self[item]
            if isinstance(value, dict) and not isinstance(value, DotDict):
                value = self[item] = DotDict(value)
            return value
        raise AttributeError(f"'Config' object has no attribute '{item}'")

    __setattr__ = dict.__setitem__
    __delattr__ = dict.__delitem__

class Config:
    def __init__(self):
        self._config = DotDict()
        self._load()

    def _merge_config(self, new_config, target=None):
        if target is None:
            target = self._config
        
        for key, value in new_config.items():
            if (key in target and isinstance(target[key], dict) and isinstance(value, dict)):
                self._merge_config(value, target=target[key])
            else:
                # Type casting for environment variables
                if isinstance(target.get(key), bool):
                    target[key] = str(value).lower() in ('true', '1', 'yes')
                elif isinstance(target.get(key), int):
                    target[key] = int(value)
                elif isinstance(target.get(key), float):
                    target[key] = float(value)
                else:
                    target[key] = value

    def _load(self):
        cwd = Path.cwd()
        # Reversed order of precedence: file -> .env -> env var
        # So we load them in that order and let them be overwritten.
        
        # 1. Config files
        for directory in [cwd] + list(cwd.parents):
            for filename in ["config.json", "config.yaml", "config.toml"]:
                filepath = directory / filename
                if filepath.exists():
                    parser = None
                    if filename.endswith(".toml"):
                        try:
                            parser = parsers.parse_toml
                        except ImportError:
                            continue
                    elif filename.endswith(".yaml"):
                        try:
                            parser = parsers.parse_yaml
                        except ImportError:
                            continue
                    elif filename.endswith(".json"):
                        parser = parsers.parse_json
                    
                    if parser:
                        self._merge_config(parser(filepath))
                        break # Only load first found config file
            else: # continue if the inner loop wasn't broken
                continue
            break # break if inner loop was broken

        # 2. .env file
        for directory in [cwd] + list(cwd.parents):
            env_path = directory / ".env"
            if env_path.exists():
                self._merge_config(parsers.parse_env(env_path))
                break

        # 3. Environment variables
        self._merge_config(DotDict({k: v for k, v in os.environ.items()}))
    
    def __getattr__(self, name):
        return getattr(self._config, name)

    def __getitem__(self, key):
        return self._config[key]

    def get(self, key, default=None):
        return self._config.get(key, default)

config = Config()
