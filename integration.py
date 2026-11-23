"""Small Python interface to the Prolog road network."""
from __future__ import annotations

import json
import math
import os
from pathlib import Path
import shutil
import subprocess

OPTIONS = {"avoid_unpaved", "avoid_broken_cisterns", "avoid_deep_potholes"}
CONDITIONS = {"broken_cistern", "deep_pothole", "potholes",
              "falling_rocks", "severely_damaged"}
BRIDGE = Path(__file__).parent / "prolog" / "bridge.pl"


class IntegrationError(RuntimeError):
    """A useful error for the GUI to display."""


def _number(value, label):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
        raise ValueError(f"{label} must be a finite nonnegative number")


def _choices(values, allowed, label):
    if not isinstance(values, list) or any(not isinstance(v, str) or v not in allowed for v in values):
        raise ValueError(f"Invalid {label}; allowed values: {', '.join(sorted(allowed))}")


def validate_road(road):
    if not isinstance(road, dict):
        raise ValueError("Each road must be a dictionary")
    for key in ("id", "source", "destination"):
        if not isinstance(road.get(key), str) or not road[key].strip():
            raise ValueError(f"Road {key} must be a nonempty string")
    if road["source"] == road["destination"]:
        raise ValueError("Source and destination must differ")
    for key in ("distance", "time"):
        _number(road.get(key), key)
        if road[key] == 0:
            raise ValueError(f"Road {key} must be greater than zero")
    for key, allowed in (("type", {"paved", "unpaved"}), ("status", {"open", "closed"}),
                         ("direction", {"one_way", "two_way"})):
        if road.get(key) not in allowed:
            raise ValueError(f"Invalid road {key}")
    _choices(road.get("conditions"), CONDITIONS, "conditions")


class PrologClient:
    def __init__(self, executable=None, timeout=10):
        self.executable = executable or os.environ.get("SWIPL") or shutil.which("swipl")
        fallback = Path("C:/Program Files/swipl/bin/swipl.exe")
        if not self.executable and fallback.exists():
            self.executable = str(fallback)
        if not self.executable:
            raise IntegrationError("SWI-Prolog was not found. Install it or set SWIPL to its executable path.")
        self.timeout = timeout

    def _call(self, request):
        try:
            result = subprocess.run(
                [self.executable, "-q", "-s", str(BRIDGE)],
                input=json.dumps(request, allow_nan=False), capture_output=True,
                text=True, encoding="utf-8", timeout=self.timeout,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise IntegrationError(f"Unable to run Prolog: {exc}") from exc
        if result.returncode:
            raise IntegrationError(f"Prolog failed: {result.stderr.strip()}")
        try:
            response = json.loads(result.stdout)
        except json.JSONDecodeError as exc:
            raise IntegrationError("Prolog returned an invalid response") from exc
        if not response.get("ok"):
            raise IntegrationError(response.get("error", "Unknown Prolog error"))
        return response

    def condition_time(self, base_time, conditions):
        _number(base_time, "base_time")
        _choices(conditions, CONDITIONS, "conditions")
        return self._call(dict(action="condition_time", base_time=base_time, conditions=conditions))["time"]

    def eligible_edges(self, roads, options=None):
        options = [] if options is None else options
        _choices(options, OPTIONS, "route options")
        if not isinstance(roads, list):
            raise ValueError("Roads must be a list")
        seen = set()
        for road in roads:
            validate_road(road)
            if road["id"] in seen:
                raise ValueError(f"Duplicate road id: {road['id']}")
            seen.add(road["id"])
        return self._call(dict(action="traversals", roads=roads, options=options))["edges"]

    def list_roads(self):
        return self._call(dict(action="list_roads"))["roads"]

    def find_route(self, source, destination, criterion="shortest", options=None):
        options = [] if options is None else options
        _choices(options, OPTIONS, "route options")
        if criterion not in ("shortest", "fastest"):
            raise ValueError("Criterion must be shortest or fastest")
        for label, value in (("source", source), ("destination", destination)):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{label} must be a nonempty place")
        return self._call(dict(action="find_route", source=source.strip(),
                               destination=destination.strip(),
                               criterion=criterion, options=options))

    def add_road(self, road):
        validate_road(road)
        self._call(dict(action="add_road", road=road))

    def update_road(self, road):
        validate_road(road)
        self._call(dict(action="update_road", road=road))

    def remove_road(self, road_id):
        if not isinstance(road_id, str) or not road_id.strip():
            raise ValueError("Road ID must be a nonempty string")
        self._call(dict(action="remove_road", id=road_id))

    def replace_roads(self, roads):
        if not isinstance(roads, list):
            raise ValueError("Roads must be a list")
        seen = set()
        for road in roads:
            validate_road(road)
            if road["id"] in seen:
                raise ValueError(f"Duplicate road id: {road['id']}")
            seen.add(road["id"])
        self._call(dict(action="replace_roads", roads=roads))
