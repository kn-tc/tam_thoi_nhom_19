import json
from pathlib import Path
import pandas as pd
import pytest

from ten_goi.lop_co_so import LoiNapDuLieuError
from ten_goi.nap import NapCsv, NapJsonStat, nap_du_lieu


def test_nap_du_lieu_csv_hop_le(tmp_path: Path) -> None:
    """Kiem thu nap tep CSV hop le (truong hop thuong)."""
    tep_csv = tmp_path / "mau.csv"
    tep_csv.write_text("Title,Price,Area\nNha pho,5000,50\n", encoding="utf-8")

    df = nap_du_lieu(tep_csv)
    assert isinstance(df, pd.DataFrame)
    assert df.shape == (1, 3)
    assert df.loc[0, "Title"] == "Nha pho"


def test_nap_du_lieu_json_stat_hop_le(tmp_path: Path) -> None:
    """Kiem thu nap tep JSON-stat co ky tu null cuoi tep (truong hop thuong)."""
    du_lieu = {
        "dataset": {
            "dimension": {
                "Dia phuong": {"category": {"index": {"0": 0}, "label": {"0": "TP.HCM"}}},
                "Nam": {
                    "category": {
                        "index": {"0": 0, "1": 1},
                        "label": {"0": "2024", "1": "2025"},
                    }
                },
                "id": ["Dia phuong", "Nam"],
            },
            "value": [7105.85, 7898.91],
        }
    }
    tep_json = tmp_path / "mau.json"
    tep_json.write_text(json.dumps(du_lieu) + "\x00", encoding="utf-8")

    df = nap_du_lieu(tep_json)
    assert df.shape == (2, 3)
    assert list(df.columns) == ["Dia phuong", "Nam", "gia_tri"]
    assert df.loc[1, "gia_tri"] == 7898.91


def test_nap_du_lieu_tep_khong_ton_tai() -> None:
    """Kiem thu ca bien: tep dau vao khong ton tai phai phat LoiNapDuLieuError."""
    with pytest.raises(LoiNapDuLieuError):
        nap_du_lieu("duong_dan_ao_khong_ton_tai.csv")


def test_nap_du_lieu_csv_rong(tmp_path: Path) -> None:
    """Kiem thu ca bien: tep CSV hoan toan rong phai phat LoiNapDuLieuError."""
    tep_rong = tmp_path / "rong.csv"
    tep_rong.write_text("", encoding="utf-8")

    with pytest.raises(LoiNapDuLieuError):
        NapCsv(tep_rong).nap()


def test_nap_du_lieu_dinh_dang_la(tmp_path: Path) -> None:
    """Kiem thu ca bien: tep khong phai .csv hoac .json phai phat LoiNapDuLieuError."""
    tep_txt = tmp_path / "van_ban.txt"
    tep_txt.write_text("noi dung bat ky", encoding="utf-8")

    with pytest.raises(LoiNapDuLieuError):
        nap_du_lieu(tep_txt)
def test_nap_du_lieu_excel_hop_le(tmp_path: Path) -> None:
    """Kiem thu nap tep Excel GSO gop o tieu de 2 tang (truong hop thuong)."""
    du_lieu = [
        ["Tieu de bang", None, None],
        [None, None, None],
        [None, "2024", "Sơ bộ 2025"],
        [None, "Bình quân chung", "Nhóm 1"],
        ["TP. Hồ Chí Minh", 7105.85, 4800.57],
    ]
    tep_xlsx = tmp_path / "mau.xlsx"
    pd.DataFrame(du_lieu).to_excel(tep_xlsx, header=False, index=False)

    df = nap_du_lieu(tep_xlsx)
    assert df.shape == (2, 4)
    assert list(df.columns) == ["Địa phương", "Năm", "Nhóm thu nhập", "gia_tri"]
    assert df.loc[1, "gia_tri"] == 4800.57
def test_nap_du_lieu_csv_co_bom(tmp_path: Path) -> None:
    """Kiem tra NapCsv doc tep UTF-8 with BOM khong bi dinh ky tu \\ufeff o cot dau."""
    tep_csv = tmp_path / "mau_bom.csv"
    tep_csv.write_text("Price,Area\n5000,80\n", encoding="utf-8-sig")

    df = nap_du_lieu(tep_csv)
    assert list(df.columns) == ["Price", "Area"]
    assert len(df) == 1


def test_nap_du_lieu_json_thieu_khoa_dimension(tmp_path: Path) -> None:
    """Kiem tra NapJsonStat phat LoiNapDuLieuError thay vi KeyError khi thieu dimension."""
    tep_json = tmp_path / "loi_json.json"
    tep_json.write_text('{"dataset": {"value": [1]}}', encoding="utf-8")

    with pytest.raises(LoiNapDuLieuError):
        nap_du_lieu(tep_json)


def test_nap_du_lieu_excel_bo_qua_dong_ghi_chu(tmp_path: Path) -> None:
    """Kiem tra NapExcel bo qua dong ghi chu cuoi bang co toan bo gia tri NaN."""
    tep_xlsx = tmp_path / "gso_ghi_chu.xlsx"
    du_lieu = pd.DataFrame(
        [
            [None, None, None],
            [None, None, None],
            [None, "2024", "2024"],
            ["Địa phương", "Chung", "Nhóm 1"],
            ["TP. Hồ Chí Minh", 9500, 4200],
            ["Ghi chú: Số liệu sơ bộ năm 2024", None, None],
        ]
    )
    du_lieu.to_excel(tep_xlsx, index=False, header=False)

    df = nap_du_lieu(tep_xlsx)
    assert len(df) == 2
    assert set(df["Địa phương"]) == {"TP. Hồ Chí Minh"}


def test_nap_du_lieu_excel_thieu_dong(tmp_path: Path) -> None:
    """Kiem tra NapExcel phat LoiNapDuLieuError khi tep Excel qua ngan."""
    tep_xlsx = tmp_path / "ngan.xlsx"
    pd.DataFrame([["Dong 0"], ["Dong 1"]]).to_excel(tep_xlsx, index=False, header=False)

    with pytest.raises(LoiNapDuLieuError):
        nap_du_lieu(tep_xlsx)