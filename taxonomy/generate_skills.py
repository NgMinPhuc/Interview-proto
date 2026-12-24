#!/usr/bin/env python3
"""Generate taxonomy/skills.yaml deterministically from docs/data/taxonomy/ and kb/INDEX.tsv.

skills.yaml has since been extended by hand, so running this again drops those skills.
Write to another file with --output and merge.

Python 3.11 stdlib-only. Re-running with the same inputs produces byte-identical output.

Usage:
    python3 taxonomy/generate_skills.py
    python3 taxonomy/generate_skills.py --taxonomy-dir ../docs/data/taxonomy --output taxonomy/skills.yaml
"""

from __future__ import annotations

import argparse
import csv
import re
from collections import defaultdict
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_TAXONOMY_DIR = SCRIPT_DIR.parent.parent / "docs" / "data" / "taxonomy"
DEFAULT_OUTPUT = SCRIPT_DIR / "skills.yaml"

# Explicit Stack Overflow canonical tag overrides where the skill slug differs from the SO tag
# and is not already mapped in b_candidates_100plus.tsv or tag_synonyms.tsv.
# Mirrors docs/data/scripts/promotion_order.py (SO_TAG) plus conceptual/product topics.
EXTRA_SO_TAG: dict[str, str] = {
    "dotnet-maui": "maui",
    "dsa": "algorithm",
    "hf-transformers": "huggingface-transformers",
    "http-rest": "rest",
    "polars": "python-polars",
    "system-design": "system-design",
    "terraform-iac": "terraform",
    "web-security": "web-security",
}

# Human-readable display names for canonical slugs that are not simple Title Case.
DISPLAY_NAMES: dict[str, str] = {
    "airflow": "Apache Airflow",
    "alpinejs": "Alpine.js",
    "apache-httpd": "Apache HTTP Server",
    "aws": "AWS",
    "azure-devops": "Azure DevOps",
    "backbone": "Backbone.js",
    "beam": "Apache Beam",
    "cmake": "CMake",
    "cobol": "COBOL",
    "codeigniter": "CodeIgniter",
    "couchdb": "CouchDB",
    "csharp": "C#",
    "css": "CSS",
    "cuda": "CUDA",
    "d3": "D3.js",
    "dbt": "dbt",
    "deep-learning": "Deep Learning",
    "design-patterns": "Design Patterns",
    "dotnet": ".NET",
    "dotnet-maui": ".NET MAUI",
    "dsa": "Data Structures & Algorithms",
    "duckdb": "DuckDB",
    "ember": "Ember.js",
    "entity-framework": "Entity Framework",
    "eslint": "ESLint",
    "fastapi": "FastAPI",
    "ffmpeg": "FFmpeg",
    "flink": "Apache Flink",
    "fsharp": "F#",
    "ggplot2": "ggplot2",
    "github-actions": "GitHub Actions",
    "graphql": "GraphQL",
    "grpc": "gRPC",
    "hadoop": "Apache Hadoop",
    "hf-transformers": "Hugging Face Transformers",
    "hive": "Apache Hive",
    "html": "HTML",
    "http-rest": "HTTP / REST",
    "influxdb": "InfluxDB",
    "jakarta-ee": "Jakarta EE",
    "javafx": "JavaFX",
    "javascript": "JavaScript",
    "jdbc": "JDBC",
    "jmeter": "Apache JMeter",
    "jquery": "jQuery",
    "json": "JSON",
    "junit": "JUnit",
    "kafka": "Apache Kafka",
    "knockout": "Knockout.js",
    "langchain": "LangChain",
    "llvm": "LLVM",
    "machine-learning": "Machine Learning",
    "material-ui": "Material UI",
    "minio": "MinIO",
    "mlflow": "MLflow",
    "mpi": "MPI",
    "mqtt": "MQTT",
    "neo4j": "Neo4j",
    "nestjs": "NestJS",
    "nextjs": "Next.js",
    "nginx": "NGINX",
    "nlp": "NLP",
    "nodejs": "Node.js",
    "npm": "npm",
    "numpy": "NumPy",
    "nuxt": "Nuxt.js",
    "oauth": "OAuth",
    "ocaml": "OCaml",
    "onnx": "ONNX",
    "oop": "Object-Oriented Programming",
    "openai-api": "OpenAI API",
    "openapi": "OpenAPI",
    "opencv": "OpenCV",
    "opengl": "OpenGL",
    "openmp": "OpenMP",
    "opentelemetry": "OpenTelemetry",
    "php": "PHP",
    "postgresql": "PostgreSQL",
    "powerbi": "Power BI",
    "powershell": "PowerShell",
    "pytest": "pytest",
    "pytorch": "PyTorch",
    "r-lang": "R",
    "rabbitmq": "RabbitMQ",
    "react-native": "React Native",
    "react-router": "React Router",
    "redux-toolkit": "Redux Toolkit",
    "ruby-on-rails": "Ruby on Rails",
    "rxjs": "RxJS",
    "scikit-learn": "scikit-learn",
    "scipy": "SciPy",
    "spark": "Apache Spark",
    "spring-webflux": "Spring WebFlux",
    "sql": "SQL",
    "sql-server": "SQL Server",
    "sqlalchemy": "SQLAlchemy",
    "svg": "SVG",
    "system-design": "System Design",
    "tensorflow": "TensorFlow",
    "terraform-aws": "Terraform (AWS)",
    "terraform-iac": "Terraform / IaC",
    "threejs": "Three.js",
    "typescript": "TypeScript",
    "unit-testing": "Unit Testing",
    "vb-net": "VB.NET",
    "vertx": "Vert.x",
    "vue": "Vue.js",
    "web-security": "Web Security",
    "webassembly": "WebAssembly",
    "webrtc": "WebRTC",
    "websocket": "WebSocket",
    "wordpress": "WordPress",
    "wpf": "WPF",
    "xgboost": "XGBoost",
    "xml": "XML",
}

