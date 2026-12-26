import importlib.util
import sys
from pathlib import Path

HOOK = Path(__file__).resolve().parents[1] / "hooks" / "interview_pages.py"
spec = importlib.util.spec_from_file_location("interview_pages", HOOK)
hook = importlib.util.module_from_spec(spec)
sys.modules["interview_pages"] = hook
spec.loader.exec_module(hook)


def write(tmp_path, name, text):
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


def test_count_questions_dot_style():
    assert hook.count_questions("1. One?\n2. Two?\n") == 2


def test_count_questions_paren_style():
    assert hook.count_questions("1) One?\n2) Two?\n3) Three?\n") == 3


def test_count_questions_bullets_and_mixed():
    assert hook.count_questions("- One?\n* Two?\n+ Three?\n1) Four?\n") == 4


def test_count_questions_ignores_fences_and_nested():
    text = "1. Real?\n```\n2. In code\n```\n    - nested detail\n"
    assert hook.count_questions(text) == 1


def test_parse_frontmatter_and_meta(tmp_path):
    path = write(tmp_path, "acme.md", "---\ntitle: Acme\n---\n\n# Acme\n\n> **Company:** Acme | **Role:** SRE | **Level:** Mid | **Topics:** Kubernetes, Terraform\n\n1) One?\n2) Two?\n")
    data = hook.parse(str(path), "acme.md")
    assert data["company"] == "Acme"
    assert data["topics"] == ["Kubernetes", "Terraform"]
    assert data["questions"] == 2


def test_parse_special_company_name(tmp_path):
    path = write(tmp_path, "lt.md", "# L&T\n\n> **Company:** L&T | **Topics:** AWS\n\n1. One?\n")
    data = hook.parse(str(path), "lt.md")
    assert data["company"] == "L&T"
    assert data["slug"] == "lt"


def test_slugify_and_company_sort():
    assert hook.slugify("L&T Infotech") == "l-and-t-infotech"
    assert hook.slugify("AT&T") == "at-and-t"
    companies = ["beta", "Alpha", "10x"]
    assert sorted(companies, key=lambda c: c.casefold()) == ["10x", "Alpha", "beta"]


def test_search_aliases_cover_abbreviations():
    aliases = hook.search_aliases("Kubernetes Terraform GitHub Actions L&T")
    assert "k8s" in aliases
    assert "tf" in aliases
    assert "gha" in aliases
    assert "l and t" in aliases
