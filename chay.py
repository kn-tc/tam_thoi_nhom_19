"""Diem vao duy nhat cua chuong trinh: python chay.py --giai-doan <ten> --cau-hinh <tep>."""

import argparse
import json
import logging
from pathlib import Path
import platform
import random
import sys
import time

import numpy as np
import pandas as pd

THU_MUC_SRC = Path(__file__).resolve().parent / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

from ten_goi.bieu_do import BoVeBieuDo  # noqa: E402
from ten_goi.cau_hinh import CauHinh  # noqa: E402
from ten_goi.lam_sach import BoHopNhatDuLieu, BoLamSachBatDongSan  # noqa: E402
from ten_goi.lop_co_so import LoiDuLieuError, LoiNapDuLieuError  # noqa: E402
from ten_goi.nap import nap_du_lieu  # noqa: E402
from ten_goi.phan_tich import BoPhanTich  # noqa: E402

CAC_GIAI_DOAN = ("nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca")
DINH_DANG_SO_CSV = "%.4f"


def thiet_lap_nhat_ky(duong_dan_log: Path) -> logging.Logger:
    """Cau hinh logging ghi vao tep nhat ky (ghi de moi lan chay).

    Tham so:
        duong_dan_log: duong dan tep nhat ky.

    Tra ve:
        Logger 'chay' da gan FileHandler UTF-8.

    Ngoai le:
        Khong co.
    """
    duong_dan_log.parent.mkdir(parents=True, exist_ok=True)
    goc = logging.getLogger()
    goc.setLevel(logging.INFO)
    for handler in list(goc.handlers):
        goc.removeHandler(handler)
        handler.close()
    bo_xu_ly = logging.FileHandler(duong_dan_log, mode="w", encoding="utf-8")
    bo_xu_ly.setFormatter(logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
    ))
    goc.addHandler(bo_xu_ly)
    return logging.getLogger("chay")


