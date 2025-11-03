#!/usr/bin/env python3
"""
Development entrypoint for the consolidated tax deductions API.
"""
from __future__ import annotations

import logging
import os

from tax_tool import create_app


def _create_app():
    app = create_app()
    log_level = os.environ.get("TAX_TOOL_LOG_LEVEL", "INFO").upper()
    app.logger.setLevel(getattr(logging, log_level, logging.INFO))
    return app


app = _create_app()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.logger.info("Starting Tax Tool API on port %s", port)
    app.run(host="0.0.0.0", port=port, debug=debug)
