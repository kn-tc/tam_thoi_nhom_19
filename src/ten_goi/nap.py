import itertools
import json
from pathlib import Path
import pandas as pd

from .lop_co_so import BoNapDuLieu, LoiNapDuLieuError


class NapCsv(BoNapDuLieu):
    """Lop nap du lieu tu tep dinh dang CSV."""

    def __init__(self, duong_dan: str | Path, ma_hoa: str = "utf-8") -> None:
        """Khoi tao bo nap CSV.

        Tham so:
            duong_dan: duong dan toi tep CSV.
            ma_hoa: bang ma ky tu cua tep (mac dinh utf-8).
        """
        super().__init__(duong_dan)
        self.ma_hoa = ma_hoa

    def nap(self) -> pd.DataFrame:
        """Doc du lieu tu tep CSV thanh DataFrame.

        Tra ve:
            Bang du lieu doc tu CSV.

        Ngoai le:
            LoiNapDuLieuError: khi tep rong hoac loi cu phap CSV.
        """
        try:
            df = pd.read_csv(self.duong_dan, encoding=self.ma_hoa)
        except pd.errors.EmptyDataError as err:
            raise LoiNapDuLieuError(f"Tep CSV rong: {self.duong_dan}") from err
        except Exception as err:
            raise LoiNapDuLieuError(f"Loi doc tep CSV {self.duong_dan}: {err}") from err
        return df


class NapJsonStat(BoNapDuLieu):
    """Lop nap va lam phang du lieu thong ke dinh dang JSON-stat (GSO)."""

    def nap(self) -> pd.DataFrame:
        """Doc tep JSON-stat, giai ma mang da chieu va tra ve DataFrame dang bang.

        Tra ve:
            Bang du lieu da duoc lam phang gom cac chieu va cot 'gia_tri'.

        Ngoai le:
            LoiNapDuLieuError: khi cau truc JSON khong hop le hoac thieu khoa dataset.
        """
        try:
            noi_dung = self.duong_dan.read_text(encoding="utf-8").rstrip("\x00\r\n\t ")
            du_lieu_tho = json.loads(noi_dung)
        except Exception as err:
            raise LoiNapDuLieuError(f"Loi giai ma JSON tai {self.duong_dan}: {err}") from err

        if "dataset" not in du_lieu_tho:
            raise LoiNapDuLieuError(f"Tep {self.duong_dan} khong dung cau truc JSON-stat.")

        ds = du_lieu_tho["dataset"]
        danh_sach_chieu = ds["dimension"]["id"]
        gia_tri = ds["value"]

        nhan_tung_chieu = []
        for ten_chieu in danh_sach_chieu:
            thong_tin_chieu = ds["dimension"][ten_chieu]["category"]
            index_map = thong_tin_chieu["index"]
            label_map = thong_tin_chieu["label"]
            nhan_sap_xep = [
                label_map[ma] for ma, _ in sorted(index_map.items(), key=lambda x: x[1])
            ]
            nhan_tung_chieu.append(nhan_sap_xep)

        to_hop = list(itertools.product(*nhan_tung_chieu))
        if len(to_hop) != len(gia_tri):
            raise LoiNapDuLieuError(
                f"So luong phan tu value ({len(gia_tri)}) khong khop tich cac chieu ({len(to_hop)})."
            )

        df = pd.DataFrame(to_hop, columns=danh_sach_chieu)
        df["gia_tri"] = gia_tri
        return df


class NapExcel(BoNapDuLieu):
    """Lop nap va chuyen doi bang thong ke Excel GSO gop o tieu de sang dang chuan."""

    def nap(self) -> pd.DataFrame:
        """Doc tep Excel co tieu de 2 tang (Nam, Nhom thu nhap) va xoay doc thanh bang.

        Tra ve:
            DataFrame gom 4 cot: 'Địa phương', 'Năm', 'Nhóm thu nhập', 'gia_tri'.

        Ngoai le:
            LoiNapDuLieuError: khi tep Excel hong hoac khong dung cau truc bang GSO.
        """
        try:
            tho = pd.read_excel(self.duong_dan, header=None)
        except Exception as err:
            raise LoiNapDuLieuError(f"Loi doc tep Excel {self.duong_dan}: {err}") from err

        if tho.shape[0] < 5 or tho.shape[1] < 2:
            raise LoiNapDuLieuError(f"Tep Excel {self.duong_dan} khong du dong/cot du lieu.")

        hang_nam = tho.iloc[2, 1:].ffill().astype(str).str.strip()
        hang_nhom = tho.iloc[3, 1:].astype(str).str.strip()

        ban_ghi = []
        for idx_dong in range(4, len(tho)):
            dia_phuong = tho.iloc[idx_dong, 0]
            if pd.isna(dia_phuong):
                continue
            for idx_cot in range(1, tho.shape[1]):
                ban_ghi.append(
                    {
                        "Địa phương": str(dia_phuong).strip(),
                        "Năm": hang_nam.iloc[idx_cot - 1],
                        "Nhóm thu nhập": hang_nhom.iloc[idx_cot - 1],
                        "gia_tri": tho.iloc[idx_dong, idx_cot],
                    }
                )

        return pd.DataFrame(ban_ghi)


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Ham cong khai nap du lieu tu duong dan tep bat ky duoc ho tro.

    Tham so:
        duong_dan: duong dan toi tep du lieu (.csv, .json hoac .xlsx).

    Tra ve:
        Bang du lieu pandas DataFrame.

    Ngoai le:
        LoiNapDuLieuError: khi dinh dang tep khong duoc ho tro hoac loi doc tep.
    """
    path = Path(duong_dan)
    duoi_tep = path.suffix.lower()

    if duoi_tep == ".csv":
        bo_nap: BoNapDuLieu = NapCsv(path)
    elif duoi_tep == ".json":
        bo_nap = NapJsonStat(path)
    elif duoi_tep in {".xlsx", ".xls"}:
        bo_nap = NapExcel(path)
    else:
        raise LoiNapDuLieuError(f"Khong ho tro dinh dang tep: {duoi_tep}")

    return bo_nap.nap()