def chay_giai_doan_nap(
    cau_hinh: CauHinh, log: logging.Logger
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Nap 3 tep tho trong data/raw/.

    Tham so:
        cau_hinh: doi tuong CauHinh cua du an.
        log: logger ghi nhat ky.

    Tra ve:
        Bo ba DataFrame: (tin dang, thu nhap theo nguon thu, thu nhap theo nhom).

    Ngoai le:
        LoiNapDuLieuError: khi mot tep tho khong doc duoc.
    """
    log.info("Bat dau giai doan: nap")
    ket_qua = []
    for khoa in ("raw_bds", "raw_nguon_thu", "raw_nhom_thu_nhap"):
        duong_dan = cau_hinh.lay_duong_dan(khoa)
        df = nap_du_lieu(duong_dan)
        log.info("nap | tep=%s | so_dong=%d | so_cot=%d", duong_dan.as_posix(), *df.shape)
        ket_qua.append(df)
    return ket_qua[0], ket_qua[1], ket_qua[2]


def chay_giai_doan_lam_sach(
    cau_hinh: CauHinh,
    log: logging.Logger,
    du_lieu_nap: tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame] | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, object]]:
    """Lam sach tin dang, loc dia gioi, hop nhat thu nhap GSO va ghi interim/processed.

    Tham so:
        cau_hinh: doi tuong CauHinh cua du an.
        log: logger ghi nhat ky.
        du_lieu_nap: bo ba DataFrame tho neu da nap o buoc truoc.

    Tra ve:
        Bo ba: (bang phan tich, bang thu nhap theo nam, thong tin lam sach).

    Ngoai le:
        LoiDuLieuError: khi du lieu sai cau truc, rong hoac hop nhat loi.
    """
    log.info("Bat dau giai doan: lam-sach")
    df_bds_tho, df_json, df_xlsx = (
        du_lieu_nap if du_lieu_nap is not None else chay_giai_doan_nap(cau_hinh, log)
    )
    bo_lam_sach = BoLamSachBatDongSan(cau_hinh)
    df_bds_sach = bo_lam_sach.xu_ly(df_bds_tho)

    bo_hop_nhat = BoHopNhatDuLieu(cau_hinh)
    df_hop_nhat, df_gso_nam = bo_hop_nhat.hop_nhat_tat_ca(df_bds_sach, df_json, df_xlsx)
    luong_loc = bo_lam_sach.luong_loc
    luong_loc.append({
        "buoc": "khong_khop_khoa_thu_nhap",
        "so_dong_vao": len(df_bds_sach),
        "so_dong_ra": len(df_hop_nhat),
        "so_dong_loai": len(df_bds_sach) - len(df_hop_nhat),
        "ly_do": "Province khong khop khoa GSO",
    })
    log.info("lam-sach | buoc=hop_nhat_gso | vao=%d | ra=%d | loai=%d",
             len(df_bds_sach), len(df_hop_nhat), bo_hop_nhat.so_dong_khong_khop)

    for khoa, bang in (
        ("interim_bds_sach", df_bds_sach),
        ("interim_gso_hop_nhat", df_gso_nam),
        ("processed_du_lieu_sach", df_hop_nhat),
        ("processed_thu_nhap_nam", df_gso_nam),
    ):
        duong_dan = cau_hinh.lay_duong_dan(khoa)
        duong_dan.parent.mkdir(parents=True, exist_ok=True)
        bang.to_csv(duong_dan, index=False, encoding="utf-8")

    meta: dict[str, object] = {
        "so_dong_tho": int(len(df_bds_tho)),
        "so_dong_sach": int(len(df_hop_nhat)),
        "thong_ke_lam_sach": bo_lam_sach.thong_ke,
        "luong_loc": luong_loc,
        "pham_vi_dia_ly": bo_lam_sach.bang_pham_vi.to_dict(orient="records"),
    }
    tep_meta = cau_hinh.lay_duong_dan("interim_thong_tin_lam_sach")
    tep_meta.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    log.info("Hoan tat lam-sach: vao=%d, ra=%d, %r, thong_ke=%s",
             len(df_bds_tho), len(df_hop_nhat), bo_lam_sach, bo_lam_sach.thong_ke)
    return df_hop_nhat, df_gso_nam, meta


def _doc_bang_da_xu_ly(cau_hinh: CauHinh) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Doc lai bang du lieu sach va chuoi thu nhap GSO tu data/processed/."""
    dd_bds = cau_hinh.lay_duong_dan("processed_du_lieu_sach")
    dd_gso = cau_hinh.lay_duong_dan("processed_thu_nhap_nam")
    for duong_dan in (dd_bds, dd_gso):
        if not duong_dan.exists():
            raise LoiNapDuLieuError(
                f"Chua co {duong_dan.as_posix()}. Hay chay --giai-doan lam-sach truoc."
            )
    return pd.read_csv(dd_bds, encoding="utf-8"), pd.read_csv(dd_gso, encoding="utf-8")


def _doc_thong_tin_lam_sach(cau_hinh: CauHinh) -> dict[str, object]:
    """Doc thong tin lam sach da ghi o giai doan lam-sach."""
    tep_meta = cau_hinh.lay_duong_dan("interim_thong_tin_lam_sach")
    if not tep_meta.exists():
        raise LoiNapDuLieuError(
            f"Chua co {tep_meta.as_posix()}. Hay chay --giai-doan lam-sach truoc."
        )
    return json.loads(tep_meta.read_text(encoding="utf-8"))


def chay_giai_doan_phan_tich(
    cau_hinh: CauHinh,
    log: logging.Logger,
    df_phan_tich: pd.DataFrame | None = None,
    df_thu_nhap_nam: pd.DataFrame | None = None,
    meta_lam_sach: dict[str, object] | None = None,
) -> tuple[dict[str, object], list[Path]]:
    """Tinh bang tong hop, ket qua cau hoi; ghi bang CSV va tom_tat.json.

    Tham so:
        cau_hinh: doi tuong CauHinh cua du an.
        log: logger ghi nhat ky.
        df_phan_tich: bang du lieu sach da hop nhat (neu co san trong bo nho).
        df_thu_nhap_nam: bang chuoi thu nhap GSO theo nam.
        meta_lam_sach: thong tin tu giai doan lam-sach.

    Tra ve:
        Bo hai: (ket qua cau hoi, danh sach tep bang CSV).

    Ngoai le:
        LoiDuLieuError: khi thieu du lieu sach hoac loi phan tich.
    """
    log.info("Bat dau giai doan: phan-tich")
    if df_phan_tich is None or df_thu_nhap_nam is None:
        df_phan_tich, df_thu_nhap_nam = _doc_bang_da_xu_ly(cau_hinh)
    if meta_lam_sach is None:
        meta_lam_sach = _doc_thong_tin_lam_sach(cau_hinh)

    bo_pt = BoPhanTich(cau_hinh)
    cac_bang = {
        "b1_chi_so_theo_loai_hinh_khu_vuc.csv":
            bo_pt.tong_hop(df_phan_tich, ["Property Type", "Khu_Vuc"]),
        "b2_chi_so_theo_quan_huyen_loai_hinh.csv":
            bo_pt.tong_hop(df_phan_tich, ["Quan_Huyen", "Khu_Vuc", "Property Type"]),
        "b3_chi_so_theo_nhom_thu_nhap.csv": bo_pt.tong_hop_nhom_thu_nhap(df_phan_tich),
        "b4_chuoi_thu_nhap_gso.csv": df_thu_nhap_nam,
        "b5_kich_ban_dien_tich.csv": bo_pt.tong_hop_kich_ban_dien_tich(df_phan_tich),
        "b6_luong_loc_du_lieu.csv": pd.DataFrame(meta_lam_sach["luong_loc"]),
        "b7_kiem_tra_pham_vi_dia_ly.csv": pd.DataFrame(meta_lam_sach["pham_vi_dia_ly"]),
    }
    ket_qua = bo_pt.tra_loi_cau_hoi(df_phan_tich)

    thu_muc_bang = cau_hinh.lay_duong_dan("ket_qua_bang")
    thu_muc_bang.mkdir(parents=True, exist_ok=True)
    duong_dan_bang: list[Path] = []
    for ten, bang in cac_bang.items():
        duong_dan = thu_muc_bang / ten
        bang.to_csv(duong_dan, index=False, encoding="utf-8", float_format=DINH_DANG_SO_CSV)
        duong_dan_bang.append(duong_dan)
        log.info("phan-tich | ghi bang %s | so_dong=%d", duong_dan.as_posix(), len(bang))

    ghi_tom_tat(cau_hinh, meta_lam_sach, ket_qua, [], duong_dan_bang, 0.0)
    log.info("Hoan tat phan-tich: %r, so_bang=%d", bo_pt, len(duong_dan_bang))
    return ket_qua, duong_dan_bang


def chay_giai_doan_bieu_do(
    cau_hinh: CauHinh,
    log: logging.Logger,
    df_phan_tich: pd.DataFrame | None = None,
    df_thu_nhap_nam: pd.DataFrame | None = None,
) -> list[Path]:
    """Ve bieu do PNG vao ket_qua/hinh/.

    Tham so:
        cau_hinh: doi tuong CauHinh cua du an.
        log: logger ghi nhat ky.
        df_phan_tich: bang du lieu sach da hop nhat (tuy chon).
        df_thu_nhap_nam: bang chuoi thu nhap GSO theo nam (tuy chon).

    Tra ve:
        Danh sach duong dan cac tep PNG.

    Ngoai le:
        LoiDuLieuError: khi thieu du lieu sach hoac loi ve bieu do.
    """
    log.info("Bat dau giai doan: bieu-do")
    if df_phan_tich is None or df_thu_nhap_nam is None:
        df_phan_tich, df_thu_nhap_nam = _doc_bang_da_xu_ly(cau_hinh)
    bo_ve = BoVeBieuDo(cau_hinh)
    cac_hinh = bo_ve.ve_tat_ca(
        df_phan_tich, cau_hinh.lay_duong_dan("ket_qua_hinh"), df_thu_nhap_nam
    )
    log.info("Hoan tat bieu-do: %r", bo_ve)
    return cac_hinh


def ghi_tom_tat(
    cau_hinh: CauHinh,
    meta_lam_sach: dict[str, object],
    ket_qua: dict[str, object],
    cac_hinh: list[Path],
    cac_bang: list[Path],
    thoi_gian_giay: float,
) -> Path:
    """Ghi ket_qua/tom_tat.json theo dung cac khoa cap ngoai cua muc 5.4.

    Tham so:
        cau_hinh: doi tuong CauHinh cua du an.
        meta_lam_sach: tu dien so_dong_tho, so_dong_sach va thong_ke_lam_sach.
        ket_qua: tu dien so lieu tra loi cau hoi.
        cac_hinh: danh sach tep PNG.
        cac_bang: danh sach tep CSV.
        thoi_gian_giay: tong thoi gian chay (giay).

    Tra ve:
        Duong dan tep tom_tat.json da ghi.

    Ngoai le:
        Khong co.
    """
    du_an = cau_hinh["du_an"]
    tom_tat = {
        "nhom": str(du_an["nhom"]),
        "thanh_vien": [str(tv) for tv in du_an["thanh_vien"]],
        "cau_hoi": str(du_an["cau_hoi"]),
        "nguon_du_lieu": [
            {"ten": nguon["ten"], "loai": nguon["loai"],
             "duong_dan": cau_hinh.lay_duong_dan(nguon["khoa_duong_dan"]).as_posix()}
            for nguon in cau_hinh["nguon_du_lieu"]
        ],
        "so_dong_tho": int(meta_lam_sach["so_dong_tho"]),
        "so_dong_sach": int(meta_lam_sach["so_dong_sach"]),
        "thong_ke_lam_sach": meta_lam_sach["thong_ke_lam_sach"],
        "ket_qua": ket_qua,
        "hinh": [p.as_posix() for p in cac_hinh],
        "bang": [p.as_posix() for p in cac_bang],
        "seed": cau_hinh.seed,
        "phien_ban_python": platform.python_version(),
        "thoi_gian_chay_giay": round(float(thoi_gian_giay), 2),
    }
    dd_tom_tat = cau_hinh.lay_duong_dan("tom_tat_json")
    dd_tom_tat.parent.mkdir(parents=True, exist_ok=True)
    dd_tom_tat.write_text(json.dumps(tom_tat, ensure_ascii=False, indent=2), encoding="utf-8")
    return dd_tom_tat


def phan_tich_tham_so(argv: list[str] | None = None) -> argparse.Namespace:
    """Phan tich tham so dong lenh bang argparse.

    Tham so:
        argv: danh sach tham so (mac dinh lay tu sys.argv).

    Tra ve:
        Namespace gom giai_doan va cau_hinh.

    Ngoai le:
        SystemExit: khi --giai-doan khong thuoc danh sach cho phep (ma thoat 2).
    """
    bo_doc = argparse.ArgumentParser(
        description="Phan tich kha nang tiep can nha o theo thu nhap tai TP.HCM"
    )
    bo_doc.add_argument("--giai-doan", required=True, choices=CAC_GIAI_DOAN,
                        help="nap, lam-sach, phan-tich, bieu-do hoac tat-ca.")
    bo_doc.add_argument("--cau-hinh", default="cau_hinh.yaml",
                        help="Tep cau hinh YAML (mac dinh: cau_hinh.yaml).")
    return bo_doc.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Dieu phoi cac giai doan; tra ma thoat 0 khi thanh cong, 1 khi loi.

    Tham so:
        argv: danh sach tham so dong lenh (tuy chon).

    Tra ve:
        Ma thoat cua chuong trinh.

    Ngoai le:
        Khong de ngoai le tran ra man hinh duoi dang truy vet.
    """
    bat_dau = time.perf_counter()
    tham_so = phan_tich_tham_so(argv)
    log: logging.Logger | None = None
    try:
        cau_hinh = CauHinh.tu_tep(tham_so.cau_hinh)
        random.seed(cau_hinh.seed)
        np.random.seed(cau_hinh.seed)
        log = thiet_lap_nhat_ky(cau_hinh.lay_duong_dan("nhat_ky_log"))
        log.info("Khoi dong: %r, giai_doan=%s", cau_hinh, tham_so.giai_doan)

        giai_doan = tham_so.giai_doan
        if giai_doan == "nap":
            chay_giai_doan_nap(cau_hinh, log)
            print("[xong] nap")
        elif giai_doan == "lam-sach":
            chay_giai_doan_lam_sach(cau_hinh, log)
            print("[xong] lam-sach")
        elif giai_doan == "phan-tich":
            chay_giai_doan_phan_tich(cau_hinh, log)
            print("[xong] phan-tich")
        elif giai_doan == "bieu-do":
            cac_hinh = chay_giai_doan_bieu_do(cau_hinh, log)
            dd_tom_tat = cau_hinh.lay_duong_dan("tom_tat_json")
            if dd_tom_tat.exists():
                tom_tat = json.loads(dd_tom_tat.read_text(encoding="utf-8"))
                tom_tat["hinh"] = [p.as_posix() for p in cac_hinh]
                dd_tom_tat.write_text(
                    json.dumps(tom_tat, ensure_ascii=False, indent=2), encoding="utf-8"
                )
            print("[xong] bieu-do")
        else:
            du_lieu_nap = chay_giai_doan_nap(cau_hinh, log)
            print("[xong] nap")
            df_pt, df_gso, meta = chay_giai_doan_lam_sach(cau_hinh, log, du_lieu_nap)
            print("[xong] lam-sach")
            ket_qua, cac_bang = chay_giai_doan_phan_tich(cau_hinh, log, df_pt, df_gso, meta)
            print("[xong] phan-tich")
            cac_hinh = chay_giai_doan_bieu_do(cau_hinh, log, df_pt, df_gso)
            print("[xong] bieu-do")
            tong = time.perf_counter() - bat_dau
            ghi_tom_tat(cau_hinh, meta, ket_qua, cac_hinh, cac_bang, tong)
            log.info("Hoan tat toan bo chuong trinh trong %.2f giay.", tong)
        return 0
    except LoiDuLieuError as err:
        if log is not None:
            log.error("Loi xu ly du lieu: %s", err)
        print(f"[loi] {err}", file=sys.stderr)
        return 1
    except Exception as err:  # Chan moi loi con lai de khong in truy vet ra man hinh.
        if log is not None:
            log.exception("Loi khong mong doi")
        print(f"[loi] {type(err).__name__}: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
