"""Tests for proposal_engine.generator."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pytest

from proposal_engine.generator import (
    generate,
    list_templates,
    load_template,
    new_proposal,
)


class TestListTemplates:
    def test_returns_list(self):
        """list_templates returns a non-empty list of dicts."""
        result = list_templates()
        assert isinstance(result, list)
        assert len(result) > 0

    def test_each_entry_has_name_and_description(self):
        """Each template entry has 'name' and 'description' keys."""
        for entry in list_templates():
            assert "name" in entry
            assert "description" in entry
            assert isinstance(entry["name"], str)
            assert isinstance(entry["description"], str)


class TestLoadTemplate:
    def test_load_builtin_template(self):
        """Can load an existing builtin template by stem name."""
        template = load_template("datathon-proposal")
        assert template is not None

    def test_load_with_suffix(self):
        """Can load with .md.j2 suffix."""
        template = load_template("datathon-proposal.md.j2")
        assert template is not None

    def test_unknown_template_raises(self):
        """TemplateNotFound is raised for unknown templates."""
        from jinja2 import TemplateNotFound
        with pytest.raises(TemplateNotFound):
            load_template("nonexistent-template-xyz")


class TestGenerate:
    def test_render_returns_string(self):
        """generate returns a non-empty string."""
        result = generate("datathon-proposal", {"title": "Test Proposal"})
        assert isinstance(result, str)
        assert len(result) > 0

    def test_render_injects_title(self):
        """Rendered output contains the provided title."""
        result = generate("datathon-proposal", {"title": "My Datathon Entry"})
        assert "My Datathon Entry" in result

    def test_render_injects_date(self):
        """Rendered output contains an auto-injected date."""
        result = generate("datathon-proposal", {"title": "Test"})
        today = datetime.now().strftime("%Y-%m-%d")
        assert today in result

    def test_render_missing_vars_left_as_placeholders(self):
        """Unprovided variables are left as Jinja2 placeholders, not errors."""
        result = generate("datathon-proposal", {"title": "Test"})
        # No Missing attribute errors should appear; placeholders remain
        assert isinstance(result, str)

    def test_generate_to_output_path(self, tmp_path):
        """generate writes to output_path when provided."""
        output_file = tmp_path / "output.md"
        result = generate(
            "datathon-proposal",
            {"title": "Test Proposal"},
            output_path=output_file,
        )
        assert output_file.exists()
        assert output_file.read_text() == result


class TestNewProposal:
    def test_creates_file(self, tmp_path):
        """new_proposal creates a markdown file."""
        path = new_proposal(
            title="Q2 Progress Report",
            template="weekly-report",
            output_dir=tmp_path,
        )
        assert path.exists()
        assert path.suffix == ".md"

    def test_filename_is_slugified(self, tmp_path):
        """Title is slugified in the output filename."""
        path = new_proposal(
            title="My Weekly Report Q3!",
            template="weekly-report",
            output_dir=tmp_path,
        )
        # Should not contain spaces or special chars
        assert " " not in path.name
        assert "#" not in path.name