# Category fallback for skills not present in b_ranking.tsv (b_ranking.tsv takes precedence).
CATEGORY_FALLBACK: dict[str, str] = {
    "airflow": "data",
    "akka": "web",
    "alpinejs": "web",
    "android": "mobile",
    "apache-httpd": "devops",
    "arduino": "systems",
    "authentication": "security",
    "axios": "web",
    "azure-devops": "devops",
    "babel": "tooling",
    "backbone": "web",
    "beam": "data",
    "boost": "systems",
    "bootstrap": "web",
    "caching": "fundamentals",
    "celery": "devops",
    "clojure": "language",
    "cmake": "systems",
    "cobol": "language",
    "codeigniter": "web",
    "concurrency": "fundamentals",
    "cordova": "mobile",
    "couchdb": "database",
    "css": "web",
    "cuda": "systems",
    "cypress": "testing",
    "d3": "web",
    "dask": "data",
    "dbt": "data",
    "deep-learning": "ml",
    "design-patterns": "fundamentals",
    "dotnet-maui": "mobile",
    "dsa": "fundamentals",
    "electron": "desktop",
    "ember": "web",
    "entity-framework": "database",
    "envoy": "devops",
    "erlang": "language",
    "eslint": "tooling",
    "ethereum": "blockchain",
    "ffmpeg": "systems",
    "flink": "data",
    "fortran": "language",
    "fsharp": "language",
    "gatsby": "web",
    "ggplot2": "data",
    "github-actions": "devops",
    "gradle": "tooling",
    "grafana": "devops",
    "graphql": "web",
    "groovy": "language",
    "grpc": "web",
    "hadoop": "data",
    "haskell": "language",
    "hibernate": "database",
    "hive": "data",
    "html": "web",
    "http-rest": "web",
    "influxdb": "database",
    "ionic": "mobile",
    "istio": "devops",
    "jakarta-ee": "web",
    "javafx": "desktop",
    "jdbc": "database",
    "jenkins": "devops",
    "jest": "testing",
    "jmeter": "testing",
    "json": "fundamentals",
    "julia": "language",
    "junit": "testing",
    "jupyter": "data",
    "knockout": "web",
    "langchain": "ml",
    "llvm": "systems",
    "lodash": "web",
    "logstash": "devops",
    "lua": "language",
    "machine-learning": "ml",
    "material-ui": "web",
    "matplotlib": "data",
    "maven": "tooling",
    "memcached": "database",
    "micronaut": "web",
    "minio": "cloud",
    "mocha": "testing",
    "mockito": "testing",
    "mpi": "systems",
    "mqtt": "systems",
    "neo4j": "database",
    "networking": "fundamentals",
    "nginx": "devops",
    "nlp": "ml",
    "npm": "tooling",
    "nuxt": "web",
    "oauth": "security",
    "ocaml": "language",
    "onnx": "ml",
    "oop": "fundamentals",
    "openai-api": "ml",
    "openapi": "web",
    "opencv": "ml",
    "opengl": "systems",
    "openmp": "systems",
    "opentelemetry": "devops",
    "playwright": "testing",
    "polars": "data",
    "powerbi": "data",
    "powershell": "language",
    "prettier": "tooling",
    "pytest": "testing",
    "quarkus": "web",
    "r-lang": "language",
    "ray": "ml",
    "react-router": "web",
    "redux-toolkit": "web",
    "regex": "fundamentals",
    "rxjs": "web",
    "sass": "web",
    "scipy": "data",
    "selenium": "testing",
    "solidity": "blockchain",
    "spring-webflux": "web",
    "sqlalchemy": "database",
    "storybook": "tooling",
    "svg": "web",
    "symfony": "web",
    "system-design": "fundamentals",
    "terraform-aws": "devops",
    "threejs": "web",
    "tkinter": "desktop",
    "tomcat": "devops",
    "traefik": "devops",
    "trino": "data",
    "unit-testing": "testing",
    "vb-net": "language",
    "vertx": "web",
    "vim": "tooling",
    "web-security": "security",
    "webassembly": "systems",
    "webrtc": "web",
    "websocket": "web",
    "wireshark": "systems",
    "wordpress": "web",
    "wpf": "desktop",
    "xgboost": "ml",
    "xml": "fundamentals",
}

