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

THU_MUC_GOC = Path(__file__).resolve().parent
THU_MUC_SRC = THU_MUC_GOC / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

from ten_goi.bieu_do import BoVeBieuDo
from ten_goi.cau_hinh import CauHinh
from ten_goi.lam_sach import BoHopNhatDuLieu, BoLamSachBatDongSan
from ten_goi.lop_co_so import LoiDuLieuError, LoiNapDuLieuError
from ten_goi.nap import nap_du_lieu
from ten_goi.phan_tich import BoPhanTich

CAC_GIAI_DOAN = ("nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca")


def thiet_lap_nhat_ky(duong_dan_log: Path) -> logging.Logger:
    """Cau hinh he thong ghi nhat ky vao tep ket_qua/nhat_ky.log.

    Tham so:
        duong_dan_log: duong dan tep nhat ky.

    Tra ve:
        Doi tuong Logger da gan FileHandler UTF-8.

    Ngoai le:
        Khong co.
    """
    duong_dan_log.parent.mkdir(parents=True, exist_ok=True)
    bo_ghi = logging.getLogger()
    bo_ghi.setLevel(logging.INFO)
    for handler in list(bo_ghi.handlers):
        bo_ghi.removeHandler(handler)
        handler.close()

    bo_xu_ly_tep = logging.FileHandler(duong_dan_log, mode="w", encoding="utf-8")
    dinh_dang = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    bo_xu_ly_tep.setFormatter(dinh_dang)
    bo_ghi.addHandler(bo_xu_ly_tep)
    return logging.getLogger("chay")


