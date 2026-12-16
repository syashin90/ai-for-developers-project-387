#!/usr/bin/env python3
"""Collect a small health/quality report for the public calendar service.

Reads APP_URL, writes audit-report/summary.md and audit-report/health.json.
The workflow uploads audit-report/ as an artifact and passes it to the audit agent.
"""

import datetime
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

APP_URL = os.environ.get("APP_URL", "").rstrip("/")
if not APP_URL:
    print("APP_URL is not set; configure the repository variable APP_URL", file=sys.stderr)
    sys.exit(1)

OUT_DIR = Path("audit-report")
OUT_DIR.mkdir(parents=True, exist_ok=True)

CHECKS = [
    ("/healthz", 200),
    ("/", 200),
    ("/book", 200),
    ("/events", 200),
    ("/admin", 200),
    ("/api/event-types", 200),
    ("/nonexistent", 404),
]


def fetch(path):
    url = f"{APP_URL}{path}"
    request = urllib.request.Request(url, headers={"User-Agent": "calendar-audit/1.0"})
    started = time.monotonic()
    status = 0
    headers = {}
    body = ""
    error = ""
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            status = response.status
            headers = {key.lower(): value for key, value in response.headers.items()}
            body = response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        status = exc.code
        headers = {key.lower(): value for key, value in exc.headers.items()}
        body = exc.read().decode("utf-8", "replace")
    except Exception as exc:  # noqa: BLE001 - report any network failure as data
        error = str(exc)
    elapsed_ms = round((time.monotonic() - started) * 1000, 1)
    return {
        "path": path,
        "url": url,
        "status": status,
        "elapsed_ms": elapsed_ms,
        "headers": headers,
        "body": body,
        "error": error,
    }


results = {path: fetch(path) for path, _ in CHECKS}
findings = []


def add_finding(finding_id, severity, title, evidence, recommendation):
    findings.append(
        {
            "id": finding_id,
            "severity": severity,
            "title": title,
            "evidence": evidence,
            "recommendation": recommendation,
        }
    )


for path, expected in CHECKS:
    result = results[path]
    if result["status"] != expected:
        detail = result["error"] or f"HTTP {result['status']} вместо {expected}"
        add_finding(
            f"http-{path.strip('/').replace('/', '-') or 'root'}",
            "high" if expected == 200 else "medium",
            f"Проверка {path} вернула неожиданный результат",
            f"{result['url']} → {detail}",
            "Проверить приложение и деплой; повторить аудит после исправления.",
        )

health = results["/healthz"]
try:
    health_body = json.loads(health["body"]) if health["body"] else {}
except json.JSONDecodeError:
    health_body = {}
if health["status"] != 200 or health_body.get("status") != "ok":
    add_finding(
        "healthz-not-ok",
        "high",
        "Health-check не подтверждает готовность сервиса",
        f"GET /healthz → HTTP {health['status']}, body: {health['body'][:200]!r}",
        "Проверить подключение к Postgres и ответ /healthz.",
    )

root_body = results["/"]["body"]
if results["/"]["status"] == 200:
    if "bg-violet-950" not in root_body:
        add_finding(
            "theme-regression",
            "medium",
            "На главной странице не найдена сиреневая тема",
            "В HTML / отсутствует класс bg-violet-950.",
            "Проверить шаблоны и собранный web/static/app.css по ADR 0005.",
        )
    if "bg-slate-950" in root_body:
        add_finding(
            "theme-regression-old-class",
            "medium",
            "На главной странице остался старый фон bg-slate-950",
            "В HTML / найден класс bg-slate-950.",
            "Заменить старую палитру на токены из ADR 0005.",
        )

try:
    event_types = json.loads(results["/api/event-types"]["body"])
except json.JSONDecodeError:
    event_types = None
if results["/api/event-types"]["status"] == 200 and not isinstance(event_types, list):
    add_finding(
        "event-types-shape",
        "medium",
        "GET /api/event-types вернул не массив",
        f"Тип ответа: {type(event_types).__name__}",
        "Проверить контракт API и обработку ошибок базы данных.",
    )

required_headers = [
    "x-content-type-options",
    "x-frame-options",
    "content-security-policy",
    "referrer-policy",
    "strict-transport-security",
]
root_headers = results["/"]["headers"]
missing_headers = [name for name in required_headers if not root_headers.get(name)]
if missing_headers:
    add_finding(
        "missing-security-headers",
        "medium",
        "Публичные ответы не содержат базовых security headers",
        "GET /: отсутствуют " + ", ".join(missing_headers),
        "Добавить HTTP middleware, выставляющий X-Content-Type-Options: nosniff, "
        "X-Frame-Options: DENY, Referrer-Policy: no-referrer, "
        "Content-Security-Policy и Strict-Transport-Security.",
    )

report = {
    "app_url": APP_URL,
    "collected_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "commit": os.environ.get("GITHUB_SHA", ""),
    "run_id": os.environ.get("GITHUB_RUN_ID", ""),
    "checks": [
        {
            "path": path,
            "status": results[path]["status"],
            "elapsed_ms": results[path]["elapsed_ms"],
            "error": results[path]["error"],
        }
        for path, _ in CHECKS
    ],
    "security_headers": {name: root_headers.get(name, "") for name in required_headers},
    "findings": findings,
}
(OUT_DIR / "health.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)

lines = [
    "# Аудит публичного сервиса",
    "",
    f"- URL: {APP_URL}",
    f"- Собрано (UTC): {report['collected_at']}",
    f"- Commit: `{report['commit'] or 'unknown'}`",
    f"- Run ID: `{report['run_id'] or 'unknown'}`",
    "",
    "## Проверки",
    "",
    "| Путь | Ожидали | Получили | Время, мс |",
    "|---|---:|---:|---:|",
]
for path, expected in CHECKS:
    result = results[path]
    status = result["status"] if not result["error"] else f"error: {result['error']}"
    lines.append(f"| `{path}` | {expected} | {status} | {result['elapsed_ms']} |")

lines.extend(["", "## Security headers на `/`", "", "| Заголовок | Значение |", "|---|---|"])
for name in required_headers:
    lines.append(f"| `{name}` | `{root_headers.get(name, '') or '—'}` |")

lines.extend(["", "## Находки", ""])
if findings:
    for finding in findings:
        lines.append(
            f"- **{finding['severity']} — `{finding['id']}`**: {finding['title']}"
        )
        lines.append(f"  - Доказательство: {finding['evidence']}")
        lines.append(f"  - Рекомендация: {finding['recommendation']}")
else:
    lines.append("Находок нет.")

(OUT_DIR / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