# YAML 1.1/1.2 reserved scalar words and numeric patterns that must be quoted as strings.
_YAML_RESERVED = {
    "true", "false", "yes", "no", "on", "off", "null", "~", "y", "n",
}
_YAML_SAFE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/ -]*$")
_YAML_NUM_RE = re.compile(r"^[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?$")


def yaml_scalar(value: str | int | float | bool | None) -> str:
    """Format a scalar value as safe YAML."""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return f"{value:g}"
    s = str(value)
    if (
        not s
        or s.lower() in _YAML_RESERVED
        or _YAML_NUM_RE.match(s)
        or s != s.strip()
        or not _YAML_SAFE_RE.match(s)
        or ": " in s
        or " #" in s
    ):
        escaped = s.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped}"'
    return s


def display_name_for(slug: str) -> str:
    """Return a clean human-readable display name for a skill slug."""
    if slug in DISPLAY_NAMES:
        return DISPLAY_NAMES[slug]
    return " ".join(part.capitalize() for part in slug.split("-"))


def load_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def build_skills(taxonomy_dir: Path, index_path: Path) -> tuple[list[dict], dict[str, str]]:
    """Build the sorted list of 208 Group B skills and provenance metadata."""
    index_rows = load_tsv(index_path)
    b_topics = sorted({r["topic"] for r in index_rows if r["role"] == "B"})

    b_ranking = {r["tech"]: r for r in load_tsv(taxonomy_dir / "b_ranking.tsv")}
    b_candidates = {
        r["topic"]: r for r in load_tsv(taxonomy_dir / "b_candidates_100plus.tsv")
    }
    so_tags = {
        r["name"]: int(r["count"])
        for r in load_tsv(taxonomy_dir / "stackoverflow" / "tags_full_dump_2024-04.tsv")
    }
    synonyms = load_tsv(taxonomy_dir / "stackoverflow" / "tag_synonyms.tsv")
    provenance = {r["id"]: r for r in load_tsv(taxonomy_dir / "_provenance.tsv")}

    from_to: dict[str, str] = {}
    to_froms: dict[str, list[str]] = defaultdict(list)
    for row in synonyms:
        src = row["from_tag"].strip()
        dst = row["to_tag"].strip()
        if src and dst:
            from_to[src] = dst
            to_froms[dst].append(src)

    b_topic_set = set(b_topics)
    skills: list[dict] = []

    for slug in b_topics:
        rank_row = b_ranking.get(slug)
        cand_row = b_candidates.get(slug)

        # Determine canonical Stack Overflow tag for this skill.
        if slug in EXTRA_SO_TAG:
            primary_so_tag = EXTRA_SO_TAG[slug]
        elif cand_row and cand_row.get("so_tag"):
            primary_so_tag = cand_row["so_tag"]
        elif slug in so_tags:
            primary_so_tag = slug
        elif slug in from_to:
            primary_so_tag = from_to[slug]
        else:
            primary_so_tag = ""

        # Collect deduplicated aliases from Stack Overflow synonyms and canonical SO tag.
        alias_set: set[str] = set()
        if primary_so_tag and primary_so_tag != slug:
            alias_set.add(primary_so_tag)
        if primary_so_tag:
            for syn in to_froms.get(primary_so_tag, ()):
                alias_set.add(syn)
        for syn in to_froms.get(slug, ()):
            alias_set.add(syn)
        # Also include direct synonym target if the slug itself is a synonym source
        # (skip overly generic mapping web-security -> security).
        if slug in from_to and slug != "web-security":
            alias_set.add(from_to[slug])

        # Never include the canonical slug itself or another canonical Group B slug as an alias.
        alias_set.discard(slug)
        alias_set -= b_topic_set

        category = (
            rank_row["category"]
            if rank_row and rank_row.get("category")
            else CATEGORY_FALLBACK.get(slug, "other")
        )
        so_tag_count = so_tags.get(primary_so_tag, 0) if primary_so_tag else 0

        entry: dict = {
            "id": slug,
            "name": display_name_for(slug),
            "category": category,
            "tier": "B",
        }
        if rank_row:
            entry["rank"] = int(rank_row["rank"])
            entry["score"] = float(rank_row["score"])
        if primary_so_tag and so_tag_count > 0:
            entry["so_tag"] = primary_so_tag
            entry["so_tag_count"] = so_tag_count
        entry["aliases"] = sorted(alias_set)
        skills.append(entry)

    # Extract key provenance revisions for metadata.
    prov_meta = {
        "so_synonyms_revision": provenance.get("so-tag_synonyms", {}).get(
            "revision", "snapshot 2026-11-29"
        ),
        "so_synonyms_sha256": provenance.get("so-tag_synonyms", {}).get(
            "source_sha256", ""
        ),
        "so_dump_revision": provenance.get("so-tags-dump", {}).get(
            "revision", "Tags.xml dated 2024-04-07"
        ),
        "so_dump_sha256": provenance.get("so-tags-dump", {}).get(
            "source_sha256", ""
        ),
        "so_survey_revision": provenance.get("so-survey-2025", {}).get(
            "revision", "9dd5c163b7ec09ce5503f711c37a99dbd80ff3c7"
        ),
    }
    return skills, prov_meta


