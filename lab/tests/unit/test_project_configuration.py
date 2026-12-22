"""Regression checks for reproducible dependencies and hardened workflows."""

from __future__ import annotations

import json
import os
import re
import subprocess
import tomllib
from importlib.metadata import version
from pathlib import Path

import yaml


ROOT = Path(__file__).parents[3]
LAB = ROOT / "lab"
WORKFLOWS = ROOT / ".github" / "workflows"
ACTION_USE = re.compile(r"^\s*-?\s*uses:\s*[^\s@]+@([^\s#]+)", re.MULTILINE)


def test_runtime_and_dev_dependencies_are_exactly_pinned():
    with (LAB / "pyproject.toml").open("rb") as project_file:
        project = tomllib.load(project_file)

    build_requirements = project["build-system"]["requires"]
    runtime = project["project"]["dependencies"]
    development = project["project"]["optional-dependencies"]["dev"]

    assert all("==" in requirement for requirement in build_requirements)
    assert all("==" in requirement for requirement in runtime)
    assert all("==" in requirement for requirement in development)
    installed_build = version("build")
    assert re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", installed_build)
    assert f"build=={installed_build}" in development
    assert "types-PyYAML==6.0.12.20260518" in development

    runtime_versions = dict(requirement.split("==", 1) for requirement in runtime)
    # First releases containing the fixes for GHSA-qx49-fqc8-xw99 and GHSA-8xx6-hgc6-gc2m.
    for package, minimum in (("mcp", (2, 2, 0)), ("httpx2", (2, 12, 0))):
        pinned = runtime_versions[package]
        assert re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", pinned), package
        assert tuple(map(int, pinned.split("."))) >= minimum, package
        assert version(package) == pinned, package


def test_ci_matrix_covers_supported_and_current_python_with_all_quality_gates():
    workflow = (WORKFLOWS / "ci.yaml").read_text(encoding="utf-8")

    assert 'python-version: ["3.11", "3.14"]' in workflow
    assert "--cov-fail-under=80" in workflow
    assert "python -m mypy mini_harness" in workflow
    assert "python -m pylint mini_harness" in workflow
    assert "python -m build" in workflow
    assert "test_mcp_lifecycle.py" in workflow
    assert "tools/render_mermaid.py" in workflow
    assert "tools/render_mermaid.py --book-dir . --svg-out dist/mermaid --strict" in workflow
    assert "tools/build_html_reader.py" in workflow


def test_all_workflow_actions_are_immutable_and_failures_are_not_suppressed():
    for path in sorted(WORKFLOWS.glob("*.yml")) + sorted(WORKFLOWS.glob("*.yaml")):
        workflow = path.read_text(encoding="utf-8")
        references = ACTION_USE.findall(workflow)
        assert references, f"{path.name} has no action references"
        assert all(re.fullmatch(r"[0-9a-f]{40}", reference) for reference in references), path.name
        assert "continue-on-error: true" not in workflow
        assert "timeout-minutes:" in workflow


def test_checkout_never_persists_repository_credentials():
    for path in sorted(WORKFLOWS.glob("*.yml")) + sorted(WORKFLOWS.glob("*.yaml")):
        workflow = path.read_text(encoding="utf-8")
        lines = workflow.splitlines()
        for index, line in enumerate(lines):
            if "uses: actions/checkout@" not in line:
                continue
            checkout_step = "\n".join(lines[index : index + 12])
            assert re.search(r"persist-credentials:\s*false", checkout_step), (
                f"{path.name}:{index + 1} persists checkout credentials"
            )


def test_artifact_toolchain_versions_and_download_digest_are_pinned():
    lock = json.loads((ROOT / "tools" / "mdpress.lock.json").read_text(encoding="utf-8"))
    assert re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", lock["version"])
    assert re.fullmatch(r"[0-9a-f]{40}", lock["commit"])
    assert set(lock["sha256"]) == {"darwin_arm64", "linux_amd64"}
    assert all(re.fullmatch(r"[0-9a-f]{64}", digest) for digest in lock["sha256"].values())

    for name, job, command in (
        ("ci.yaml", "artifacts", 'bash tools/install-mdpress-ci.sh "$MDPRESS_CHANNEL"'),
        ("auto-release.yml", "release", "bash tools/install-mdpress-ci.sh locked"),
        ("preview-pdf.yml", "update-preview-pdf", "bash tools/install-mdpress-ci.sh locked"),
    ):
        text = (WORKFLOWS / name).read_text(encoding="utf-8")
        steps = yaml.safe_load(text)["jobs"][job]["steps"]
        assert sum(step.get("run") == command for step in steps) == 1, name
        assert "releases/latest" not in text, name
        if name != "ci.yaml":
            assert "latest_mdpress_canary" not in text, name
    for name, job in (("ci.yaml", "artifacts"), ("auto-release.yml", "release")):
        steps = yaml.safe_load((WORKFLOWS / name).read_text(encoding="utf-8"))["jobs"][job]["steps"]
        pandoc = [step["with"]["version"] for step in steps if step.get("uses", "").startswith("pandoc/actions/setup@")]
        assert pandoc == ["3.10"], name  # Unquoted, YAML reads 3.10 as the number 3.1.


