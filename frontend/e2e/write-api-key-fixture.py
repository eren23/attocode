"""Write synthetic browser fixtures with the backend response models."""

import json
from pathlib import Path

from attocode_intel.api.routes.api_keys import KeyListResponse, KeyResponse

metadata = {
    "id": "00000000-0000-4000-8000-000000000042",
    "name": "browser fixture",
    "key_prefix": "aci_fixture_",
    "scopes": ["intelligence:read"],
    "created_at": "2026-01-01T00:00:00+00:00",
    "expires_at": None,
}
created = KeyResponse(**metadata, plaintext_key="aci_fixture_not_a_real_credential")
listed = KeyListResponse(keys=[KeyResponse(**metadata)], total=1)
assert listed.keys[0].plaintext_key is None
target = Path(__file__).parent / ".fixtures" / "api-keys.json"
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(json.dumps({
    "created": created.model_dump(mode="json"),
    "listed": listed.model_dump(mode="json"),
}, indent=2) + "\n")
