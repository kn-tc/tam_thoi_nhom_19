from pathlib import Path
import pandas as pd
import pytest

from ten_goi.bieu_do import BoVeBieuDo, ve_bieu_do
from ten_goi.lop_co_so import DuLieuRongError, ThieuCotError


def tao_bang_ve_mau() -> pd.DataFrame:
    """Tao bang du lieu mau nho de kiem thu ham ve_bieu_do khong can data/."""
    return pd.DataFrame(
        {
            "Price": [4200.0, 7800.0, 5800.0, 3100.0, 4600.0, 3900.0],
            "Area": [70.0, 80.0, 120.0, 65.0, 85.0, 150.0],
            "Property Type": [
                "Căn hộ chung cư",
                "Nhà riêng",
                "Đất",
                "Căn hộ chung cư",
                "Nhà riêng",
                "Đất",
            ],
            "Quan_Huyen": [
                "TP. Thủ Đức",
                "Quận 1",
                "Quận 7",
                "Huyện Nhà Bè",
                "Huyện Bình Chánh",
                "Huyện Củ Chi",
            ],
            "Khu_Vuc": [
                "Nội thành",
                "Nội thành",
                "Nội thành",
                "Ngoại thành",
                "Ngoại thành",
                "Ngoại thành",
            ],
            "Bình quân chung": [7898.91] * 6,
            "Nhóm 1": [4800.57] * 6,
            "Nhóm 2": [6011.53] * 6,
            "Nhóm 3": [7262.06] * 6,
            "Nhóm 4": [8656.60] * 6,
            "Nhóm 5": [12783.97] * 6,
        }
    )


def test_ve_bieu_do_truong_hop_thuong(tmp_path: Path) -> None:
    """Kiem thu ve_bieu_do xuat dung tep PNG vao thu_muc_ra va dung len()."""
    df = tao_bang_ve_mau()
    cac_tep = ve_bieu_do(df, tmp_path)

    assert len(cac_tep) >= 3
    for tep in cac_tep:
        assert tep.exists()
        assert tep.parent == tmp_path
        assert tep.suffix == ".png"
        assert tep.stat().st_size > 1000


def test_ve_bieu_do_bang_rong(tmp_path: Path) -> None:
    """Kiem thu ca bien: bang rong truyen vao ve_bieu_do phai phat DuLieuRongError."""
    df_rong = tao_bang_ve_mau().iloc[0:0]
    with pytest.raises(DuLieuRongError):
        ve_bieu_do(df_rong, tmp_path)


def test_ve_bieu_do_thieu_cot(tmp_path: Path) -> None:
    """Kiem thu ca bien: bang thieu cot bat buoc phai phat ThieuCotError."""
    df_thieu = pd.DataFrame({"Price": [4000.0], "Area": [70.0]})
    bo_ve = BoVeBieuDo()
    with pytest.raises(ThieuCotError):
        bo_ve.ve_tat_ca(df_thieu, tmp_path)
