"""Read-only directory quality checks. Live HTTP checks run only when requested."""
import argparse
import json
import re
import sys
import unicodedata
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
KINDS = {"misa", "confesion", "adoracion", "apertura", "capilla"}


def normalize(value):
    text = unicodedata.normalize("NFKD", str(value).casefold())
    return " ".join(re.findall(r"[a-z0-9]+", text))


def parse_date(value):
    try:
        return date.fromisoformat(value) if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value) else None
    except (TypeError, ValueError):
        return None


def validate(records, today, max_age=180):
    errors, review, links = [], [], set()
    ids, names = set(), set()

    def check_url(value, label):
        try:
            parsed = urlsplit(value)
            if parsed.scheme in {"http", "https"} and parsed.hostname and not parsed.username and not parsed.password:
                links.add(value)
                return
        except (ValueError, TypeError):
            pass
        errors.append(f"{label}: URL inválida")

    if not isinstance(records, list) or not records:
        return ["El directorio debe ser una lista con registros"], [], set()
    for index, row in enumerate(records):
        if not isinstance(row, dict):
            errors.append(f"Fila {index}: objeto requerido")
            continue
        name = row.get("name") or f"Fila {index}"
        identifier = str(row.get("id", ""))
        key = tuple(normalize(part) for part in (row.get("department", ""), row.get("district") or row.get("city", ""), row.get("name", "")))
        if not identifier or identifier in ids or not all(key) or key in names:
            errors.append(f"{name}: identidad incompleta o duplicada ({identifier})")
        ids.add(identifier)
        names.add(key)
        for field, value in row.items():
            if (field.endswith("_url") or field == "website") and value:
                check_url(value, f"{name}/{field}")
        for social in row.get("social_urls", []):
            check_url(social, f"{name}/red social")
        services = row.get("services", [])
        if not isinstance(services, list):
            errors.append(f"{name}: services debe ser una lista")
            continue
        if not services:
            review.append(f"{name}: sin servicios documentados")
        for service in services:
            if not isinstance(service, dict):
                errors.append(f"{name}: servicio inválido")
                continue
            kind = service.get("kind")
            label = f"{name}/{kind}"
            if kind not in KINDS or not str(service.get("description") or "").strip():
                errors.append(f"{label}: tipo o descripción inválidos")
            check_url(service.get("source_url"), label)
            checked = parse_date(service.get("verified_at"))
            if not checked or checked > today:
                errors.append(f"{label}: fecha de verificación inválida")
            elif (today - checked).days >= max_age:
                review.append(f"{label}: requiere nueva verificación ({checked})")
            if service.get("valid_from") and service.get("valid_until") and str(service["valid_from"]) > str(service["valid_until"]):
                errors.append(f"{label}: intervalo invertido")
            times = service.get("times", [])
            if not isinstance(times, list) or not all(isinstance(t, str) and re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", t) for t in times):
                errors.append(f"{label}: horas inválidas")
            if service.get("corroborating_url"):
                check_url(service["corroborating_url"], label)
            for field in ("published_at", "valid_from", "valid_until"):
                if service.get(field) is None:
                    continue
                parsed = parse_date(service[field])
                if not parsed or (field == "published_at" and checked and parsed > checked):
                    errors.append(f"{label}: {field} inválido")
                elif field == "valid_until" and parsed < today:
                    review.append(f"{label}: vigencia finalizada ({parsed})")
    return errors, review, links


def probe(url):
    request = Request(url, headers={"User-Agent": "Peregrino-DirectoryQuality/1.0"})
    try:
        with urlopen(request, timeout=12) as response:
            return None if response.status < 400 else f"HTTP {response.status}: {url}"
    except HTTPError as exc:
        state = "enlace roto" if exc.code in (404, 410) else "revisión manual"
        return f"{state}, HTTP {exc.code}: {url}"
    except (OSError, ValueError) as exc:
        return f"revisión manual, {type(exc).__name__}: {url}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--links", action="store_true")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    canonical = (ROOT / "backend/app/churches.json").read_bytes()
    fallback = (ROOT / "frontend/public/churches.json").read_bytes()
    records = json.loads(canonical)
    today = datetime.now(ZoneInfo("America/El_Salvador")).date()
    errors, review, urls = validate(records, today)
    if canonical != fallback:
        errors.append("La copia de respaldo difiere del directorio canónico")
    findings = []
    if args.links:
        with ThreadPoolExecutor(max_workers=5) as pool:
            findings = [result for result in pool.map(probe, sorted(urls)) if result]
    counts = Counter(r.get("department") for r in records if isinstance(r, dict))
    report = dict(date=str(today), churches_by_department=counts, errors=errors,
                  needs_review=review, links_checked=len(urls) if args.links else 0, link_findings=findings)
    output = json.dumps(report, indent=2, ensure_ascii=False)
    if args.report:
        args.report.write_text(output + "\n", encoding="utf-8")
    print(output)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
