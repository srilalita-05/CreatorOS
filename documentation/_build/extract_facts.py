"""Read-only fact extraction for CreatorOS documentation.

Imports the FastAPI app (without starting the server) and inspects SQLAlchemy
metadata plus the local SQLite schema. Writes facts.json in the build folder.
"""
import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BACKEND = ROOT / "backend"
sys.path.insert(0, str(BACKEND))

from app.main import app as fastapi_app  # noqa: E402
from app.models import Base  # noqa: E402
import app.models  # noqa: E402,F401  (register all models)

PUBLIC = {
    ("GET", "/api/v1/health"),
    ("POST", "/api/v1/auth/register"),
    ("POST", "/api/v1/auth/login"),
    ("GET", "/api/v1/demo/info"),
    ("POST", "/api/v1/demo/login"),
}

METHODS = ["get", "post", "put", "patch", "delete"]


def resolve_schema(schema):
    if not schema:
        return None
    if "$ref" in schema:
        return schema["$ref"].split("/")[-1]
    if "anyOf" in schema:
        parts = [resolve_schema(p) for p in schema["anyOf"]]
        return " | ".join(str(p) for p in parts if p)
    if schema.get("type") == "array":
        return "array[" + str(resolve_schema(schema.get("items"))) + "]"
    return schema.get("type", "object")


def main():
    openapi = fastapi_app.openapi()
    schemas = openapi.get("components", {}).get("schemas", {})
    routes = []
    for path, path_ops in openapi.get("paths", {}).items():
        if not path.startswith("/api/v1"):
            continue
        for method, op in path_ops.items():
            if method.lower() not in METHODS:
                continue
            params = []
            for p in op.get("parameters", []):
                params.append({
                    "name": p.get("name"),
                    "in": p.get("in"),
                    "required": p.get("required", False),
                    "type": resolve_schema(p.get("schema")),
                })
            body = None
            rb = op.get("requestBody")
            if rb:
                content = rb.get("content", {})
                for ctype, meta in content.items():
                    body = {"content_type": ctype, "schema": resolve_schema(meta.get("schema"))}
                    break
            responses = {}
            for code, meta in op.get("responses", {}).items():
                sch = None
                for ctype, cmeta in (meta.get("content", {}) or {}).items():
                    sch = resolve_schema(cmeta.get("schema"))
                    break
                responses[code] = sch or meta.get("description", "")
            routes.append({
                "method": method.upper(),
                "path": path,
                "name": op.get("summary") or op.get("operationId", ""),
                "tags": op.get("tags", []),
                "auth": "public" if (method.upper(), path) in PUBLIC else (
                    "demo only (is_demo)" if path == "/api/v1/demo/reset" else "JWT required"
                ),
                "params": params,
                "body": body,
                "responses": responses,
            })
    routes.sort(key=lambda r: (r["path"], r["method"]))

    tables = []
    for table in Base.metadata.sorted_tables:
        cols = []
        for col in table.columns:
            cols.append({
                "name": col.name,
                "type": str(col.type),
                "nullable": col.nullable,
                "primary_key": col.primary_key,
                "default": str(col.default.arg) if col.default is not None else None,
                "index": col.index,
                "unique": col.unique,
                "foreign_keys": [
                    {"target": fk.target_fullname, "ondelete": fk.ondelete}
                    for fk in col.foreign_keys
                ],
            })
        tables.append({
            "name": table.name,
            "columns": cols,
            "indexes": [{"name": i.name, "columns": [c.name for c in i.columns], "unique": i.unique} for i in table.indexes],
            "constraints": [type(c).__name__ for c in table.constraints],
        })

    db_path = BACKEND / "creatoros_local.db"
    db_tables = []
    if db_path.exists():
        con = sqlite3.connect(f"file:{db_path.as_posix()}?mode=ro", uri=True)
        db_tables = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
        con.close()

    facts = {
        "routes": routes,
        "schemas": schemas,
        "tables": tables,
        "local_sqlite_tables": db_tables,
    }
    out = Path(__file__).with_name("facts.json")
    out.write_text(json.dumps(facts, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    print(f"routes={len(routes)} tables={len(tables)} sqlite_tables={len(db_tables)}")
    for r in routes:
        print(f"{r['method']:6} {r['path']:48} {r['auth']:20} body={r['body']['schema'] if r['body'] else '-'}")


if __name__ == "__main__":
    main()
