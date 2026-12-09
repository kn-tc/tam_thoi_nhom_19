from pathlib import Path

import pandas as pd
import pytest

from ten_goi.bieu_do import ve_bieu_do
from ten_goi.lop_co_so import DuLieuRongError, ThieuCotError


def test_ve_bieu_do_truong_hop_thuong(tmp_path: Path, bang_phan_tich_mau: pd.DataFrame) -> None:
    """ve_bieu_do xuat PNG va chi ghi vao thu_muc_ra."""
    thu_muc_ra = tmp_path / "hinh"
    cac_tep = ve_bieu_do(bang_phan_tich_mau, thu_muc_ra)
    assert len(cac_tep) >= 3
    for tep in cac_tep:
        assert tep.exists() and tep.parent == thu_muc_ra and tep.suffix == ".png"
        assert tep.stat().st_size > 1000
    assert sorted(p.name for p in tmp_path.iterdir()) == ["hinh"]
    assert sorted(thu_muc_ra.iterdir()) == sorted(cac_tep)


def test_ve_bieu_do_bang_rong(tmp_path: Path, bang_phan_tich_mau: pd.DataFrame) -> None:
    """Ca bien: bang rong phai phat DuLieuRongError."""
    with pytest.raises(DuLieuRongError):
        ve_bieu_do(bang_phan_tich_mau.iloc[0:0], tmp_path)


def test_ve_bieu_do_thieu_cot(tmp_path: Path, bang_phan_tich_mau: pd.DataFrame) -> None:
    """Ca bien: bang thieu cot bat buoc phai phat ThieuCotError."""
    with pytest.raises(ThieuCotError):
        ve_bieu_do(pd.DataFrame({"Price": [4000.0], "Area": [70.0]}), tmp_path)
