from abc import ABC, abstractmethod
from pathlib import Path
import pandas as pd


class LoiDuLieuError(Exception):
    """Ngoai le co so cho cac loi xu ly du lieu trong du an."""


class LoiNapDuLieuError(LoiDuLieuError):
    """Phat ra khi khong the doc tep hoac sai dinh dang dau vao."""


class ThieuCotError(LoiDuLieuError):
    """Phat ra khi bang du lieu thieu cac cot bat buoc."""


class BoNapDuLieu(ABC):
    """Lop truu tuong quy dinh giao dien chung cho cac bo nap du lieu.

    Thuoc tinh:
        duong_dan: duong dan toi tep du lieu tho.
    """

    def __init__(self, duong_dan: str | Path) -> None:
        """Khoi tao bo nap voi duong dan tep.

        Tham so:
            duong_dan: duong dan tuong doi toi tep du lieu.

        Ngoai le:
            LoiNapDuLieuError: khi tep khong ton tai.
        """
        self._duong_dan = Path(duong_dan)
        if not self._duong_dan.exists():
            raise LoiNapDuLieuError(f"Khong tim thay tep: {self._duong_dan}")

    @property
    def duong_dan(self) -> Path:
        """Tra ve doi tuong Path cua tep du lieu."""
        return self._duong_dan

    @abstractmethod
    def nap(self) -> pd.DataFrame:
        """Doc du lieu tu tep va chuyen ve dang DataFrame.

        Tra ve:
            Bang du lieu pandas DataFrame.
        """

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien doi tuong bo nap."""
        return f"{self.__class__.__name__}(duong_dan='{self._duong_dan}')"