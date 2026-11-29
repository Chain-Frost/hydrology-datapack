from pathlib import Path

import pytest

from tools.contract import PackError
from tools.preparation.arr_v42 import prepare_arr_pdf


def test_wrong_edition_refused_before_output(tmp_path: Path) -> None:
    source = tmp_path / "wrong.pdf"
    source.write_bytes(b"not the verified publisher source")
    with pytest.raises(PackError, match="verified publisher source"):
        prepare_arr_pdf(source, tmp_path / "candidate")
    assert not (tmp_path / "candidate").exists()
