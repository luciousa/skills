"""Closed native application fixture; no caller-selectable code or arguments."""
from .jsoncodec import digest_bytes
COMMAND = "synthetic.application"
PATH = "fixture_app.py"
ORIGINAL = b"def total(unit_cents, quantity):\n    return unit_cents + quantity\n"
CORRECTED = b"def total(unit_cents, quantity):\n    return unit_cents * quantity\n"
SOURCES = {"defective": ORIGINAL, "corrected": CORRECTED}
DIGESTS = {name: digest_bytes(raw) for name, raw in SOURCES.items()}
LIMITATIONS = ["closed-synthetic-application-only", "known-source-native-test", "no-general-application-verification",
               "not-criterion-evidence", "raw-output-not-retained"]
