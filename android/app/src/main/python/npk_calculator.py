import json
import re
from html.parser import HTMLParser
from urllib.parse import urlencode
from urllib.request import Request, urlopen


_NUMBER = r"([0-9]+(?:[.,][0-9]+)?)"
_NPK_PATTERN = re.compile(
    r"(?:^|[^0-9])" + _NUMBER + r"\s*[-/–—:]\s*" + _NUMBER +
    r"\s*[-/–—:]\s*" + _NUMBER,
    re.IGNORECASE,
)
_MICRO_PATTERNS = {
    "b": r"(?:BORON|[ (]B[ )])[^0-9]{0,25}" + _NUMBER,
    "cu": r"(?:COPPER|[ (]CU[ )])[^0-9]{0,25}" + _NUMBER,
    "fe": r"(?:IRON|[ (]FE[ )])[^0-9]{0,25}" + _NUMBER,
    "mn": r"(?:MANGANESE|[ (]MN[ )])[^0-9]{0,25}" + _NUMBER,
    "mo": r"(?:MOLYBDENUM|[ (]MO[ )])[^0-9]{0,25}" + _NUMBER,
    "zn": r"(?:ZINC|[ (]ZN[ )])[^0-9]{0,25}" + _NUMBER,
}
_MICRO_NAMES = {
    "b": "BORON|[ (]B[ )]",
    "cu": "COPPER|[ (]CU[ )]",
    "fe": "IRON|[ (]FE[ )]",
    "mn": "MANGANESE|[ (]MN[ )]",
    "mo": "MOLYBDENUM|[ (]MO[ )]",
    "zn": "ZINC|[ (]ZN[ )]",
}


def _number(value, default=0.0):
    if value is None or value == "":
        return default
    try:
        result = float(str(value).replace(",", "."))
    except (TypeError, ValueError):
        return default
    return result if result == result and abs(result) != float("inf") else default


def _bounded(value):
    return min(100.0, max(0.0, _number(value)))


def _clean(value):
    return round(value, 10)


def parse_label(text):
    source = str(text or "").upper()
    match = _NPK_PATTERN.search(source)
    if not match:
        return {"status": "missing"}

    values = [_number(item, -1) for item in match.groups()]
    if any(value < 0 or value > 100 for value in values):
        return {"status": "invalid"}

    micros = {}
    trace_found = bool(re.search(r"TRACE ELEMENTS|MICRONUTRIENTS[^0-9]{0,100}TRACE|СЛЕДЫ|СЛЕДОВ", source))
    for key, pattern in _MICRO_PATTERNS.items():
        found = re.search(pattern, source)
        if found:
            micros[key] = _number(found.group(1))
        else:
            trace = re.search(
                r"(?:" + _MICRO_NAMES[key] + r")[^0-9]{0,80}(?:TRACE|TRACES|СЛЕД)",
                source,
            )
            micros[key] = "trace" if trace or trace_found else 0
            trace_found = trace_found or trace is not None

    return {
        "status": "ok",
        "n": values[0],
        "p": values[1],
        "k": values[2],
        "micros": micros,
        "traceFound": trace_found,
    }


