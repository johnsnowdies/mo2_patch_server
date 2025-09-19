#!/usr/bin/env python3
"""
Anomaly Patch Distribution Server.

A simple HTTP server for distributing patch files to Anomaly clients.
Provides endpoints for listing available patches and downloading specific
patch files.
"""

import logging
import re
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import List, Union


@dataclass(frozen=True)
class ServerConfig:
    """Server configuration settings."""

    host: str = "localhost"
    port: int = 3000
    patches_dir_name: str = "patches"

    @property
    def base_url(self) -> str:
        """Generate base URL for patch downloads."""
        return f"http://{self.host}:{self.port}/patch"

    @property
    def patches_dir(self) -> Path:
        """Get patches directory path."""
        return Path(__file__).parent / self.patches_dir_name


# Global configuration instance
CONFIG = ServerConfig()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Ensure the patches directory exists
CONFIG.patches_dir.mkdir(exist_ok=True)


def _natural_sort_key(filename: str) -> List[Union[str, int]]:
    """Generate sorting key for natural filename sorting."""
    return [int(part) if part.isdigit() else part.lower()
            for part in re.split(r'([0-9]+)', filename)]


class AnomalyServer(BaseHTTPRequestHandler):
    """HTTP request handler for Anomaly patch distribution server."""

    def log_message(self, format: str, *args) -> None:
        """Override default log_message to use proper logging."""
        logger.info(format % args)

    def _send_response(self, status: int, content_type: str = 'text/plain',
                       body: bytes = b'') -> None:
        """Send HTTP response with proper headers."""
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Cache-Control', 'no-cache')
        self.end_headers()
        if body:
            self.wfile.write(body)

    def _handle_root_request(self) -> None:
        """Handle root path request - list all available patches."""
        try:
            patches_dir = CONFIG.patches_dir
            if not patches_dir.exists():
                self._send_response(500, body=b"Patches directory not found")
                return

            # Get and sort patch files naturally
            patch_files = [f.name for f in patches_dir.iterdir()
                           if f.is_file()]
            patch_files.sort(key=_natural_sort_key)

            # Format response with download URLs
            response_lines = [f"{CONFIG.base_url}/{filename}"
                              for filename in patch_files]
            response_body = '\n'.join(response_lines).encode('utf-8')

            self._send_response(200, body=response_body)
            logger.info("Served patch list with %d files", len(patch_files))

        except Exception as e:
            logger.error("Error serving patch list: %s", e)
            self._send_response(500, body=b"Internal server error")

    def _handle_patch_request(self, path_parts: List[str]) -> None:
        """Handle patch download request."""
        if len(path_parts) < 3:
            self._send_response(400, body=b"No patch filename specified")
            return

        filename = path_parts[2]
        if not filename:
            self._send_response(400, body=b"Invalid filename")
            return

        # Security: prevent directory traversal
        if '..' in filename or '/' in filename:
            self._send_response(400, body=b"Invalid filename")
            return

        patch_file_path = CONFIG.patches_dir / filename

        if not patch_file_path.exists() or not patch_file_path.is_file():
            self._send_response(404, body=b"Patch file not found")
            logger.warning("Requested patch file not found: %s", filename)
            return

        try:
            # Serve the patch file
            with patch_file_path.open('rb') as patch_file:
                file_content = patch_file.read()

            content_type = ('application/zip' if filename.endswith('.zip')
                            else 'application/octet-stream')

            self._send_response(200, content_type, file_content)
            logger.info("Served patch file: %s (%d bytes)",
                        filename, len(file_content))

        except Exception as e:
            logger.error("Error serving patch file %s: %s", filename, e)
            self._send_response(500, body=b"Error reading patch file")

    def do_GET(self) -> None:
        """Handle GET requests."""
        path_parts = self.path.split('/')

        if self.path == '/':
            self._handle_root_request()
        elif self.path.startswith('/patch'):
            self._handle_patch_request(path_parts)
        else:
            self._send_response(404, body=b"Not found")


def main() -> None:
    """Main function to start the Anomaly patch distribution server."""
    server = HTTPServer((CONFIG.host, CONFIG.port), AnomalyServer)

    logger.info("Starting Anomaly Patch Server at http://%s:%d",
                CONFIG.host, CONFIG.port)
    logger.info("Serving patches from: %s", CONFIG.patches_dir)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        logger.info("Shutting down server...")
    finally:
        server.server_close()
        logger.info("Server stopped")


if __name__ == "__main__":
    main()
