"""Cac lop va ham ve bieu do ket qua (PNG, >= 150 dpi, khong dung plt.show())."""

import logging
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .phan_tich import BoPhanTich

logger = logging.getLogger(__name__)


class BoVeBieuDo:
    """Lop dung va xuat cac bieu do phuc vu tung ve cua cau hoi phan tich."""

    def __init__(
        self,
        cau_hinh: CauHinh | None = None,
        bo_phan_tich: BoPhanTich | None = None,
    ) -> None:
        """Khoi tao bo ve bieu do voi cau hinh va bo phan tich (quan he chua).

        Tham so:
            cau_hinh: doi tuong CauHinh chua dpi, mau sac va font chu.
            bo_phan_tich: doi tuong BoPhanTich dung de tinh so lieu cho bieu do.

        Tra ve:
            None.

        Ngoai le:
            LoiCauHinhError: khi cau hinh mac dinh khong hop le.
        """
        self._cau_hinh = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()
        self._bo_phan_tich = (
            bo_phan_tich if bo_phan_tich is not None else BoPhanTich(self._cau_hinh)
        )
        self._cac_tep_da_xuat: list[Path] = []

    @property
    def cau_hinh(self) -> CauHinh:
        """Tra ve doi tuong CauHinh dang su dung.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong CauHinh cua bo ve bieu do.

        Ngoai le:
            Khong co.
        """
        return self._cau_hinh

    def __len__(self) -> int:
        """Tra ve so luong bieu do da xuat o lan ve gan nhat.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen so tep PNG da tao.

        Ngoai le:
            Khong co.
        """
        return len(self._cac_tep_da_xuat)

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien doi tuong BoVeBieuDo.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta dpi va so bieu do da xuat.

        Ngoai le:
            Khong co.
        """
        dpi = self._cau_hinh["bieu_do"]["dpi"]
        return f"BoVeBieuDo(dpi={dpi}, so_hinh={len(self._cac_tep_da_xuat)})"

    @staticmethod
    def thiet_lap_phong_chu(ten_font: str = "DejaVu Sans") -> None:
        """Chon backend Agg (khong mo cua so) va font chu ho tro tieng Viet.

        Tham so:
            ten_font: ten ho font su dung.

        Tra ve:
            None.

        Ngoai le:
            Khong co.
        """
        plt.switch_backend("Agg")
        plt.rcParams["font.family"] = ten_font
        plt.rcParams["axes.unicode_minus"] = False

    def _luu_hinh(self, fig: plt.Figure, duong_dan: Path) -> Path:
        """Luu Figure ra PNG theo dpi cau hinh roi dong figure."""
        dpi = int(self._cau_hinh["bieu_do"]["dpi"])
        fig.tight_layout()
        fig.savefig(duong_dan, dpi=dpi, bbox_inches="tight")
        plt.close(fig)
        logger.info("Da xuat bieu do: %s (dpi=%d)", duong_dan.as_posix(), dpi)
        return duong_dan

    def _nhan_nam_thu_nhap(self, df: pd.DataFrame) -> str:
        """Tra ve chuoi ghi chu nam thu nhap tham chieu de dua vao tieu de."""
        if "Nam_Thu_Nhap" in df.columns and df["Nam_Thu_Nhap"].notna().any():
            return f"thu nhập GSO {int(df['Nam_Thu_Nhap'].iloc[0])}"
        return "thu nhập GSO"

    def _ve_h1_pir_loai_hinh_khu_vuc(self, df: pd.DataFrame, thu_muc: Path) -> Path:
        """Bieu do 1: so nam thu nhap (gia trung vi) theo loai hinh x khu vuc, kem P25-P75."""
        bang = self._bo_phan_tich.tong_hop(df, ["Property Type", "Khu_Vuc"])
        pv_cfg = self._cau_hinh["pham_vi_dia_ly"]
        bd_cfg = self._cau_hinh["bieu_do"]
        cac_kv = [pv_cfg["khu_vuc_noi_thanh"], pv_cfg["khu_vuc_ngoai_thanh"]]
        mau = {cac_kv[0]: bd_cfg["mau_noi_thanh"], cac_kv[1]: bd_cfg["mau_ngoai_thanh"]}
        cac_loai = [
            lh for lh in self._cau_hinh["lam_sach"]["loai_hinh_phan_tich"]
            if lh in set(bang["Property Type"])
        ]

        fig, ax = plt.subplots(figsize=(9.5, 5.6))
        x = np.arange(len(cac_loai))
        rong = 0.36
        for i, kv in enumerate(cac_kv):
            con = bang[bang["Khu_Vuc"] == kv].set_index("Property Type").reindex(cac_loai)
            giua = con["pir_tong_gia_nam"].to_numpy(dtype=float)
            duoi = giua - con["pir_tong_gia_p25_nam"].to_numpy(dtype=float)
            tren = con["pir_tong_gia_p75_nam"].to_numpy(dtype=float) - giua
            vi_tri = x + (i - 0.5) * rong
            ax.bar(vi_tri, np.nan_to_num(giua), rong, color=mau[kv], label=kv,
                   yerr=[np.nan_to_num(duoi), np.nan_to_num(tren)], capsize=4,
                   error_kw={"elinewidth": 1, "ecolor": "#333333"})
            for xi, gt, n, du in zip(vi_tri, giua, con["so_tin"], con["du_mau"], strict=True):
                nhan = f"{gt:.1f}\nn={int(n)}" if np.isfinite(gt) else "n=0"
                if np.isfinite(gt) and not bool(du):
                    nhan += "\n(ít mẫu)"
                ax.text(xi, 0.5, nhan, ha="center", va="bottom", fontsize=8.5,
                        color="white" if np.isfinite(gt) and gt > 3 else "#222222")

        ax.set_xticks(x)
        ax.set_xticklabels(cac_loai)
        ax.set_ylim(bottom=0)
        ax.set_xlabel("Loại hình bất động sản (Đất là thị trường bổ trợ)")
        ax.set_ylabel("Giá chào bán trung vị / thu nhập năm (năm)")
        ax.set_title(
            "Giá chào bán trung vị quy ra năm thu nhập bình quân đầu người\n"
            f"theo loại hình và khu vực (tin 9/2025, {self._nhan_nam_thu_nhap(df)}; "
            "vạch = P25–P75)",
            fontsize=11,
        )
        ax.grid(axis="y", linestyle="--", alpha=0.4)
        ax.set_axisbelow(True)
        ax.legend(title="Khu vực (địa giới trước 7/2025)")
        return self._luu_hinh(fig, thu_muc / "h1_pir_theo_loai_hinh_khu_vuc.png")

    def _ve_h2_don_gia_quan_huyen(self, df: pd.DataFrame, thu_muc: Path) -> Path:
        """Bieu do 2: don gia trung vi theo quan/huyen trong mot loai hinh (nhom du mau)."""
        pt_cfg = self._cau_hinh["phan_tich"]
        pv_cfg = self._cau_hinh["pham_vi_dia_ly"]
        bd_cfg = self._cau_hinh["bieu_do"]
        loai = pt_cfg["loai_hinh_xep_hang_quan_huyen"]
        con = df[df["Property Type"] == loai]
        bang = self._bo_phan_tich.tong_hop(con if not con.empty else df,
                                           ["Quan_Huyen", "Khu_Vuc"])
        bang = bang[bang["so_tin"] > 0]
        du = bang[bang["du_mau"]]
        bang = (du if not du.empty else bang).sort_values("don_gia_trung_vi_trieu_m2")

        mau = [bd_cfg["mau_noi_thanh"] if kv == pv_cfg["khu_vuc_noi_thanh"]
               else bd_cfg["mau_ngoai_thanh"] for kv in bang["Khu_Vuc"]]
        giua = bang["don_gia_trung_vi_trieu_m2"].to_numpy(dtype=float)
        fig, ax = plt.subplots(figsize=(10, max(4.5, 0.36 * len(bang) + 1.8)))
        y = np.arange(len(bang))
        ax.barh(y, giua, color=mau,
                xerr=[giua - bang["don_gia_p25_trieu_m2"].to_numpy(dtype=float),
                      bang["don_gia_p75_trieu_m2"].to_numpy(dtype=float) - giua],
                capsize=3, error_kw={"elinewidth": 0.9, "ecolor": "#444444"})
        ax.set_yticks(y)
        ax.set_yticklabels([f"{q} (n={n})" for q, n in zip(bang["Quan_Huyen"],
                                                           bang["so_tin"], strict=True)])
        ax.set_xlim(left=0)
        ax.set_xlabel("Đơn giá chào bán trung vị (triệu đồng/m²); vạch = P25–P75")
        ax.set_ylabel("Quận/huyện (địa giới trước 7/2025)")
        ax.set_title(
            f"Đơn giá chào bán {loai.lower()} theo quận/huyện "
            f"(chỉ nhóm ≥ {int(pt_cfg['so_mau_toi_thieu'])} tin)",
            fontsize=11,
        )
        ax.grid(axis="x", linestyle="--", alpha=0.4)
        ax.set_axisbelow(True)
        ax.legend(handles=[
            Patch(color=bd_cfg["mau_noi_thanh"], label=pv_cfg["khu_vuc_noi_thanh"]),
            Patch(color=bd_cfg["mau_ngoai_thanh"], label=pv_cfg["khu_vuc_ngoai_thanh"]),
        ], title="Khu vực", loc="lower right")
        return self._luu_hinh(fig, thu_muc / "h2_don_gia_theo_quan_huyen.png")

    def _ve_h3_nhom_thu_nhap(self, df: pd.DataFrame, thu_muc: Path) -> Path:
        """Bieu do 3: so nam thu nhap (gia trung vi) theo 5 nhom thu nhap va loai hinh."""
        bang = self._bo_phan_tich.tong_hop_nhom_thu_nhap(df)
        bd_cfg = self._cau_hinh["bieu_do"]
        pt_cfg = self._cau_hinh["phan_tich"]
        mau = {lh: bd_cfg.get(f"mau_{ma}", "#777777")
               for lh, ma in pt_cfg["ma_loai_hinh"].items()}
        cac_nhom = [*pt_cfg["cac_nhom_thu_nhap"], pt_cfg["cot_thu_nhap_binh_quan"]]
        cac_loai = [lh for lh in self._cau_hinh["lam_sach"]["loai_hinh_phan_tich"]
                    if lh in set(bang["Property Type"])]

        fig, ax = plt.subplots(figsize=(10.5, 5.6))
        x = np.arange(len(cac_nhom))
        rong = 0.8 / max(len(cac_loai), 1)
        for i, lh in enumerate(cac_loai):
            con = bang[bang["Property Type"] == lh].set_index("nhom_thu_nhap").reindex(cac_nhom)
            gt = con["pir_tong_gia_nam"].to_numpy(dtype=float)
            vi_tri = x + (i - (len(cac_loai) - 1) / 2) * rong
            ax.bar(vi_tri, gt, rong, color=mau.get(lh, "#777777"), label=lh)
            for xi, v in zip(vi_tri, gt, strict=True):
                ax.text(xi, v, f"{v:.0f}", ha="center", va="bottom", fontsize=8)
        nhan_x = []
        for nhom in cac_nhom:
            y = float(bang.loc[bang["nhom_thu_nhap"] == nhom, "thu_nhap_thang_trieu"].iloc[0])
            nhan_x.append(f"{nhom}\n{y:.2f} tr/tháng")
        ax.set_xticks(x)
        ax.set_xticklabels(nhan_x, fontsize=9)
        ax.set_ylim(bottom=0)
        ax.set_xlabel("Nhóm thu nhập bình quân đầu người (Nhóm 1 thấp nhất, Nhóm 5 cao nhất)")
        ax.set_ylabel("Giá chào bán trung vị / thu nhập năm của nhóm (năm)")
        ax.set_title(
            "Số năm thu nhập tương đương giá chào bán trung vị theo nhóm thu nhập\n"
            f"({self._nhan_nam_thu_nhap(df)}; thu nhập đầu người, không phải lương)",
            fontsize=11,
        )
        ax.grid(axis="y", linestyle="--", alpha=0.4)
        ax.set_axisbelow(True)
        ax.legend(title="Loại hình")
        return self._luu_hinh(fig, thu_muc / "h3_pir_theo_nhom_thu_nhap.png")

    def _ve_h4_chuoi_thu_nhap(
        self, df: pd.DataFrame, thu_muc: Path, df_thu_nhap_nam: pd.DataFrame | None
    ) -> Path:
        """Bieu do 4: chuoi thu nhap GSO (neu co), danh dau nam tham chieu va nam so bo."""
        pt_cfg = self._cau_hinh["phan_tich"]
        he_so = float(pt_cfg["he_so_quy_doi_trieu"])
        fig, ax = plt.subplots(figsize=(10, 5.4))
        if df_thu_nhap_nam is not None and not df_thu_nhap_nam.empty:
            gso = df_thu_nhap_nam.sort_values("Năm")
            nam = gso["Năm"].to_numpy(dtype=int)
            cac_duong = [
                (pt_cfg["cac_nhom_thu_nhap"][-1], "#C0392B", "o"),
                (pt_cfg["cot_thu_nhap_binh_quan"], "#1F5A8A", "s"),
                (pt_cfg["cac_nhom_thu_nhap"][0], "#D97724", "d"),
            ]
            for cot, mau, ky_hieu in cac_duong:
                if cot in gso.columns:
                    ax.plot(nam, gso[cot].to_numpy(dtype=float) / he_so, marker=ky_hieu,
                            color=mau, linewidth=2, label=cot)
            nam_tc = int(pt_cfg["nam_thu_nhap_tham_chieu"])
            ax.axvline(nam_tc, color="#2E8B57", linestyle="--",
                       label=f"Năm tham chiếu PIR ({nam_tc})")
            so_bo = gso.loc[gso.get("Trang_Thai", pd.Series(dtype=str)) == "Sơ bộ", "Năm"]
            for nam_sb in so_bo:
                ax.axvspan(nam_sb - 0.4, nam_sb + 0.4, color="#BBBBBB", alpha=0.4)
            if not so_bo.empty:
                ax.plot([], [], color="#BBBBBB", linewidth=8, alpha=0.4,
                        label="Sơ bộ, chưa xác minh địa giới (không dùng)")
            ax.set_xticks(nam)
            ax.tick_params(axis="x", rotation=45)
            ax.set_xlabel("Năm khảo sát mức sống (GSO)")
            ax.set_ylabel("Thu nhập bình quân đầu người (triệu đồng/tháng)")
            ax.set_title("Thu nhập bình quân đầu người một tháng tại TP.HCM, giá hiện hành",
                         fontsize=11)
            ax.set_ylim(bottom=0)
            ten_tep = "h4_chuoi_thu_nhap_gso.png"
        else:
            bang = self._bo_phan_tich.tong_hop(df, ["Property Type"])
            y = np.arange(len(bang))
            ax.hlines(y, bang["pir_tong_gia_p25_nam"], bang["pir_tong_gia_p75_nam"],
                      color="#1F5A8A", linewidth=5, label="P25–P75")
            ax.scatter(bang["pir_tong_gia_nam"], y, color="#C0392B", s=70, zorder=3,
                       label="Trung vị")
            ax.set_yticks(y)
            ax.set_yticklabels(bang["Property Type"])
            ax.set_xlabel("Giá chào bán / thu nhập năm (năm)")
            ax.set_ylabel("Loại hình bất động sản")
            ax.set_title("Phân bố số năm thu nhập tương đương theo loại hình", fontsize=11)
            ax.set_xlim(left=0)
            ten_tep = "h4_phan_bo_pir_loai_hinh.png"
        ax.grid(linestyle="--", alpha=0.4)
        ax.legend(loc="upper left", fontsize=9)
        return self._luu_hinh(fig, thu_muc / ten_tep)

    def ve_tat_ca(
        self,
        df: pd.DataFrame,
        thu_muc_ra: str | Path,
        df_thu_nhap_nam: pd.DataFrame | None = None,
    ) -> list[Path]:
        """Ve va luu toan bo bieu do PNG vao thu_muc_ra.

        Tham so:
            df: bang du lieu sach da hop nhat thu nhap.
            thu_muc_ra: thu muc luu cac tep PNG.
            df_thu_nhap_nam: bang chuoi thu nhap GSO theo nam (tuy chon).

        Tra ve:
            Danh sach Path cac tep PNG da tao.

        Ngoai le:
            ThieuCotError: khi df thieu cot bat buoc.
            DuLieuRongError: khi df rong hoac cot gia/thu nhap toan NaN.
        """
        du_lieu = self._bo_phan_tich.chuan_bi_du_lieu(df)
        self.thiet_lap_phong_chu(self._cau_hinh["bieu_do"]["font_chinh"])
        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)

        cac_hinh = [
            self._ve_h1_pir_loai_hinh_khu_vuc(du_lieu, thu_muc),
            self._ve_h2_don_gia_quan_huyen(du_lieu, thu_muc),
        ]
        cac_nhom = self._cau_hinh["phan_tich"]["cac_nhom_thu_nhap"]
        if all(c in du_lieu.columns for c in cac_nhom):
            cac_hinh.append(self._ve_h3_nhom_thu_nhap(du_lieu, thu_muc))
        cac_hinh.append(self._ve_h4_chuoi_thu_nhap(du_lieu, thu_muc, df_thu_nhap_nam))
        self._cac_tep_da_xuat = cac_hinh
        return cac_hinh


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve cac bieu do ket qua va luu dinh dang PNG vao thu_muc_ra.

    Tham so:
        df: bang du lieu sach da hop nhat thu nhap.
        thu_muc_ra: thu muc luu cac tep PNG.

    Tra ve:
        Danh sach duong dan cac tep PNG da xuat.

    Ngoai le:
        ThieuCotError: khi bang thieu cot bat buoc.
        DuLieuRongError: khi bang rong hoac cot bat buoc toan NaN.
    """
    return BoVeBieuDo().ve_tat_ca(df, thu_muc_ra)