def chay_giai_doan_nap(
    cau_hinh: CauHinh, log: logging.Logger
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Thuc thi giai doan nap du lieu tu 3 tep tho trong data/raw/.

    Tham so:
        cau_hinh: doi tuong CauHinh cua du an.
        log: doi tuong Logger ghi nhat ky.

    Tra ve:
        Bo ba DataFrame: (df_bds_tho, df_nguon_thu, df_nhom_thu_nhap).

    Ngoai le:
        LoiNapDuLieuError: khi mot tep tho khong doc duoc.
    """
    log.info("Bat dau giai doan: nap")
    dd_bds = cau_hinh.lay_duong_dan("raw_bds")
    dd_json = cau_hinh.lay_duong_dan("raw_nguon_thu")
    dd_xlsx = cau_hinh.lay_duong_dan("raw_nhom_thu_nhap")

    df_bds = nap_du_lieu(dd_bds)
    df_json = nap_du_lieu(dd_json)
    df_xlsx = nap_du_lieu(dd_xlsx)

    log.info(
        "Hoan tat nap: bds=%d dong (%s), json=%d dong (%s), excel=%d dong (%s)",
        len(df_bds),
        dd_bds.as_posix(),
        len(df_json),
        dd_json.as_posix(),
        len(df_xlsx),
        dd_xlsx.as_posix(),
    )
    return df_bds, df_json, df_xlsx


def chay_giai_doan_lam_sach(
    cau_hinh: CauHinh,
    log: logging.Logger,
    du_lieu_nap: tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame] | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, object]]:
    """Thuc thi giai doan lam sach, chuan hoa dia ban va hop nhat du lieu GSO.

    Tham so:
        cau_hinh: doi tuong CauHinh cua du an.
        log: doi tuong Logger ghi nhat ky.
        du_lieu_nap: bo ba DataFrame tho neu da nap san o buoc truoc.

    Tra ve:
        Bo ba: (df_phan_tich, df_thu_nhap_nam, thong_tin_lam_sach).

    Ngoai le:
        LoiDuLieuError: khi du lieu dau vao sai cau truc hoac rong.
    """
    log.info("Bat dau giai doan: lam-sach")
    if du_lieu_nap is None:
        df_bds_tho, df_json, df_xlsx = chay_giai_doan_nap(cau_hinh, log)
    else:
        df_bds_tho, df_json, df_xlsx = du_lieu_nap

    bo_lam_sach = BoLamSachBatDongSan(cau_hinh)
    df_bds_sach = bo_lam_sach.xu_ly(df_bds_tho)
    thong_ke = bo_lam_sach.thong_ke
    chi_tiet = bo_lam_sach.chi_tiet_loai

    dd_interim_bds = cau_hinh.lay_duong_dan("interim_bds_sach")
    dd_interim_bds.parent.mkdir(parents=True, exist_ok=True)
    df_bds_sach.to_csv(dd_interim_bds, index=False, encoding="utf-8")

    bo_hop_nhat = BoHopNhatDuLieu(cau_hinh)
    df_hop_nhat, df_gso_nam = bo_hop_nhat.hop_nhat_tat_ca(
        df_bds_sach, df_json, df_xlsx
    )

    dd_interim_gso = cau_hinh.lay_duong_dan("interim_gso_hop_nhat")
    dd_interim_gso.parent.mkdir(parents=True, exist_ok=True)
    df_gso_nam.to_csv(dd_interim_gso, index=False, encoding="utf-8")

    dd_proc_bds = cau_hinh.lay_duong_dan("processed_du_lieu_sach")
    dd_proc_gso = cau_hinh.lay_duong_dan("processed_thu_nhap_nam")
    dd_proc_bds.parent.mkdir(parents=True, exist_ok=True)
    df_hop_nhat.to_csv(dd_proc_bds, index=False, encoding="utf-8")
    df_gso_nam.to_csv(dd_proc_gso, index=False, encoding="utf-8")

    meta_lam_sach: dict[str, object] = {
        "so_dong_tho": int(len(df_bds_tho)),
        "so_dong_sach": int(len(df_hop_nhat)),
        "thong_ke_lam_sach": thong_ke,
        "chi_tiet_loai": chi_tiet,
        "khong_khop_khoa_gso": int(bo_hop_nhat.so_dong_khong_khop),
    }
    tep_meta = dd_interim_bds.parent / "thong_tin_lam_sach.json"
    tep_meta.write_text(
        json.dumps(meta_lam_sach, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    log.info(
        "Hoan tat lam-sach: vao=%d, ra=%d, bo_lam_sach=%s, thong_ke=%s",
        len(df_bds_tho),
        len(df_hop_nhat),
        repr(bo_lam_sach),
        thong_ke,
    )
    return df_hop_nhat, df_gso_nam, meta_lam_sach


def _doc_bang_da_xu_ly(cau_hinh: CauHinh) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Doc lai bang du lieu sach va chuoi thu nhap GSO tu data/processed/."""
    dd_proc_bds = cau_hinh.lay_duong_dan("processed_du_lieu_sach")
    dd_proc_gso = cau_hinh.lay_duong_dan("processed_thu_nhap_nam")
    if not dd_proc_bds.exists():
        raise LoiNapDuLieuError(
            f"Chua co du lieu sach tai {dd_proc_bds}. Hay chay --giai-doan lam-sach truoc."
        )
    df_bds = pd.read_csv(dd_proc_bds, encoding="utf-8")
    df_gso = (
        pd.read_csv(dd_proc_gso, encoding="utf-8")
        if dd_proc_gso.exists()
        else pd.DataFrame()
    )
    return df_bds, df_gso


def chay_giai_doan_phan_tich(
    cau_hinh: CauHinh,
    log: logging.Logger,
    df_phan_tich: pd.DataFrame | None = None,
    df_thu_nhap_nam: pd.DataFrame | None = None,
    meta_lam_sach: dict[str, object] | None = None,
) -> tuple[dict[str, object], list[Path]]:
    """Thuc thi giai doan phan tich, xuat bang CSV va tom_tat.json.

    Tham so:
        cau_hinh: doi tuong CauHinh cua du an.
        log: doi tuong Logger ghi nhat ky.
        df_phan_tich: bang du lieu sach da hop nhat (neu co san trong bo nho).
        df_thu_nhap_nam: bang chuoi thu nhap GSO 2010-2025.
        meta_lam_sach: thong tin thong ke tu giai doan lam-sach.

    Tra ve:
        Bo hai: (ket_qua_cau_hoi, danh_sach_tep_bang_csv).

    Ngoai le:
        LoiDuLieuError: khi thieu du lieu sach hoac loi phan tich.
    """
    log.info("Bat dau giai doan: phan-tich")
    if df_phan_tich is None or df_thu_nhap_nam is None:
        df_phan_tich, df_thu_nhap_nam = _doc_bang_da_xu_ly(cau_hinh)

    bo_pt = BoPhanTich(cau_hinh)
    bang_loai_kv = bo_pt.tong_hop(df_phan_tich, ["Property Type", "Khu_Vuc"])
    bang_quan_huyen = bo_pt.tong_hop(df_phan_tich, ["Quan_Huyen", "Khu_Vuc"])
    bang_5_nhom = bo_pt.tong_hop_5_nhom_thu_nhap(df_phan_tich)
    bang_4_muc = bo_pt.tong_hop_cac_muc_dien_tich(df_phan_tich)
    ket_qua = bo_pt.tra_loi_cau_hoi(df_phan_tich)

    thu_muc_bang = cau_hinh.lay_duong_dan("ket_qua_bang")
    thu_muc_bang.mkdir(parents=True, exist_ok=True)

    tep_b1 = thu_muc_bang / "b1_tong_hop_loai_hinh_khu_vuc.csv"
    tep_b2 = thu_muc_bang / "b2_tong_hop_theo_quan_huyen.csv"
    tep_b3 = thu_muc_bang / "b3_so_nam_theo_5_nhom_thu_nhap.csv"
    tep_b4 = thu_muc_bang / "b4_chuoi_thu_nhap_tphcm_2010_2025.csv"
    tep_b5 = thu_muc_bang / "b5_so_nam_theo_4_muc_dien_tich.csv"

    bang_loai_kv.to_csv(tep_b1, index=False, encoding="utf-8")
    bang_quan_huyen.to_csv(tep_b2, index=False, encoding="utf-8")
    bang_5_nhom.to_csv(tep_b3, index=False, encoding="utf-8")
    if not df_thu_nhap_nam.empty:
        df_thu_nhap_nam.to_csv(tep_b4, index=False, encoding="utf-8")
    bang_4_muc.to_csv(tep_b5, index=False, encoding="utf-8")

    cac_bang = [tep_b1, tep_b2, tep_b3]
    if tep_b4.exists():
        cac_bang.append(tep_b4)
    cac_bang.append(tep_b5)

    if meta_lam_sach is None:
        tep_meta = cau_hinh.lay_duong_dan("interim_bds_sach").parent / "thong_tin_lam_sach.json"
        if tep_meta.exists():
            meta_lam_sach = json.loads(tep_meta.read_text(encoding="utf-8"))
        else:
            meta_lam_sach = {
                "so_dong_tho": len(df_phan_tich),
                "so_dong_sach": len(df_phan_tich),
                "thong_ke_lam_sach": {
                    "gia_tri_thieu": 0,
                    "ban_ghi_trung": 0,
                    "kieu_sai": 0,
                    "danh_muc_chuan_hoa": 0,
                },
            }

    ghi_tom_tat(
        cau_hinh=cau_hinh,
        meta_lam_sach=meta_lam_sach,
        ket_qua=ket_qua,
        cac_hinh=[],
        cac_bang=cac_bang,
        thoi_gian_giay=0.0,
    )
    log.info(
        "Hoan tat phan-tich: bo_pt=%s, so_dong=%d, so_bang=%d",
        repr(bo_pt),
        len(bo_pt),
        len(cac_bang),
    )
    return ket_qua, cac_bang


def chay_giai_doan_bieu_do(
    cau_hinh: CauHinh,
    log: logging.Logger,
    df_phan_tich: pd.DataFrame | None = None,
    df_thu_nhap_nam: pd.DataFrame | None = None,
) -> list[Path]:
    """Thuc thi giai doan ve bieu do PNG vao ket_qua/hinh/.

    Tham so:
        cau_hinh: doi tuong CauHinh cua du an.
        log: doi tuong Logger ghi nhat ky.
        df_phan_tich: bang du lieu sach da hop nhat (tuy chon).
        df_thu_nhap_nam: bang chuoi thu nhap GSO 2010-2025 (tuy chon).

    Tra ve:
        Danh sach duong dan cac tep bieu do PNG da xuat.

    Ngoai le:
        LoiDuLieuError: khi thieu du lieu sach hoac loi ve bieu do.
    """
    log.info("Bat dau giai doan: bieu-do")
    if df_phan_tich is None or df_thu_nhap_nam is None:
        df_phan_tich, df_thu_nhap_nam = _doc_bang_da_xu_ly(cau_hinh)

    thu_muc_hinh = cau_hinh.lay_duong_dan("ket_qua_hinh")
    bo_ve = BoVeBieuDo(cau_hinh)
    cac_hinh = bo_ve.ve_tat_ca(df_phan_tich, thu_muc_hinh, df_thu_nhap_nam)
    log.info("Hoan tat bieu-do: bo_ve=%s, so_hinh=%d", repr(bo_ve), len(bo_ve))
    return cac_hinh


def ghi_tom_tat(
    cau_hinh: CauHinh,
    meta_lam_sach: dict[str, object],
    ket_qua: dict[str, object],
    cac_hinh: list[Path],
    cac_bang: list[Path],
    thoi_gian_giay: float,
) -> Path:
    """Ghi tep ket_qua/tom_tat.json theo dung khuon khoa bat buoc o Muc 5.4.

    Tham so:
        cau_hinh: doi tuong CauHinh cua du an.
        meta_lam_sach: tu dien so_dong_tho, so_dong_sach va thong_ke_lam_sach.
        ket_qua: tu dien cac so lieu tra loi cau hoi.
        cac_hinh: danh sach duong dan tep hinh anh PNG.
        cac_bang: danh sach duong dan tep bang CSV.
        thoi_gian_giay: tong thoi gian chay tinh bang giay.

    Tra ve:
        Duong dan tep ket_qua/tom_tat.json da ghi.

    Ngoai le:
        Khong co.
    """
    du_an = cau_hinh["du_an"]
    tom_tat = {
        "nhom": str(du_an["nhom"]),
        "thanh_vien": [str(tv) for tv in du_an["thanh_vien"]],
        "cau_hoi": str(du_an["cau_hoi"]),
        "nguon_du_lieu": [
            {
                "ten": "Tin dang bat dong san TP.HCM 2025",
                "loai": "csv",
                "duong_dan": cau_hinh.lay_duong_dan("raw_bds").as_posix(),
            },
            {
                "ten": "Thu nhap binh quan theo nguon thu GSO (V14.28)",
                "loai": "json",
                "duong_dan": cau_hinh.lay_duong_dan("raw_nguon_thu").as_posix(),
            },
            {
                "ten": "Thu nhap binh quan theo 5 nhom GSO (V14.30)",
                "loai": "xlsx",
                "duong_dan": cau_hinh.lay_duong_dan("raw_nhom_thu_nhap").as_posix(),
            },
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
    dd_tom_tat.write_text(
        json.dumps(tom_tat, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return dd_tom_tat


def phan_tich_tham_so(argv: list[str] | None = None) -> argparse.Namespace:
    """Phan tich tham so dong lenh cho chay.py bang argparse.

    Tham so:
        argv: danh sach tham so dong lenh (mac dinh None lay tu sys.argv).

    Tra ve:
        Doi tuong argparse.Namespace gom giai_doan va cau_hinh.

    Ngoai le:
        SystemExit: khi tham so --giai-doan khong nam trong danh sach cho phep.
    """
    bo_doc = argparse.ArgumentParser(
        description="Chuong trinh phan tich tuong quan gia nha va thu nhap TP.HCM"
    )
    bo_doc.add_argument(
        "--giai-doan",
        required=True,
        choices=CAC_GIAI_DOAN,
        help="Giai doan can chay: nap, lam-sach, phan-tich, bieu-do hoac tat-ca.",
    )
    bo_doc.add_argument(
        "--cau-hinh",
        default="cau_hinh.yaml",
        help="Duong dan toi tep cau hinh YAML (mac dinh: cau_hinh.yaml).",
    )
    return bo_doc.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Diem vao chinh dieu phoi cac giai doan cua du an.

    Tham so:
        argv: danh sach tham so dong lenh (tuy chon).

    Tra ve:
        Ma thoat 0 neu thanh cong, khac 0 neu co loi.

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
        log.info(
            "Khoi dong chay.py voi cau_hinh=%s, giai_doan=%s",
            repr(cau_hinh),
            tham_so.giai_doan,
        )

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
                du_lieu_tt = json.loads(dd_tom_tat.read_text(encoding="utf-8"))
                du_lieu_tt["hinh"] = [p.as_posix() for p in cac_hinh]
                du_lieu_tt["thoi_gian_chay_giay"] = round(time.perf_counter() - bat_dau, 2)
                dd_tom_tat.write_text(
                    json.dumps(du_lieu_tt, ensure_ascii=False, indent=2),
                    encoding="utf-8",
                )
            print("[xong] bieu-do")
        elif giai_doan == "tat-ca":
            du_lieu_nap = chay_giai_doan_nap(cau_hinh, log)
            print("[xong] nap")
            df_pt, df_gso, meta = chay_giai_doan_lam_sach(cau_hinh, log, du_lieu_nap)
            print("[xong] lam-sach")
            ket_qua, cac_bang = chay_giai_doan_phan_tich(
                cau_hinh, log, df_pt, df_gso, meta
            )
            print("[xong] phan-tich")
            cac_hinh = chay_giai_doan_bieu_do(cau_hinh, log, df_pt, df_gso)
            print("[xong] bieu-do")
            tong_thoi_gian = time.perf_counter() - bat_dau
            ghi_tom_tat(
                cau_hinh=cau_hinh,
                meta_lam_sach=meta,
                ket_qua=ket_qua,
                cac_hinh=cac_hinh,
                cac_bang=cac_bang,
                thoi_gian_giay=tong_thoi_gian,
            )
            log.info("Hoan tat toan bo chuong trinh trong %.2f giay.", tong_thoi_gian)
        return 0
    except LoiDuLieuError as err:
        if log is not None:
            log.error("Loi xu ly du lieu: %s", err)
        print(f"[loi] {err}", file=sys.stderr)
        return 1
    except Exception as err:
        if log is not None:
            log.error("Loi he thong khong mong doi: %s", err)
        print(f"[loi] Da xay ra loi trong qua trinh chay: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
