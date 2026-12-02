"""Test settings. Every value can be overridden with an environment variable."""

import os
from pathlib import Path

ROOT = Path(__file__).parent

APPIUM_URL = os.getenv("APPIUM_URL", "http://127.0.0.1:4723")

# Sauce Labs "My Demo App" (Android), downloaded by scripts/download_app.sh
APP_VERSION = os.getenv("APP_VERSION", "2.3.0")
APP_PATH = os.getenv("APP_PATH", str(ROOT / "apps" / "my-demo-app.apk"))
APP_PACKAGE = "com.saucelabs.mydemoapp.android"
APP_WAIT_ACTIVITY = "com.saucelabs.mydemoapp.android.view.activities.*"

DEVICE_NAME = os.getenv("DEVICE_NAME", "Android Emulator")
PLATFORM_VERSION = os.getenv("PLATFORM_VERSION")  # None = any connected device

# Demo accounts shown on the app's login screen
USERNAME = os.getenv("APP_USERNAME", "bod@example.com")
PASSWORD = os.getenv("APP_PASSWORD", "10203040")
LOCKED_USERNAME = "alice@example.com"

TIMEOUT = float(os.getenv("TIMEOUT", "15"))
DELIVERY_FEE = 5.99  # flat DHL standard delivery added on the review screen
