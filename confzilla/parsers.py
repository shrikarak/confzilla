import json

def parse_json(file_path):
    with open(file_path, 'r') as f:
        return json.load(f)

def parse_env(file_path):
    with open(file_path, 'r') as f:
        config = {}
        for line in f:
            line = line.strip()
            if line and not line.startswith('#'):
                key, value = line.split('=', 1)
                config[key.strip()] = value.strip()
        return config

def parse_yaml(file_path):
    try:
        import yaml
    except ImportError:
        raise ImportError("PyYAML is not installed. Please install it with 'pip install pyyaml'")
    with open(file_path, 'r') as f:
        return yaml.safe_load(f)

def parse_toml(file_path):
    try:
        import toml
    except ImportError:
        raise ImportError("toml is not installed. Please install it with 'pip install toml'")
    with open(file_path, 'r') as f:
        return toml.load(f)
