import os
import pytest
from pathlib import Path

# We need to import the config object from our library
from confzilla import config

@pytest.fixture(autouse=True)
def manage_environment():
    """Fixture to save and restore environment variables."""
    original_environ = dict(os.environ)
    yield
    os.environ.clear()
    os.environ.update(original_environ)

def create_config_file(directory, filename, content):
    """Helper to create a config file in a given directory."""
    path = Path(directory) / filename
    path.write_text(content)
    return path

def test_load_json(tmp_path):
    create_config_file(tmp_path, "config.json", '{"name": "test", "value": 123}')
    os.chdir(tmp_path)
    # Reload config by creating a new instance
    from confzilla.config import Config
    cfg = Config()
    assert cfg.name == "test"
    assert cfg.value == 123

def test_load_yaml(tmp_path):
    # This test will be skipped if PyYAML is not installed
    pytest.importorskip("yaml")
    create_config_file(tmp_path, "config.yaml", "name: test\nvalue: 456")
    os.chdir(tmp_path)
    from confzilla.config import Config
    cfg = Config()
    assert cfg.name == "test"
    assert cfg.value == 456

def test_load_toml(tmp_path):
    # This test will be skipped if toml is not installed
    pytest.importorskip("toml")
    create_config_file(tmp_path, "config.toml", 'name = "test"\nvalue = 789')
    os.chdir(tmp_path)
    from confzilla.config import Config
    cfg = Config()
    assert cfg.name == "test"
    assert cfg.value == 789

def test_load_env_file(tmp_path):
    create_config_file(tmp_path, ".env", "NAME=from_env_file\nVALUE=111")
    os.chdir(tmp_path)
    from confzilla.config import Config
    cfg = Config()
    assert cfg.NAME == "from_env_file"
    assert cfg.VALUE == "111" # .env values are strings

def test_precedence_env_over_env_file(tmp_path):
    create_config_file(tmp_path, ".env", "NAME=from_env_file")
    os.environ["NAME"] = "from_os_env"
    os.chdir(tmp_path)
    from confzilla.config import Config
    cfg = Config()
    assert cfg.NAME == "from_os_env"

def test_precedence_env_file_over_config_file(tmp_path):
    create_config_file(tmp_path, "config.json", '{"NAME": "from_config_file"}')
    create_config_file(tmp_path, ".env", "NAME=from_env_file")
    os.chdir(tmp_path)
    from confzilla.config import Config
    cfg = Config()
    assert cfg.NAME == "from_env_file"

def test_type_casting_from_env(tmp_path):
    create_config_file(tmp_path, "config.json", '{"IS_DEBUG": false, "PORT": 8080, "RATIO": 0.5}')
    os.environ["IS_DEBUG"] = "true"
    os.environ["PORT"] = "9000"
    os.environ["RATIO"] = "0.9"
    os.chdir(tmp_path)
    from confzilla.config import Config
    cfg = Config()
    assert cfg.IS_DEBUG is True
    assert cfg.PORT == 9000
    assert cfg.RATIO == 0.9

def test_nested_dict_access(tmp_path):
    create_config_file(tmp_path, "config.json", '{"database": {"host": "localhost", "port": 5432}}')
    os.chdir(tmp_path)
    from confzilla.config import Config
    cfg = Config()
    assert cfg.database.host == "localhost"
    assert cfg.database.port == 5432
    assert cfg["database"]["port"] == 5432