def render_yaml(skills: list[dict], prov_meta: dict[str, str]) -> str:
    """Emit deterministic, human-readable YAML using stdlib only."""
    total_aliases = sum(len(s["aliases"]) for s in skills)
    lines: list[str] = [
        "# Canonical skill taxonomy seed for AI-service and CV-service (ADR-0002).",
        "#",
        "# DO NOT EDIT MANUALLY. Regenerate via:",
        "#   python3 taxonomy/generate_skills.py",
        "#",
        "# Sources & Licenses:",
        "#   - Stack Overflow Tags & Tag Synonyms: CC-BY-SA-4.0 (Attribution: Stack Overflow contributors)",
        "#     https://stackoverflow.com/help/licensing",
        "#   - Stack Overflow Developer Survey 2016-2025 (aggregated ranking): ODbL-1.0 (cell contents DbCL)",
        "#     https://github.com/StackExchange/Survey",
        "#   - Djinni Recruitment Dataset (JD share in b_ranking.tsv): MIT (Drushchak & Romanyshyn, UNLP 2024)",
        "#     https://huggingface.co/datasets/lang-uk/recruitment-dataset-job-descriptions-english",
        "#",
        "# Notice: Derived fields from CC-BY-SA-4.0 and ODbL-1.0 sources require attribution and share-alike.",
        "",
        "schema_version: 1",
        f"count: {len(skills)}",
        f"alias_count: {total_aliases}",
        'generated_from: "taxonomy/generate_skills.py"',
        "sources:",
        "  - id: kb-index-group-b",
        '    path: "docs/data/kb/INDEX.tsv"',
        '    role: "Canonical list of 208 Group B interviewable skills"',
        "  - id: b-ranking",
        '    path: "docs/data/taxonomy/b_ranking.tsv"',
        '    role: "SO Developer Survey 2016-2025 x Djinni JD ranking (rank, category, score)"',
        f"    revision: {yaml_scalar(prov_meta['so_survey_revision'])}",
        '    license: "ODbL-1.0 AND MIT"',
        '    attribution: "Stack Exchange Survey (ODbL-1.0); Djinni Recruitment Dataset (MIT)"',
        "  - id: so-tag-synonyms",
        '    path: "docs/data/taxonomy/stackoverflow/tag_synonyms.tsv"',
        '    url: "https://api.stackexchange.com/2.3/tags/synonyms?site=stackoverflow"',
        f"    revision: {yaml_scalar(prov_meta['so_synonyms_revision'])}",
        f"    source_sha256: {yaml_scalar(prov_meta['so_synonyms_sha256'])}",
        '    license: "CC-BY-SA-4.0"',
        '    license_url: "https://stackoverflow.com/help/licensing"',
        '    attribution: "Stack Overflow contributors"',
        "  - id: so-tags-dump",
        '    path: "docs/data/taxonomy/stackoverflow/tags_full_dump_2024-04.tsv"',
        '    url: "https://archive.org/download/stackexchange/stackoverflow.com-Tags.7z"',
        f"    revision: {yaml_scalar(prov_meta['so_dump_revision'])}",
        f"    source_sha256: {yaml_scalar(prov_meta['so_dump_sha256'])}",
        '    license: "CC-BY-SA-4.0"',
        '    license_url: "https://archive.org/download/stackexchange/license.txt"',
        '    attribution: "Stack Overflow contributors"',
        "  - id: b-candidates-100plus",
        '    path: "docs/data/taxonomy/b_candidates_100plus.tsv"',
        '    role: "Stack Overflow tag mapping for Group B skills promoted beyond b_ranking.tsv"',
        '    license: "CC-BY-SA-4.0"',
        "licenses:",
        '  - "CC-BY-SA-4.0"',
        '  - "ODbL-1.0"',
        '  - "MIT"',
        "skills:",
    ]

    for s in skills:
        lines.append(f"  - id: {yaml_scalar(s['id'])}")
        lines.append(f"    name: {yaml_scalar(s['name'])}")
        lines.append(f"    category: {yaml_scalar(s['category'])}")
        lines.append(f"    tier: {yaml_scalar(s['tier'])}")
        if "rank" in s:
            lines.append(f"    rank: {yaml_scalar(s['rank'])}")
            lines.append(f"    score: {yaml_scalar(s['score'])}")
        if "so_tag" in s:
            lines.append(f"    so_tag: {yaml_scalar(s['so_tag'])}")
            lines.append(f"    so_tag_count: {yaml_scalar(s['so_tag_count'])}")
        if s["aliases"]:
            lines.append("    aliases:")
            for alias in s["aliases"]:
                lines.append(f"      - {yaml_scalar(alias)}")
        else:
            lines.append("    aliases: []")

    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate taxonomy/skills.yaml from docs/data/taxonomy/."
    )
    parser.add_argument(
        "--taxonomy-dir",
        type=Path,
        default=DEFAULT_TAXONOMY_DIR,
        help=f"Path to docs/data/taxonomy/ (default: {DEFAULT_TAXONOMY_DIR})",
    )
    parser.add_argument(
        "--index",
        type=Path,
        default=None,
        help="Path to docs/data/kb/INDEX.tsv (default: <taxonomy-dir>/../kb/INDEX.tsv)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help=f"Output YAML path (default: {DEFAULT_OUTPUT})",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    taxonomy_dir = args.taxonomy_dir.resolve()
    index_path = (
        args.index.resolve()
        if args.index is not None
        else (taxonomy_dir.parent / "kb" / "INDEX.tsv").resolve()
    )
    output_path = args.output.resolve()

    skills, prov_meta = build_skills(taxonomy_dir, index_path)
    yaml_text = render_yaml(skills, prov_meta)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(yaml_text, encoding="utf-8")

    total_aliases = sum(len(s["aliases"]) for s in skills)
    with_aliases = sum(1 for s in skills if s["aliases"])
    print(
        f"Wrote {output_path}: {len(skills)} skills, "
        f"{total_aliases} aliases across {with_aliases} skills."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
