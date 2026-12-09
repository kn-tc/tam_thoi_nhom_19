# Từ điển dữ liệu

Tài liệu mô tả nguồn, mã băm, ý nghĩa, đơn vị và miền giá trị của mọi cột trong dữ liệu thô (`data/raw/`) và trong bảng sạch (`data/processed/`). Miền giá trị của dữ liệu thô là giá trị quan sát được trước khi làm sạch.

## 0. Danh mục nguồn và mã băm

| Tệp | Kích thước (byte) | SHA-256 | Ghi chú |
| :--- | ---: | :--- | :--- |
| `data/raw/data_public.csv` | 12.890.737 | `0b7d66751333ff2dfd5459c21c0cadd74fca6d5e63d2da936dff17e827413efc` | Tin đăng bán BĐS, thu thập 30/09/2025. Bản không có cột `Title`, `Description`, `Agent Name`. |
| `data/raw/V14.28.json` | 1.421 | `6f70d8bd44354ecdfda1a44dec99149dba8313f9873215b07947ac6e7b77336c` | GSO V14.28, JSON-stat, có ký tự `\x00` cuối tệp; `updated` = 2026-08-26. |
| `data/raw/V14.30.xlsx` | 8.722 | `fc33ac5a384d484f1c3a983b9202bd958f9cf1aa4c2502750a274b0e577056d3` | GSO V14.30, tiêu đề gộp ô hai tầng; có nhãn năm sai `2121` và `Sơ bộ 2025`. |

Kiểm tra: `shasum -a 256 data/raw/*` (macOS/Linux) hoặc `Get-FileHash data/raw/* -Algorithm SHA256` (Windows).

## 1. `data/raw/data_public.csv` (51.304 dòng × 25 cột)

| Cột | Kiểu | Đơn vị | Miền giá trị quan sát | Dùng trong phân tích |
| :--- | :--- | :--- | :--- | :--- |
| `Price` | float | triệu đồng | 0 – 660.000.000; không thiếu | Có (`P`). Loại ≤ 0 và ngoài ngưỡng theo loại hình. |
| `Area` | float | m² | 1 – 1,58×10⁹; thiếu 104 | Có (`A`). Với nhà riêng/đất là diện tích đất, không phải diện tích sàn. |
| `Location` | chuỗi | – | 5.491 giá trị; dạng `[Đường,] Phường/Xã, [Quận/Huyện,] TP. Hồ Chí Minh` hoặc `... TP. Hồ Chí Minh(Mới)` | Có, để xác định phạm vi, quận/huyện, khu vực. Không có số nhà. |
| `Listing ID` | float | mã | 10.820 – 1.552.504; không trùng | Có, khoá khử trùng. |
| `Last Updated` | chuỗi | thời gian tương đối | 62 giá trị (`2 giờ trước`, `3 tuần trước`...) | Không. |
| `Property Type` | chuỗi | danh mục | 7 giá trị: Đất, Căn hộ chung cư, Nhà riêng, Kho, nhà xưởng, Nhà trọ, Khách sạn, Văn phòng | Có; giữ 3 loại đầu. |
| `Width` | float | m | 0 – 50.000; thiếu 17.006 | Không. |
| `Length` | float | m | 0 – 90.000; thiếu 26.037 | Không. |
| `Bedrooms` | float | phòng | 0 – 6.902; thiếu 34.662 | Không. |
| `Bathrooms` | float | phòng | 0 – 110; thiếu 40.540 | Không. |
| `Floors` | float | tầng | −2 – 9,2×10⁸; thiếu 42.624 | Không. |
| `Position` | chuỗi | danh mục | Đường chính, Trong hẻm; thiếu 21.872 | Không. |
| `Direction` | chuỗi | danh mục | 8 hướng; thiếu 40.630 | Không. |
| `Alley Width` | float | m | 0 – 999.999,99; thiếu 39.051 | Không. |
| `Road Type` | chuỗi | danh mục | Đường nhựa, bê tông, đất, đá; thiếu 37.140 | Không. |
| `Latitude` | float | độ | thiếu 29.856; nhiều giá trị sai miền | Không; **bị loại khỏi mọi đầu ra**. |
| `Longitude` | float | độ | thiếu 29.856; nhiều giá trị sai miền | Không; **bị loại khỏi mọi đầu ra**. |
| `VIP Account` | bool | – | chỉ `False` | Không. |
| `Avatar` | int | cờ 0/1 | 0, 1 (cờ có ảnh, không chứa ảnh) | Không. |
| `Agent Role` | chuỗi | danh mục | Môi giới, Chính chủ | Không. |
| `Agent Listing Count` | float | tin | 1 – 6.323 | Không. |
| `Province` | chuỗi | danh mục | chỉ `tp-ho-chi-minh` | Chuẩn hoá thành `TP. Hồ Chí Minh` làm khoá ghép GSO. **Không** dùng để xác định phạm vi. |
| `Property Type Slug` | chuỗi | danh mục | 7 slug | Không. |
| `Scraped At` | chuỗi ngày giờ | `YYYY-MM-DD HH:MM:SS` | 2025-09-30 | Không. |
| `Last Updated Date` | chuỗi ngày giờ | `DD/MM/YYYY HH:MM` | 03/05/2025 – 30/09/2025 | Có; cột thời gian bắt buộc, ép `datetime`. |

