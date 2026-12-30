"""Exercise the live numpydoc configuration with valid and malformed API docs."""

import re
import subprocess
import sys
from pathlib import Path
from textwrap import dedent

ROOT = Path(__file__).resolve().parents[1]


def run_docstring_lint(source: str, tmp_path: Path) -> subprocess.CompletedProcess[str]:
    module = tmp_path / "scientific_contract.py"
    module.write_text(dedent(source), encoding="utf-8")
    return subprocess.run(
        [sys.executable, "-X", "utf8", "-m", "numpydoc", "lint", "--config", str(ROOT), str(module)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def test_pilot_reports_real_contract_errors(tmp_path: Path) -> None:
    valid = '''
    """Synthetic scientific API used only for validation."""

    def check_resources(profile):
        """Check the profile membership.

        Parameters
        ----------
        profile : str
            Profile identifier.

        Returns
        -------
        bool
            Whether the profile is recognised.
        """
        return profile == "synthetic"

    def verify_payload():
        """Verify a synthetic payload."""
        return None

    def _private_check():
        return None
    '''
    malformed = '''
    """Synthetic scientific API used only for validation."""

    def check_resources(profile):
        """Check the profile membership.

        Returns
        -------
        accepted : bool
            whether the profile is recognised

        Parameters
        ----------
        profile : string
            Profile identifier.

        See Also
        --------
        verify_payload
        """
        return profile == "synthetic"

    def load_profile():
        """Load profile metadata."""
        return {}
    '''
    # Remove the docstring from a valid procedure while leaving its return unchanged.
    procedure = 'def verify_payload():\n    """Verify a synthetic payload."""\n    return None\n'
    malformed = dedent(malformed) + "\n" + procedure.replace('    """Verify a synthetic payload."""\n', "")
    """Synthetic scientific API used only for validation."""

    expected = {"GL07", "GL08", "PR06", "RT01", "RT02", "RT04", "RT05", "SA04"}

    proc = run_docstring_lint(valid, tmp_path)
    assert proc.returncode == 0, proc.stdout + proc.stderr

    proc = run_docstring_lint(malformed, tmp_path)
    assert proc.returncode != 0
    codes = set(re.findall(r": ([A-Z]{2}\d{2}) ", proc.stderr))
    assert expected <= codes, proc.stdout + proc.stderr
