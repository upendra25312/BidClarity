import argparse
import hashlib
import json

from jsonschema import validate

from bidclarity.api.routes.private import router as private_router
from bidclarity.core.settings import ROOT
from bidclarity.integrations.fixtures import rules
from bidclarity.main import app


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--rules", action="store_true")
    args = parser.parse_args()
    if args.rules:
        schema = json.loads((ROOT / "contracts/schemas/rule-pack.schema.json").read_text())
        pack = rules()
        validate(pack, schema)
        ids = [rule["id"] for rule in pack["rules"]]
        assert len(ids) == len(set(ids)), "Duplicate rule IDs"
        manifest = json.loads((ROOT / "fixtures/synthetic/harbor/manifest.json").read_text())
        for filename, expected in manifest["sha256"].items():
            data = (ROOT / "fixtures/synthetic/harbor" / filename).read_bytes()
            assert hashlib.sha256(data).hexdigest() == expected, f"Fixture drift: {filename}"
        print(f"Validated {len(ids)} fixture rules and {len(manifest['sha256'])} fixture hashes")
    else:
        # Document both deployment modes without exposing private routes in fixture runtime.
        app.include_router(private_router)
        (ROOT / "contracts/openapi.json").write_text(
            json.dumps(app.openapi(), indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        print("Generated canonical OpenAPI")


if __name__ == "__main__":
    main()
