"""Cac lop va ham nap du lieu tu nhieu dinh dang (CSV, JSON-stat, Excel)."""

from __future__ import annotations

import json
import logging
from pathlib import Path

import pandas as pd

from ten_goi.lop_co_so import BoNapDuLieu, LoiNapDuLieuError

logger = logging.getLogger(__name__)


class NapCsv(BoNapDuLieu):
    """Bo nap du lieu tu tep CSV ho tro ma hoa UTF-8 va UTF-8 BOM."""

    def __init__(self, duong_dan: str | Path, ma_hoa: str = "utf-8-sig") -> None:
        """Khoi tao bo nap CSV.

        Tham so:
            duong_dan: Duong dan toi tep CSV can doc.
            ma_hoa: Chuan ma hoa ky tu (mac dinh 'utf-8-sig' chong loi BOM).

        Tra ve:
            None.

        Ngoai le:
            LoiNapDuLieuError: Khi tep khong ton tai.
        """
        super().__init__(duong_dan)
        self.ma_hoa = ma_hoa

    def nap(self) -> pd.DataFrame:
        """Doc du lieu tu tep CSV thanh DataFrame.

        Tham so:
            Khong co.

        Tra ve:
            Bang du lieu pandas DataFrame doc tu tep CSV.

        Ngoai le:
            LoiNapDuLieuError: Khi tep khong ton tai, rong hoac sai dinh dang.
        """
        if not self.duong_dan.exists() or not self.duong_dan.is_file():
            raise LoiNapDuLieuError(f"Khong tim thay tep du lieu tai {self.duong_dan}")
        try:
            df = pd.read_csv(self.duong_dan, encoding=self.ma_hoa)
        except Exception as err:
            raise LoiNapDuLieuError(
                f"Khong the doc tep CSV tai {self.duong_dan}: {err}"
            ) from err

        if df.empty:
            raise LoiNapDuLieuError(f"Tep CSV rong tai {self.duong_dan}")

        logger.info("Da nap CSV (%d dong, %d cot) tu %s", len(df), df.shape[1], self.duong_dan)
        return df


class NapJsonStat(BoNapDuLieu):
    """Bo nap du lieu tu tep JSON dinh dang JSON-stat cua GSO."""

    def nap(self) -> pd.DataFrame:
        """Giai ma cau truc mang da chieu JSON-stat thanh bang phang.

        Tham so:
            Khong co.

        Tra ve:
            Bang du lieu gom cac chieu phan loai va cot 'gia_tri'.

        Ngoai le:
            LoiNapDuLieuError: Khi tep JSON loi cu phap hoac thieu khoa JSON-stat.
        """
        if not self.duong_dan.exists() or not self.duong_dan.is_file():
            raise LoiNapDuLieuError(f"Khong tim thay tep du lieu tai {self.duong_dan}")
        try:
            chuoi_tho = self.duong_dan.read_text(encoding="utf-8-sig").rstrip("\x00 \r\n\t")
            noi_dung = json.loads(chuoi_tho)
        except Exception as err:
            raise LoiNapDuLieuError(
                f"Loi cu phap JSON tai {self.duong_dan}: {err}"
            ) from err

        try:
            ds = (
                noi_dung["dataset"]
                if isinstance(noi_dung, dict) and "dataset" in noi_dung
                else noi_dung
            )
            ds_chieu = list(ds["dimension"]["id"])
            gia_tri = list(ds["value"])

            nhan_theo_chieu: list[list[str]] = []
            for ten_chieu in ds_chieu:
                cat = ds["dimension"][ten_chieu]["category"]
                idx_map = cat["index"]
                lbl_map = cat["label"]
                if isinstance(idx_map, dict):
                    thu_tu = sorted(idx_map.keys(), key=lambda k: idx_map[k])
                else:
                    thu_tu = list(idx_map)
                nhan_theo_chieu.append([str(lbl_map[ma]) for ma in thu_tu])

            kich_thuoc = (
                [int(k) for k in ds["dimension"]["size"]]
                if "size" in ds["dimension"]
                else [len(nhan) for nhan in nhan_theo_chieu]
            )
        except (KeyError, TypeError, AttributeError, ValueError) as err:
            raise LoiNapDuLieuError(
                f"Cau truc JSON-stat khong hop le tai {self.duong_dan}: "
                f"thieu hoac sai khoa {err}"
            ) from err

        if not gia_tri:
            raise LoiNapDuLieuError(f"Tep JSON-stat khong co du lieu tai {self.duong_dan}")

        ban_ghi: list[dict[str, object]] = []
        for chi_so, val in enumerate(gia_tri):
            rem = chi_so
            toa_do = [0] * len(kich_thuoc)
            for i in range(len(kich_thuoc) - 1, -1, -1):
                toa_do[i] = rem % kich_thuoc[i]
                rem //= kich_thuoc[i]

            dong: dict[str, object] = {
                ds_chieu[i]: nhan_theo_chieu[i][toa_do[i]] for i in range(len(ds_chieu))
            }
            dong["gia_tri"] = val
            ban_ghi.append(dong)

        df = pd.DataFrame(ban_ghi)
        logger.info(
            "Da nap JSON-stat (%d dong, %d cot) tu %s", len(df), df.shape[1], self.duong_dan
        )
        return df