## 2. `data/raw/V14.28.json` sau `NapJsonStat` (60 dòng)

| Cột | Kiểu | Đơn vị | Miền giá trị |
| :--- | :--- | :--- | :--- |
| `Địa phương` | chuỗi | – | `TP. Hồ Chí Minh` (mã dimension 55) |
| `Năm` | chuỗi → int | năm | 2010, 2012, 2014, 2016, 2018–2025 (12 mốc) |
| `Nguồn thu` | chuỗi | – | Tổng số; Thu từ tiền lương, tiền công; Thu từ nông, lâm nghiệp, thủy sản; Thu phi nông, lâm nghiệp, thủy sản; Các khoản thu khác |
| `gia_tri` | float | nghìn đồng/người/tháng, giá hiện hành | 21 – 7.898,91 |

## 3. `data/raw/V14.30.xlsx` sau `NapExcel` (72 dòng)

| Cột | Kiểu | Đơn vị | Miền giá trị |
| :--- | :--- | :--- | :--- |
| `Địa phương` | chuỗi | – | `TP. Hồ Chí Minh` |
| `Năm` | chuỗi → int | năm | như V14.28; nhãn gốc có `2121` (sửa thành 2021) và `Sơ bộ 2025` |
| `Nhóm thu nhập` | chuỗi | – | Bình quân chung; Nhóm 1 (20% dân số thu nhập thấp nhất) … Nhóm 5 (20% cao nhất) |
| `gia_tri` | float | nghìn đồng/người/tháng | 965 – 14.509,94 |

## 4. Bảng sạch `data/processed/du_lieu_phan_tich.csv` (30.738 dòng × 35 cột)

Gồm 23 cột của tệp thô (đã bỏ `Latitude`, `Longitude`) cùng các cột dưới đây. `Price`, `Area` và `Last Updated Date` đã được ép kiểu.

| Cột | Kiểu | Đơn vị | Miền giá trị / công thức |
| :--- | :--- | :--- | :--- |
| `Pham_Vi` | chuỗi | – | chỉ `TP.HCM cũ` (các nhãn khác đã bị loại) |
| `Quan_Huyen` | chuỗi | – | 22 địa bàn lịch sử: 16 quận, `TP. Thủ Đức`, 5 huyện |
| `Khu_Vuc` | chuỗi | – | `Nội thành` (16 quận + TP. Thủ Đức), `Ngoại thành` (5 huyện); phân nhóm quy ước |
| `Don_Gia_Trieu_M2` | float | triệu đồng/m² | `Price / Area`, không làm tròn; nằm trong ngưỡng của loại hình |
| `Nam_Thu_Nhap` | int | năm | 2024 (`nam_thu_nhap_tham_chieu`) |
| `Trang_Thai_Thu_Nhap` | chuỗi | – | `Chính thức` hoặc `Sơ bộ` |
| `Bình quân chung`, `Nhóm 1` … `Nhóm 5` | float | nghìn đồng/người/tháng | thu nhập GSO năm tham chiếu, cùng giá trị cho mọi dòng |

`data/processed/thu_nhap_theo_nam.csv`: một dòng cho mỗi (Địa phương, Năm). Gồm 5 cột nguồn thu, 6 cột nhóm thu nhập (nghìn đồng/người/tháng), `Khop_Nguon` (`both` / `left_only` / `right_only`) và `Trang_Thai`.

## 5. Các cột chỉ số trong `ket_qua/bang/b1`, `b2`

| Cột | Đơn vị | Công thức |
| :--- | :--- | :--- |
| `so_tin`, `du_mau` | tin, bool | số tin; `du_mau` = `so_tin ≥ so_mau_toi_thieu` (30) |
| `gia_p25_trieu`, `gia_trung_vi_trieu`, `gia_p75_trieu` | triệu đồng | phân vị của `P` |
| `don_gia_p25/trung_vi/p75_trieu_m2` | triệu đồng/m² | phân vị của `P/A` |
| `thu_nhap_thang_trieu` | triệu đồng/người/tháng | `Y` = thu nhập GSO / 1.000 |
| `pir_tong_gia_p25/_nam/_p75_nam` | năm | phân vị của `P` / (12·`Y`) |
| `thang_thu_nhap_1m2` | tháng/m² | median(`P/A`) / `Y` |
| `pir_dien_tich_chuan_nam` | năm | 60 · median(`P/A`) / (12·`Y`) |
| `suc_mua_m2_moi_nam` | m² | 12·`Y` / median(`P/A`) |