def calculate(data):
    percentages = {
        "n": _bounded(data.get("n")),
        "p": _bounded(data.get("p")),
        "k": _bounded(data.get("k")),
    }
    raw_micros = data.get("micros") or {}
    micros = {key: _bounded(raw_micros.get(key)) for key in _MICRO_PATTERNS}
    dose = max(0.0, _number(data.get("dose")))
    volume = max(0.0, _number(data.get("volume")))
    ppm = {key: dose * value * 10 for key, value in percentages.items()}
    ppm_micro = {key: dose * value * 10 for key, value in micros.items()}
    elemental = {"p": ppm["p"] * 0.4364, "k": ppm["k"] * 0.8302}
    target_element = data.get("targetElement", "n")
    if target_element not in percentages:
        target_element = "n"
    target = max(0.0, _number(data.get("target")))
    target_percent = percentages[target_element]
    needed_dose = target / (target_percent * 10) if target_percent else None

    area_mode = data.get("areaMode", "m2")
    area = max(0.0, _number(data.get("area")))
    area_m2 = area * 10000 if area_mode == "ha" else area
    rate_mode = data.get("rateMode", "gm2")
    rate = max(0.0, _number(data.get("rate")))
    rate_gm2 = rate / 10 if rate_mode == "kgha" else rate
    fertilizer_g = rate_gm2 * area_m2
    solution_l = area_m2 * max(0.0, _number(data.get("waterRate")))
    area_nutrients = {key: fertilizer_g * value / 100 for key, value in percentages.items()}
    area_micro = {key: fertilizer_g * value / 100 for key, value in micros.items()}
    stock = max(0.0, _number(data.get("stock")))
    work_dose = max(0.0, _number(data.get("workDose")))
    work_volume = max(0.0, _number(data.get("workVolume")))
    stock_ml = (
        work_volume * work_dose / stock * 1000
        if stock >= work_dose and stock > 0 and work_dose > 0 and work_volume > 0
        else None
    )

    return {
        "percentages": percentages,
        "micros": micros,
        "grams": dose * volume,
        "ppm": ppm,
        "microPpm": ppm_micro,
        "elemental": elemental,
        "ppmTotal": sum(ppm.values()),
        "ec": sum(ppm.values()) / 700,
        "target": {
            "dose": needed_dose,
            "grams": needed_dose * volume if needed_dose is not None else None,
            "ppm": {key: needed_dose * value * 10 for key, value in percentages.items()}
            if needed_dose is not None else None,
            "microPpm": {key: needed_dose * value * 10 for key, value in micros.items()}
            if needed_dose is not None else None,
        },
        "area": {
            "areaM2": area_m2,
            "rateGm2": rate_gm2,
            "fertilizerG": fertilizer_g,
            "fertilizerKg": fertilizer_g / 1000,
            "solutionL": solution_l,
            "dose": fertilizer_g / solution_l if solution_l > 0 else None,
            "nutrientsG": area_nutrients,
            "microG": area_micro,
            "elementalG": {"p": area_nutrients["p"] * 0.4364, "k": area_nutrients["k"] * 0.8302},
        },
        "dilution": {
            "stockMl": stock_ml,
            "waterMl": work_volume * 1000 - stock_ml if stock_ml is not None else None,
            "ratio": stock / work_dose if stock > 0 and work_dose > 0 else None,
            "ppm": {key: work_dose * value * 10 for key, value in percentages.items()},
            "microPpm": {key: work_dose * value * 10 for key, value in micros.items()},
        },
    }


def calculate_json(payload):
    return json.dumps(calculate(json.loads(payload)), allow_nan=False)


def parse_label_json(payload):
    return json.dumps(parse_label(payload), allow_nan=False)


class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.hidden_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self.hidden_depth += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript") and self.hidden_depth:
            self.hidden_depth -= 1

    def handle_data(self, data):
        if not self.hidden_depth:
            self.parts.append(data)


def search_composition_json(payload):
    query = str(payload or "").strip()
    if not query:
        return json.dumps({"status": "missing"})
    url = "https://html.duckduckgo.com/html/?" + urlencode({
        "q": query + " fertilizer composition NPK micronutrients",
    })
    request = Request(url, headers={"User-Agent": "NPKCalculator/1.0"})
    with urlopen(request, timeout=12) as response:
        if response.status != 200:
            return json.dumps({"status": "search-error"})
        html = response.read(1_000_000).decode("utf-8", errors="replace")
    extractor = _TextExtractor()
    extractor.feed(html)
    result = parse_label(" ".join(extractor.parts))
    result["status"] = "search-ok" if result["status"] == "ok" else "missing"
    return json.dumps(result, allow_nan=False)
