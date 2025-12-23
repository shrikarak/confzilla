# ConfZilla 🦎

A simple, convention-over-configuration library for Python. Stop wrestling with config files and let ConfZilla handle the chaos.

## Philosophy

The goal of ConfZilla is **"Convention over Configuration" for your configuration**. It is designed to "just work" for the majority of use cases without any setup.

It automatically discovers and merges configuration from various sources in a predictable order, so you can focus on your code.

## Features

- **Automatic Discovery**: Intelligently finds configuration files (`config.toml`, `config.yaml`, `config.json`, `.env`) in the current directory and parent directories.
- **Layered Merging**: Merges settings from files, `.env` files, and environment variables with a clear precedence order.
- **Simple Access**: Access your configuration settings using dictionary-style (`config['database']`) or attribute-style (`config.database`) access.
- **Automatic Type Casting**: Environment variables are automatically cast to the correct type (`bool`, `int`, `float`) based on values from your config files.
- **Lightweight**: Zero core dependencies. Support for YAML and TOML is provided via optional extras.

## Installation

```bash
pip install confzilla
```

To enable support for `yaml` or `toml` files, install the optional extras:

```bash
# For YAML support
pip install "confzilla[yaml]"

# For TOML support
pip install "confzilla[toml]"

# For both
pip install "confzilla[yaml,toml]"
```

## Usage

### Quick Start

Create a `config.json` in your project root:

```json
{
  "DEBUG": true,
  "DATABASE": {
    "HOST": "localhost",
    "PORT": 5432
  }
}
```

In your Python code:

```python
from confzilla import config

print(config.DEBUG)
# > True

print(config.database.HOST)
# > localhost

print(config['DATABASE']['PORT'])
# > 5432
```

### Configuration Loading

ConfZilla loads configuration from three sources in the following order of precedence (higher numbers override lower ones):

1.  **Config Files**: Looks for `config.json`, `config.yaml`, or `config.toml` in the current directory and traverses up. The first one found is loaded.
2.  **.env File**: Searches for a `.env` file in the current directory and up, and loads its key-value pairs.
3.  **Environment Variables**: The highest precedence. Any environment variable will override settings from files.

### Example with Overrides

1.  **`config.json`**:
    ```json
    {
      "GREETING": "Hello from JSON",
      "DATABASE_URL": "json_db_url"
    }
    ```

2.  **`.env` file**:
    ```
    DATABASE_URL=env_db_url
    ```

3.  **Environment Variable**:
    ```bash
    export GREETING="Hello from ENV"
    ```

**Resulting Config:**

```python
from confzilla import config

# GREETING is overridden by the environment variable
assert config.GREETING == "Hello from ENV"

# DATABASE_URL is overridden by the .env file
assert config.DATABASE_URL == "env_db_url"
```

### Automatic Type Casting

ConfZilla uses the types from your base config file (like `config.json`) to intelligently cast incoming string values from environment variables.

**`config.json`**:
```json
{
  "IS_PRODUCTION": false,
  "WORKER_COUNT": 4,
  "TIMEOUT_RATIO": 0.8
}
```

**Environment Variables**:
```bash
export IS_PRODUCTION=true
export WORKER_COUNT=16
export TIMEOUT_RATIO=0.95
```

**Result:**

```python
from confzilla import config

# The string "true" is cast to a boolean
assert config.IS_PRODUCTION is True

# The string "16" is cast to an integer
assert config.WORKER_COUNT == 16

# The string "0.95" is cast to a float
assert config.RATIO == 0.95
```

## License

This project is licensed under the MIT License.