class NapExcel(BoNapDuLieu):
    """Bo nap du lieu tu tep Excel tieu de da tang cua GSO."""

    def __init__(
        self,
        duong_dan: str | Path,
        dong_nam: int = 2,
        dong_nhom: int = 3,
        dong_bat_dau: int = 4,
    ) -> None:
        """Khoi tao bo nap Excel GSO.

        Tham so:
            duong_dan: Duong dan toi tep Excel (.xlsx, .xls).
            dong_nam: Chi so dong chua thong tin nam (mac dinh 2).
            dong_nhom: Chi so dong chua phan nhom thu nhap (mac dinh 3).
            dong_bat_dau: Chi so dong bat dau du lieu dia phuong (mac dinh 4).

        Tra ve:
            None.

        Ngoai le:
            LoiNapDuLieuError: Khi chi so dong cau hinh khong hop le.
        """
        super().__init__(duong_dan)
        if dong_nam < 0 or dong_nhom <= dong_nam or dong_bat_dau <= dong_nhom:
            raise LoiNapDuLieuError(
                "Chi so dong tieu de Excel khong hop le "
                f"(dong_nam={dong_nam}, dong_nhom={dong_nhom}, dong_bat_dau={dong_bat_dau})"
            )
        self.dong_nam = dong_nam
        self.dong_nhom = dong_nhom
        self.dong_bat_dau = dong_bat_dau

    def nap(self) -> pd.DataFrame:
        """Doc bang Excel tieu de kep va chuyen ve dang chuan 4 cot.

        Tham so:
            Khong co.

        Tra ve:
            Bang du lieu gom ['Địa phương', 'Năm', 'Nhóm thu nhập', 'gia_tri'].

        Ngoai le:
            LoiNapDuLieuError: Khi tep loi, thieu dong hoac khong co ban ghi hop le.
        """
        if not self.duong_dan.exists() or not self.duong_dan.is_file():
            raise LoiNapDuLieuError(f"Khong tim thay tep du lieu tai {self.duong_dan}")
        try:
            tho = pd.read_excel(self.duong_dan, header=None)
        except Exception as err:
            raise LoiNapDuLieuError(
                f"Khong the doc tep Excel tai {self.duong_dan}: {err}"
            ) from err

        if len(tho) < self.dong_bat_dau + 1:
            raise LoiNapDuLieuError(
                f"Tep Excel tai {self.duong_dan} qua ngan ({len(tho)} dong), "
                f"can toi thieu {self.dong_bat_dau + 1} dong"
            )

        hang_nam = tho.iloc[self.dong_nam].ffill()
        hang_nhom = tho.iloc[self.dong_nhom]

        ban_ghi: list[dict[str, object]] = []
        for idx in range(self.dong_bat_dau, len(tho)):
            dong = tho.iloc[idx]
            dia_phuong = dong.iloc[0]
            if pd.isna(dia_phuong) or str(dia_phuong).strip() == "":
                continue
            # Bo qua cac dong ghi chu/nguon o cuoi bang (toan bo o gia tri deu NaN)
            if dong.iloc[1:].isna().all():
                continue

            ten_dp = str(dia_phuong).strip()
            for col_idx in range(1, tho.shape[1]):
                nam_val = hang_nam.iloc[col_idx]
                nhom_val = hang_nhom.iloc[col_idx]
                if pd.isna(nam_val) or pd.isna(nhom_val):
                    continue
                val = pd.to_numeric(dong.iloc[col_idx], errors="coerce")
                ban_ghi.append(
                    {
                        "Địa phương": ten_dp,
                        "Năm": str(nam_val).strip(),
                        "Nhóm thu nhập": str(nhom_val).strip(),
                        "gia_tri": float(val) if pd.notna(val) else None,
                    }
                )

        if not ban_ghi:
            raise LoiNapDuLieuError(
                f"Khong trich xuat duoc du lieu hop le tu tep Excel {self.duong_dan}"
            )

        df = pd.DataFrame(ban_ghi)
        logger.info("Da nap Excel (%d dong, %d cot) tu %s", len(df), df.shape[1], self.duong_dan)
        return df


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Ham dieu phoi tu dong chon bo nap phu hop theo phan mo rong tep.

    Tham so:
        duong_dan: Duong dan toi tep du lieu (.csv, .json, .xlsx, .xls).

    Tra ve:
        Bang du lieu pandas DataFrame da duoc nap.

    Ngoai le:
        LoiNapDuLieuError: Khi dinh dang tep khong duoc ho tro hoac loi doc tep.
    """
    path = Path(duong_dan)
    duoi = path.suffix.lower()
    if duoi == ".csv":
        return NapCsv(path).nap()
    if duoi == ".json":
        return NapJsonStat(path).nap()
    if duoi in {".xlsx", ".xls"}:
        return NapExcel(path).nap()
    raise LoiNapDuLieuError(f"Dinh dang tep khong duoc ho tro: '{duoi}' ({path})")