def test_publication_workflows_use_the_locked_mermaid_cli():
    for workflow_name, job in (("ci.yaml", "artifacts"), ("auto-release.yml", "release")):
        with (WORKFLOWS / workflow_name).open(encoding="utf-8") as workflow_file:
            workflow = yaml.safe_load(workflow_file)
        steps = workflow["jobs"][job]["steps"]
        renderer = next(
            index for index, step in enumerate(steps)
            if "tools/render_mermaid.py" in step.get("run", "")
        )
        installers = [
            step for step in steps[:renderer]
            if "npm ci --prefix tools/mermaid --ignore-scripts" in step.get("run", "")
        ]
        assert len(installers) == 1, workflow_name
        assert installers[0]["env"]["PUPPETEER_SKIP_DOWNLOAD"] == "true", workflow_name
        path_export = 'echo "$GITHUB_WORKSPACE/tools/mermaid/node_modules/.bin" >> "$GITHUB_PATH"'
        assert path_export in installers[0]["run"], workflow_name
        for step in steps:
            assert not re.search(
                r"npm install\s+(?:--global|-g)\s+@mermaid-js/mermaid-cli\b", step.get("run", "")
            ), workflow_name


def test_release_artifacts_are_smoke_checked_and_hashed_before_handoff():
    workflow = (WORKFLOWS / "auto-release.yml").read_text(encoding="utf-8")

    assert 'safe_tag_name="${safe_tag_name:-latest}"' in workflow
    assert "tools/verify_artifacts.py" in workflow
    assert "SHA256SUMS" in workflow
    assert "sha256sum" in workflow
    assert not re.search(r"sha256sum[\s\S]{0,240}mermaid/\*\.svg\s*>\s*SHA256SUMS", workflow)
    assert re.search(r"files:\s*\|[^\n]*(?:\n.*){0,6}SHA256SUMS", workflow)
    assert re.search(r"path:\s*\|[^\n]*(?:\n.*){0,8}SHA256SUMS", workflow)


def test_mcp_documentation_authorizes_before_reading_a_checkpoint():
    chapter = (ROOT / "09_mcp" / "9.5_miniharness_mcp.md").read_text(encoding="utf-8")

    assert (
        "1. 执行权限和护栏判断；\n"
        "2. 原子认领相同 `session_id + call_id` 的检查点；"
    ) in chapter
    assert "调用返回后保存结果，并校验完成者持有对应 Lease" in chapter


def test_preview_release_notes_script_preserves_markdown_values_in_real_bash(tmp_path):
    with (WORKFLOWS / "preview-pdf.yml").open(encoding="utf-8") as workflow_file:
        workflow = yaml.safe_load(workflow_file)
    steps = workflow["jobs"]["update-preview-pdf"]["steps"]
    script = next(step["run"] for step in steps if step.get("name") == "Write release notes")

    (tmp_path / "dist").mkdir()
    environment = {
        **os.environ,
        "GITHUB_SHA": "abcdef1234567890",
        "GITHUB_REF_NAME": "main",
        "GITHUB_REPOSITORY": "owner/repository",
        "GITHUB_RUN_ID": "12345",
    }
    subprocess.run(
        ["bash", "--noprofile", "--norc", "-e", "-o", "pipefail", "-c", script],
        cwd=tmp_path,
        env=environment,
        check=True,
        capture_output=True,
        text=True,
    )

    notes = (tmp_path / "dist" / "release-notes.md").read_text(encoding="utf-8")
    assert "Auto-updated preview PDF from `abcdef1`." in notes
    assert "- Branch: `main`" in notes
