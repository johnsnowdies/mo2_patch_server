# Anomaly Patch Distribution Server

A professional Python HTTP server for distributing patch files to Anomaly S.T.A.L.K.E.R. clients. Built with modern Python practices and following PEP 8 standards.

## API Endpoints

### GET `/`
Returns a list of all available patch files with download URLs.

**Response:**
```
http://localhost:3000/patch/patch-0.1.0.zip
http://localhost:3000/patch/patch-0.2.1.zip
http://localhost:3000/patch/patch-0.2.2.zip
```

### GET `/patch/{filename}`
Downloads a specific patch file.

**Parameters:**
- `filename`: Name of the patch file to download

**Response:**
- `200 OK`: File content with appropriate MIME type
- `404 Not Found`: File doesn't exist
- `400 Bad Request`: Invalid filename or security violation

## Quick Start

### Requirements
- Python 3.8+ (uses modern type hints and pathlib)

### Installation & Usage

1. **Clone or download the project**
2. **Place your patch files in the `patches` directory**
3. **Start the server:**

```bash
python3 server.py
```

## Configuration

Configuration is handled through the `ServerConfig` dataclass in `server.py`:

```python
@dataclass(frozen=True)
class ServerConfig:
    host: str = "localhost"          # Server hostname
    port: int = 3000                 # Server port
    patches_dir_name: str = "patches" # Directory name for patches
```