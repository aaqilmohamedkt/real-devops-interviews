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
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return str(path)


def test_count_questions_dot_style():
    assert hook.count_questions("1. One?\n2. Two?\n") == 2


def test_count_questions_paren_style():
    assert hook.count_questions("1) One?\n2) Two?\n3) Three?\n") == 3


def test_count_questions_bullets_and_mixed():
    assert hook.count_questions("- One?\n* Two?\n+ Three?\n1) Four?\n") == 4


def test_count_questions_ignores_fences_and_nested():
    text = "1. Real?\n```\n2. In code\n```\n    - nested detail\n"
    assert hook.count_questions(text) == 1


def test_parse_frontmatter(tmp_path):
    path = write(tmp_path, "acme/devops.md", "---\ncompany: Acme\nrole: SRE\nexperience: 3 years\ntags:\n  - topic/kubernetes\n  - topic/terraform\n---\n\n# Acme\n\n1) One?\n2) Two?\n")
    data = hook.parse(path, "acme/devops.md")
    assert data is not None
    assert data.folder == "acme"
    assert data.role == "SRE"
    assert data.topics == ["kubernetes", "terraform"]
    assert data.questions == 2


def test_parse_special_company_name(tmp_path):
    path = write(tmp_path, "L&T/devops.md", "---\ncompany: L&T\n---\n\n# L&T\n\n1. One?\n")
    data = hook.parse(path, "L&T/devops.md")
    assert data is not None
    assert data.folder == "L&T"
    assert data.questions == 1


def test_topic_label_and_search_aliases():
    assert hook.topic_label("kubernetes") == "Kubernetes"
    assert hook.topic_label("ci-cd") == "CI/CD"
    assert "k8s" in hook.search_aliases("Kubernetes Terraform")
    assert "tf" in hook.search_aliases("Kubernetes Terraform")
