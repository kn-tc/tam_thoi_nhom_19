import logging
from pathlib import Path
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .phan_tich import BoPhanTich

logger = logging.getLogger(__name__)


class BoVeBieuDo:
    """Lop dung va xuat cac bieu do truc quan hoa phuc vu cau hoi phan tich."""

    def __init__(self, cau_hinh: CauHinh | None = None) -> None:
        """Khoi tao bo ve bieu do voi doi tuong cau hinh (quan he chua).

        Tham so:
            cau_hinh: doi tuong CauHinh chua dpi, mau sac va font chu.

        Tra ve:
            None.

        Ngoai le:
            LoiCauHinhError: khi cau hinh mac dinh khong hop le.
        """
        self._cau_hinh = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()
        self._bo_phan_tich = BoPhanTich(self._cau_hinh)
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
            So nguyen so tep bieu do PNG da tao.

        Ngoai le:
            Khong co.
        """
        return len(self._cac_tep_da_xuat)

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien doi tuong BoVeBieuDo.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta ten lop, dpi va so bieu do da xuat.

        Ngoai le:
            Khong co.
        """
        dpi = self._cau_hinh["bieu_do"]["dpi"]
        return f"BoVeBieuDo(dpi={dpi}, so_hinh={len(self._cac_tep_da_xuat)})"

    @staticmethod
    def thiet_lap_phong_chu(ten_font: str = "DejaVu Sans") -> None:
        """Thiet lap font chu ho tro tieng Viet va kieu hien thi sach cho matplotlib.

        Tham so:
            ten_font: ten ho font su dung (mac dinh 'DejaVu Sans').

        Tra ve:
            None.

        Ngoai le:
            Khong co.
        """
        plt.switch_backend("Agg")
        plt.rcParams["font.family"] = ten_font
        plt.rcParams["axes.unicode_minus"] = False

    def _luu_hinh(self, fig: plt.Figure, duong_dan: Path) -> Path:
        """Luu doi tuong Figure ra tep PNG theo dpi trong cau_hinh va dong figure."""
        dpi = int(self._cau_hinh["bieu_do"]["dpi"])
        fig.tight_layout()
        fig.savefig(duong_dan, dpi=dpi, bbox_inches="tight")
        plt.close(fig)
        logger.info("Da xuat bieu do: %s (dpi=%d)", duong_dan, dpi)
        return duong_dan

    def _ve_cot_nhom_khu_vuc(
        self,
        df: pd.DataFrame,
        cot_chi_so: str,
        nhan_truc_y: str,
        tieu_de: str,
        duong_dan_ra: Path,
        hau_to_so: str = "",
    ) -> Path:
        """Dung bieu do cot nhom so sanh Noi thanh vs Ngoai thanh theo 3 loai hinh."""
        bang = self._bo_phan_tich.tong_hop(df, ["Property Type", "Khu_Vuc"])
        loai_hinh = [
            lh
            for lh in self._cau_hinh["lam_sach"]["loai_hinh_phan_tich"]
            if lh in set(bang["Property Type"])
        ]
        if not loai_hinh:
            loai_hinh = sorted(bang["Property Type"].unique().tolist())

        bd_cfg = self._cau_hinh["bieu_do"]
        khu_vuc_list = [kv for kv in ("Nội thành", "Ngoại thành") if kv in set(bang["Khu_Vuc"])]
        if not khu_vuc_list:
            khu_vuc_list = sorted(bang["Khu_Vuc"].unique().tolist())

        mau_kv = {
            "Nội thành": bd_cfg["mau_noi_thanh"],
            "Ngoại thành": bd_cfg["mau_ngoai_thanh"],
        }

        fig, ax = plt.subplots(figsize=(9.5, 5.6))
        x = np.arange(len(loai_hinh))
        do_rong = 0.34 if len(khu_vuc_list) > 1 else 0.45
        gia_tri_max = float(bang[cot_chi_so].max()) if not bang.empty else 1.0

        for chi_so, kv in enumerate(khu_vuc_list):
            gia_tri = []
            for lh in loai_hinh:
                dong = bang[(bang["Property Type"] == lh) & (bang["Khu_Vuc"] == kv)]
                gia_tri.append(float(dong[cot_chi_so].iloc[0]) if not dong.empty else 0.0)
            lech = (chi_so - (len(khu_vuc_list) - 1) / 2.0) * do_rong
            cot = ax.bar(
                x + lech,
                gia_tri,
                width=do_rong,
                label=kv,
                color=mau_kv.get(kv, "#4C78A8"),
                edgecolor="white",
            )
            for thanh in cot:
                cao = thanh.get_height()
                if cao > 0:
                    ax.text(
                        thanh.get_x() + thanh.get_width() / 2.0,
                        cao + gia_tri_max * 0.018,
                        f"{cao:.1f}{hau_to_so}",
                        ha="center",
                        va="bottom",
                        fontsize=9.5,
                        fontweight="bold",
                    )

        ax.set_xticks(x)
        ax.set_xticklabels(loai_hinh, fontsize=10.5)
        ax.set_ylim(0, max(gia_tri_max * 1.18, 2.0))
        ax.set_xlabel("Loại hình bất động sản", fontsize=10.5)
        ax.set_ylabel(nhan_truc_y, fontsize=10.5)
        ax.set_title(tieu_de, fontsize=11.5, fontweight="bold", pad=12)
        ax.grid(axis="y", linestyle="--", alpha=0.4)
        ax.set_axisbelow(True)
        ax.legend(title="Khu vực", frameon=True)

        return self._luu_hinh(fig, duong_dan_ra)

    def _ve_h1_loai_hinh_va_khu_vuc(self, df: pd.DataFrame, thu_muc: Path) -> Path:
        """Bieu do 1: So thang thu nhap cho 1 m2 theo Loai hinh va Khu vuc."""
        return self._ve_cot_nhom_khu_vuc(
            df=df,
            cot_chi_so="thang_thu_nhap_1m2",
            nhan_truc_y="Số tháng thu nhập cho 1 m² (tháng/m²)",
            tieu_de="Số tháng thu nhập bình quân để mua 1 m² theo loại hình và khu vực (2025)",
            duong_dan_ra=thu_muc / "h1_thang_thu_nhap_1m2_loai_hinh_khu_vuc.png",
        )

    def _ve_h2_xep_hang_quan_huyen(self, df: pd.DataFrame, thu_muc: Path) -> Path:
        """Bieu do 2: Xep hang so thang thu nhap cho 1 m2 theo Quan/Huyen/TP. Thu Duc."""
        bang = self._bo_phan_tich.tong_hop(df, ["Quan_Huyen", "Khu_Vuc"])
        nguong_mau = int(self._cau_hinh["phan_tich"]["so_mau_toi_thieu_quan_huyen"])
        loc = bang[bang["so_tin"] >= nguong_mau]
        du_lieu_ve = loc if len(loc) >= 3 else bang
        du_lieu_ve = du_lieu_ve.sort_values("thang_thu_nhap_1m2", ascending=True).reset_index(
            drop=True
        )

        bd_cfg = self._cau_hinh["bieu_do"]
        mau_sac = [
            bd_cfg["mau_noi_thanh"] if kv == "Nội thành" else bd_cfg["mau_ngoai_thanh"]
            for kv in du_lieu_ve["Khu_Vuc"]
        ]
        trung_vi_tp = float(
            np.median(df["Thang_Thu_Nhap_1M2"].dropna().to_numpy(dtype=float))
        )

        chieu_cao = max(5.5, 0.38 * len(du_lieu_ve) + 1.8)
        fig, ax = plt.subplots(figsize=(10.5, chieu_cao))
        y = np.arange(len(du_lieu_ve))
        cot = ax.barh(y, du_lieu_ve["thang_thu_nhap_1m2"], color=mau_sac, edgecolor="white")

        ax.axvline(
            trung_vi_tp,
            color="#333333",
            linestyle="--",
            linewidth=1.3,
        )
        gia_tri_max = float(du_lieu_ve["thang_thu_nhap_1m2"].max())
        for thanh in cot:
            rong = thanh.get_width()
            ax.text(
                rong + max(gia_tri_max * 0.015, 0.25),
                thanh.get_y() + thanh.get_height() / 2.0,
                f"{rong:.1f} tháng/m²",
                va="center",
                ha="left",
                fontsize=8.5,
                bbox={"facecolor": "white", "alpha": 0.78, "edgecolor": "none", "pad": 0.8},
            )

        chu_giai = [
            Line2D(
                [0],
                [0],
                color="#333333",
                linestyle="--",
                linewidth=1.3,
                label=f"Trung vị toàn TP.HCM ({trung_vi_tp:.1f} tháng/m²)",
            ),
            Patch(facecolor=bd_cfg["mau_noi_thanh"], label="Nội thành"),
            Patch(facecolor=bd_cfg["mau_ngoai_thanh"], label="Ngoại thành"),
        ]

        ax.set_yticks(y)
        ax.set_yticklabels(du_lieu_ve["Quan_Huyen"], fontsize=9.2)
        ax.set_xlim(0, max(gia_tri_max * 1.22, 5.0))
        ax.set_xlabel("Số tháng thu nhập bình quân cho 1 m² (tháng/m²)", fontsize=10.5)
        ax.set_ylabel("Đơn vị địa bàn (Quận / Huyện / Khu vực mở rộng)", fontsize=10.5)
        ax.set_title(
            "Xếp hạng số tháng thu nhập để mua 1 m² theo từng địa bàn tại TP.HCM (2025)",
            fontsize=11.5,
            fontweight="bold",
            pad=12,
        )
        ax.grid(axis="x", linestyle="--", alpha=0.4)
        ax.set_axisbelow(True)
        ax.legend(handles=chu_giai, loc="lower right", frameon=True)

        return self._luu_hinh(fig, thu_muc / "h2_thang_thu_nhap_1m2_theo_quan_huyen.png")

    def _ve_h3_ma_tran_5_nhom_thu_nhap(self, df: pd.DataFrame, thu_muc: Path) -> Path:
        """Bieu do 3: Heatmap 5 nhom thu nhap GSO x 3 loai hinh theo don vi thang/m2."""
        pt_cfg = self._cau_hinh["phan_tich"]
        cac_nhom = list(pt_cfg["cac_nhom_thu_nhap"])
        cot_bq = pt_cfg["cot_thu_nhap_binh_quan"]

        if all(c in df.columns for c in [cot_bq] + cac_nhom):
            bang_5n = self._bo_phan_tich.tong_hop_5_nhom_thu_nhap(df)
            cac_cot_hien_thi = [f"thang_1m2_{c}" for c in cac_nhom] + [f"thang_1m2_{cot_bq}"]
            nhan_cot = [
                "Nhóm 1\n(Thấp nhất)",
                "Nhóm 2",
                "Nhóm 3",
                "Nhóm 4",
                "Nhóm 5\n(Cao nhất)",
                "Bình quân\nchung",
            ]
            ma_tran = bang_5n[cac_cot_hien_thi].to_numpy(dtype=float)
            nhan_hang = bang_5n["Property Type"].tolist()

            fig, ax = plt.subplots(figsize=(10.0, 4.8))
            anh = ax.imshow(ma_tran, cmap="YlOrRd", aspect="auto")
            nguong_chu = float(np.nanmax(ma_tran) + np.nanmin(ma_tran)) / 2.0
            for i in range(ma_tran.shape[0]):
                for j in range(ma_tran.shape[1]):
                    gt = ma_tran[i, j]
                    mau_chu = "white" if gt > nguong_chu else "#1A1A1A"
                    ax.text(
                        j,
                        i,
                        f"{gt:.1f}\ntháng",
                        ha="center",
                        va="center",
                        color=mau_chu,
                        fontsize=9.5,
                        fontweight="bold",
                    )

            ax.set_xticks(np.arange(len(nhan_cot)))
            ax.set_xticklabels(nhan_cot, fontsize=9.5)
            ax.set_yticks(np.arange(len(nhan_hang)))
            ax.set_yticklabels(nhan_hang, fontsize=10.5)
            ax.set_xlabel("Nhóm thu nhập bình quân đầu người (GSO 2025)", fontsize=10.5)
            ax.set_ylabel("Loại hình bất động sản", fontsize=10.5)
            ax.set_title(
                "Số tháng thu nhập để mua 1 m² theo 5 nhóm thu nhập và loại hình (2025)",
                fontsize=11.5,
                fontweight="bold",
                pad=12,
            )
            thanh_mau = fig.colorbar(anh, ax=ax, pad=0.02)
            thanh_mau.set_label("Số tháng thu nhập (tháng/m²)", fontsize=10)
            return self._luu_hinh(fig, thu_muc / "h3_ma_tran_nhom_thu_nhap_1m2.png")

        # Du phong cho du lieu mau nho khong co 5 cot nhom thu nhap
        bang = self._bo_phan_tich.tong_hop(df, ["Property Type"])
        fig, ax = plt.subplots(figsize=(8.5, 4.8))
        y = np.arange(len(bang))
        ax.hlines(y, bang["thang_1m2_p25"], bang["thang_1m2_p75"], color="#1F5A8A", linewidth=4)
        ax.scatter(
            bang["thang_thu_nhap_1m2"],
            y,
            color="#C0392B",
            s=70,
            zorder=3,
            label="Trung vị (P50)",
        )
        ax.set_yticks(y)
        ax.set_yticklabels(bang["Property Type"])
        ax.set_xlim(0, max(bang["thang_1m2_p75"].max() * 1.15, 5.0))
        ax.set_xlabel("Số tháng thu nhập cho 1 m² (tháng/m²)")
        ax.set_ylabel("Loại hình bất động sản")
        ax.set_title("Khoảng tứ phân vị (P25 - P50 - P75) số tháng thu nhập cho 1 m²")
        ax.grid(axis="x", linestyle="--", alpha=0.4)
        ax.legend()
        return self._luu_hinh(fig, thu_muc / "h3_ma_tran_nhom_thu_nhap_1m2.png")

    def _ve_h4_xu_huong_thu_nhap(
        self,
        df: pd.DataFrame,
        thu_muc: Path,
        df_thu_nhap_nam: pd.DataFrame | None = None,
    ) -> Path:
        """Bieu do 4: Xu huong thu nhap TP.HCM 2010-2025 hoac phan bo P25-P75 neu doc lap."""
        if df_thu_nhap_nam is not None and not df_thu_nhap_nam.empty:
            gso = df_thu_nhap_nam.sort_values("Năm")
            nam = gso["Năm"].to_numpy(dtype=int)
            he_so = float(self._cau_hinh["phan_tich"]["he_so_quy_doi_trieu"])

            fig, ax = plt.subplots(figsize=(9.5, 5.2))
            cac_duong = [
                ("Nhóm 5", "Nhóm 5 (20% thu nhập cao nhất)", "#C0392B", "-o"),
                ("Bình quân chung", "Bình quân chung TP.HCM", "#1F5A8A", "-s"),
                ("Nhóm 3", "Nhóm 3 (Trung bình)", "#2E8B57", "--^"),
                ("Nhóm 1", "Nhóm 1 (20% thu nhập thấp nhất)", "#D97724", ":d"),
            ]
            gia_tri_max = 0.0
            for cot, nhan, mau, kieu in cac_duong:
                if cot in gso.columns:
                    y_trieu = gso[cot].to_numpy(dtype=float) / he_so
                    gia_tri_max = max(gia_tri_max, float(np.nanmax(y_trieu)))
                    ax.plot(nam, y_trieu, kieu, color=mau, linewidth=2.1, markersize=5, label=nhan)

            ax.set_ylim(0, max(gia_tri_max * 1.15, 5.0))
            ax.set_xticks(nam)
            ax.set_xlabel("Năm khảo sát (Tổng cục Thống kê - GSO)", fontsize=10.5)
            ax.set_ylabel("Thu nhập bình quân đầu người (triệu VND/tháng)", fontsize=10.5)
            ax.set_title(
                "Diễn biến thu nhập bình quân tháng theo nhóm thu nhập tại TP.HCM (2010 - 2025)",
                fontsize=11.5,
                fontweight="bold",
                pad=12,
            )
            ax.grid(True, linestyle="--", alpha=0.4)
            ax.legend(loc="upper left", frameon=True)
            return self._luu_hinh(fig, thu_muc / "h4_xu_huong_thu_nhap_tphcm_2010_2025.png")

        bang = self._bo_phan_tich.tong_hop(df, ["Property Type"])
        fig, ax = plt.subplots(figsize=(9.0, 5.0))
        y = np.arange(len(bang))
        ax.hlines(
            y,
            bang["thang_1m2_p25"],
            bang["thang_1m2_p75"],
            color="#1F5A8A",
            linewidth=5,
            label="Khoảng P25 - P75",
        )
        ax.scatter(
            bang["thang_thu_nhap_1m2"],
            y,
            color="#C0392B",
            s=80,
            zorder=3,
            label="Trung vị (P50)",
        )
        ax.set_yticks(y)
        ax.set_yticklabels(bang["Property Type"], fontsize=10)
        ax.set_xlim(0, max(bang["thang_1m2_p75"].max() * 1.18, 5.0))
        ax.set_xlabel("Số tháng thu nhập cho 1 m² (tháng/m²)", fontsize=10.5)
        ax.set_ylabel("Loại hình bất động sản", fontsize=10.5)
        ax.set_title(
            "Phân bố số tháng thu nhập cho 1 m² (P25 - Trung vị - P75) theo loại hình",
            fontsize=11.5,
            fontweight="bold",
        )
        ax.grid(axis="x", linestyle="--", alpha=0.4)
        ax.legend(frameon=True)
        return self._luu_hinh(fig, thu_muc / "h4_phan_bo_thang_thu_nhap_1m2.png")

    def _ve_h5_minh_hoa_dien_tich_chuan(self, df: pd.DataFrame, thu_muc: Path) -> Path:
        """Bieu do 5: So sanh so nam thu nhap cho 4 muc dien tich phap ly (25, 36, 50, 80 m2)."""
        bang = self._bo_phan_tich.tong_hop_cac_muc_dien_tich(df)
        cac_muc = [
            int(m)
            for m in self._cau_hinh["phan_tich"].get(
                "cac_muc_dien_tich_minh_hoa", [25, 36, 50, 80]
            )
        ]
        nhom_hien_thi = [
            n
            for n in ("Toàn TP.HCM", "Căn hộ chung cư", "Nhà riêng", "Đất")
            if n in set(bang["nhom"])
        ]
        bang_ve = bang[bang["nhom"].isin(nhom_hien_thi)].copy()
        bang_ve["thu_tu"] = bang_ve["nhom"].apply(nhom_hien_thi.index)
        bang_ve = bang_ve.sort_values("thu_tu").reset_index(drop=True)

        mau_muc = ["#2E8B57", "#1F5A8A", "#D97724", "#C0392B"]
        nhan_muc = {
            25: "25 m² (Tối thiểu căn hộ - QCVN 04)",
            36: "36 m² (Tối thiểu tách thửa KV1)",
            50: "50 m² (Tối thiểu tách thửa KV2)",
            80: "80 m² (Tối thiểu tách thửa KV3)",
        }

        fig, ax = plt.subplots(figsize=(10.5, 5.8))
        x = np.arange(len(bang_ve))
        do_rong = 0.19
        gia_tri_max = max(float(bang_ve[f"so_nam_{m}m2"].max()) for m in cac_muc)

        for chi_so, m2 in enumerate(cac_muc):
            lech = (chi_so - (len(cac_muc) - 1) / 2.0) * do_rong
            cot = ax.bar(
                x + lech,
                bang_ve[f"so_nam_{m2}m2"],
                width=do_rong,
                label=nhan_muc.get(m2, f"{m2} m²"),
                color=mau_muc[chi_so % len(mau_muc)],
                edgecolor="white",
            )
            for thanh in cot:
                cao = thanh.get_height()
                if cao > 0:
                    ax.text(
                        thanh.get_x() + thanh.get_width() / 2.0,
                        cao + gia_tri_max * 0.015,
                        f"{cao:.1f}",
                        ha="center",
                        va="bottom",
                        fontsize=8.2,
                        fontweight="bold",
                    )

        ax.set_xticks(x)
        ax.set_xticklabels(bang_ve["nhom"], fontsize=10.5)
        ax.set_ylim(0, max(gia_tri_max * 1.18, 10.0))
        ax.set_xlabel("Phạm vi / Loại hình bất động sản", fontsize=10.5)
        ax.set_ylabel("Số năm thu nhập tương đương (năm)", fontsize=10.5)
        ax.set_title(
            "Số năm thu nhập tại 4 mốc diện tích tối thiểu pháp lý (25, 36, 50, 80 m²)",
            fontsize=11.5,
            fontweight="bold",
            pad=12,
        )
        ax.grid(axis="y", linestyle="--", alpha=0.4)
        ax.set_axisbelow(True)
        ax.legend(title="Mốc diện tích", frameon=True, loc="upper left")

        return self._luu_hinh(fig, thu_muc / "h5_so_nam_theo_4_muc_dien_tich.png")

    def ve_tat_ca(
        self,
        df: pd.DataFrame,
        thu_muc_ra: str | Path,
        df_thu_nhap_nam: pd.DataFrame | None = None,
    ) -> list[Path]:
        """Ve va luu toan bo cac bieu do PNG vao thu_muc_ra.

        Tham so:
            df: bang du lieu sach da hop nhat thu nhap.
            thu_muc_ra: duong dan thu muc luu cac tep PNG dau ra.
            df_thu_nhap_nam: bang chuoi thu nhap GSO 2010-2025 (tuy chon).

        Tra ve:
            Danh sach cac doi tuong Path cua cac tep PNG da tao.

        Ngoai le:
            ThieuCotError: khi df thieu cot bat buoc.
            DuLieuRongError: khi df rong hoac cot gia/so nam toan NaN.
        """
        du_lieu = self._bo_phan_tich.chuan_bi_du_lieu(df)
        self.thiet_lap_phong_chu(self._cau_hinh["bieu_do"]["font_chinh"])

        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)

        danh_sach_hinh = [
            self._ve_h1_loai_hinh_va_khu_vuc(du_lieu, thu_muc),
            self._ve_h2_xep_hang_quan_huyen(du_lieu, thu_muc),
            self._ve_h3_ma_tran_5_nhom_thu_nhap(du_lieu, thu_muc),
            self._ve_h4_xu_huong_thu_nhap(du_lieu, thu_muc, df_thu_nhap_nam),
            self._ve_h5_minh_hoa_dien_tich_chuan(du_lieu, thu_muc),
        ]
        self._cac_tep_da_xuat = danh_sach_hinh
        return danh_sach_hinh


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ham cong khai ve cac bieu do ket qua va luu dinh dang PNG vao thu_muc_ra.

    Tham so:
        df: bang du lieu sach da hop nhat.
        thu_muc_ra: duong dan thu muc luu cac tep hinh anh PNG.

    Tra ve:
        Danh sach duong dan cac tep PNG da xuat.

    Ngoai le:
        ThieuCotError: khi bang thieu cot bat buoc.
        DuLieuRongError: khi bang rong hoac cot bat buoc toan NaN.
    """
    bo_ve = BoVeBieuDo()
    return bo_ve.ve_tat_ca(df, thu_muc_ra)
