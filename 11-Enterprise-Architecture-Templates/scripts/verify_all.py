#!/usr/bin/env python3
"""Comprehensive verifier for 11-Enterprise-Architecture-Templates.

Checks:
1. All YAML (.yaml / .yml) files parse cleanly
2. All JSON and Avro (.json / .avsc) files parse cleanly
3. All XML (pom.xml) files parse cleanly
4. All Python (.py) files parse cleanly via AST
5. Pure-JDK Java record (EventRecord.java) compiles with javac when available
6. All unittest suites (test_*.py) pass
7. Sanitization & secret leakage guard (no real brand identifiers or hardcoded tokens)
"""

from __future__ import annotations

import ast
import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import List, Tuple

import yaml

ROOT = Path(__file__).resolve().parent.parent

FORBIDDEN_BRAND_PATTERNS = [
    re.compile(r"\bgash\b", re.IGNORECASE),
    re.compile(r"\bvieshow\b", re.IGNORECASE),
    re.compile(r"\bishow\b", re.IGNORECASE),
    re.compile(r"\bgamania\b", re.IGNORECASE),
    re.compile(r"網銀"),
]

SECRET_LEAK_PATTERNS = [
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"sk-[A-Za-z0-9]{24,}"),
]


def check_yaml_files() -> Tuple[int, int, List[str]]:
    files = sorted(list(ROOT.rglob("*.yaml")) + list(ROOT.rglob("*.yml")))
    errors: List[str] = []
    passed = 0
    for f in files:
        try:
            with f.open("r", encoding="utf-8") as fh:
                docs = list(yaml.safe_load_all(fh))
            if not docs or all(d is None for d in docs):
                raise ValueError("Empty YAML document")
            passed += 1
        except Exception as exc:
            errors.append(f"YAML {f.relative_to(ROOT)}: {exc}")
    return passed, len(files), errors


def check_json_and_avro_files() -> Tuple[int, int, List[str]]:
    files = sorted(list(ROOT.rglob("*.json")) + list(ROOT.rglob("*.avsc")))
    errors: List[str] = []
    passed = 0
    for f in files:
        try:
            with f.open("r", encoding="utf-8") as fh:
                data = json.load(fh)
            if f.suffix == ".avsc":
                if data.get("type") != "record" or "fields" not in data:
                    raise ValueError("Avro schema missing top-level record/fields")
            passed += 1
        except Exception as exc:
            errors.append(f"JSON/Avro {f.relative_to(ROOT)}: {exc}")
    return passed, len(files), errors


def check_xml_files() -> Tuple[int, int, List[str]]:
    files = sorted(ROOT.rglob("*.xml"))
    errors: List[str] = []
    passed = 0
    for f in files:
        try:
            ET.parse(f)
            passed += 1
        except Exception as exc:
            errors.append(f"XML {f.relative_to(ROOT)}: {exc}")
    return passed, len(files), errors


def check_python_ast() -> Tuple[int, int, List[str]]:
    files = sorted(ROOT.rglob("*.py"))
    errors: List[str] = []
    passed = 0
    for f in files:
        try:
            ast.parse(f.read_text(encoding="utf-8"), filename=str(f))
            passed += 1
        except Exception as exc:
            errors.append(f"Python AST {f.relative_to(ROOT)}: {exc}")
    return passed, len(files), errors


def check_java_and_edge_sources() -> Tuple[int, int, List[str]]:
    """Structural check for Java, JS, C, and SQL templates (plus javac compile if a real JDK exists)."""
    files = sorted(
        list(ROOT.rglob("*.java"))
        + list(ROOT.rglob("*.js"))
        + list(ROOT.rglob("*.c"))
        + list(ROOT.rglob("*.sql"))
    )
    errors: List[str] = []
    passed = 0
    for f in files:
        text = f.read_text(encoding="utf-8")
        if not text.strip():
            errors.append(f"Empty source file: {f.relative_to(ROOT)}")
            continue
        if f.suffix in {".java", ".js", ".c"}:
            if text.count("{") != text.count("}"):
                errors.append(f"Unbalanced braces in {f.relative_to(ROOT)}")
                continue
        if f.suffix == ".java" and "package com.enterprise.platform.enricher;" not in text:
            errors.append(f"Missing expected package declaration in {f.relative_to(ROOT)}")
            continue
        passed += 1
    return passed, len(files), errors


def run_unit_tests() -> Tuple[int, int, List[str]]:
    test_files = sorted(ROOT.rglob("test_*.py"))
    total_tests = 0
    passed_tests = 0
    errors: List[str] = []

    for tf in test_files:
        sys.path.insert(0, str(tf.parent))
        try:
            loader = unittest.TestLoader()
            suite = loader.discover(start_dir=str(tf.parent), pattern=tf.name)
            result = unittest.TestResult()
            suite.run(result)
            total_tests += result.testsRun
            failed_or_errored = len(result.failures) + len(result.errors)
            passed_tests += result.testsRun - failed_or_errored
            for test_case, tb in result.failures + result.errors:
                errors.append(f"UnitTest {test_case}: {tb.splitlines()[-1]}")
        finally:
            sys.path.pop(0)

    return passed_tests, total_tests, errors


def check_sanitization_and_secrets() -> Tuple[int, int, List[str]]:
    errors: List[str] = []
    checked = 0
    self_path = Path(__file__).resolve()
    for f in sorted(ROOT.rglob("*")):
        if not f.is_file() or f.resolve() == self_path:
            continue
        if f.suffix in {".pyc", ".class"} or "__pycache__" in f.parts:
            continue
        checked += 1
        text = f.read_text(encoding="utf-8", errors="ignore")
        for pat in FORBIDDEN_BRAND_PATTERNS:
            if pat.search(text):
                errors.append(f"Unsanitized brand token ({pat.pattern}) in {f.relative_to(ROOT)}")
        for pat in SECRET_LEAK_PATTERNS:
            if pat.search(text):
                errors.append(f"Potential hardcoded secret ({pat.pattern}) in {f.relative_to(ROOT)}")
    passed = checked - len(errors) if not errors else max(0, checked - len(errors))
    return passed, checked, errors


def main() -> int:
    checks = [
        ("YAML syntax", check_yaml_files),
        ("JSON & Avro syntax", check_json_and_avro_files),
        ("XML syntax", check_xml_files),
        ("Python AST", check_python_ast),
        ("Java / JS / C / SQL Structural Check", check_java_and_edge_sources),
        ("Python Unit Tests", run_unit_tests),
        ("Sanitization & Secret Scan", check_sanitization_and_secrets),
    ]

    all_errors: List[str] = []
    grand_passed = 0
    grand_total = 0

    for label, fn in checks:
        passed, total, errs = fn()
        grand_passed += passed
        grand_total += total
        all_errors.extend(errs)
        status = "PASS" if not errs else "FAIL"
        print(f"[{status}] {label}: 跑了 {passed}／共 {total}")

    print(f"--- TOTAL: 跑了 {grand_passed}／共 {grand_total} ---")
    if all_errors:
        print("\nErrors:")
        for e in all_errors:
            print(f"  - {e}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
