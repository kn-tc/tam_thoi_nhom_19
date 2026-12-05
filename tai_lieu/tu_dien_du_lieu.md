# Từ điển Dữ liệu (Data Dictionary)

Tài liệu này mô tả đầy đủ ý nghĩa, kiểu dữ liệu, đơn vị đo và miền giá trị của từng cột trong 3 nguồn dữ liệu thô (`data/raw/`), bảng tra cứu ngoài (`data/external/`) và bảng dữ liệu sạch sau hợp nhất (`data/processed/du_lieu_phan_tich.csv`).

---

## 1. Nguồn thô 1: `data/raw/data_public.csv` (51.304 dòng, 25 cột)

| Tên cột | Kiểu gốc | Đơn vị | Miền giá trị / Mô tả | Ghi chú xử lý |
| :--- | :--- | :--- | :--- | :--- |
| `Price` | `float64` | triệu VND | `0,0` → `660.000.000,0` | Cột cốt lõi. Lọc bỏ `<= 0` và ngoại lai theo từng loại hình trong `cau_hinh.yaml`. |
| `Area` | `float64` | m² | `1,0` → `1.578.861.169,7` (104 giá trị thiếu) | Cột cốt lõi. Loại bỏ dòng thiếu, `<= 0` và vượt ngưỡng nghiệp vụ. |
| `Location` | `str` | Chuỗi văn bản | Địa chỉ phường/xã, quận/huyện, TP.HCM (cũ & mới) | Chuẩn hoá Unicode NFC, dấu thanh kiểu mới; tách sang `Quan_Huyen`, `Khu_Vuc`. |
| `Listing ID` | `float64` | Mã định danh | Số nguyên dương dạng float | Ép về chuỗi số nguyên, dùng để khử bản ghi trùng lặp. |
| `Last Updated` | `str` | Chuỗi tương đối | VD: `2 giờ trước`, `1 ngày trước` | Thông tin hiển thị gốc khi thu thập. |
| `Property Type` | `str` | Danh mục | 7 giá trị (`Đất`, `Căn hộ chung cư`, `Nhà riêng`, `Kho, nhà xưởng`, `Nhà trọ`, `Khách sạn`, `Văn phòng`) | Chuẩn hoá khoảng trắng và lọc giữ 3 loại hình nhà/đất ở (`Căn hộ chung cư`, `Nhà riêng`, `Đất`). |
| `Width` | `float64` | mét (m) | Chiều ngang bất động sản (thiếu 17.006 dòng) | Thuộc tính phụ, giữ nguyên để tham khảo. |
| `Length` | `float64` | mét (m) | Chiều dài bất động sản (thiếu 26.037 dòng) | Thuộc tính phụ, giữ nguyên để tham khảo. |
| `Bedrooms` | `float64` | phòng | Số phòng ngủ (thiếu 34.662 dòng) | Thuộc tính phụ (chủ yếu áp dụng cho nhà/căn hộ). |
| `Bathrooms` | `float64` | phòng | Số phòng vệ sinh (thiếu 40.540 dòng) | Thuộc tính phụ. |
| `Floors` | `float64` | tầng | Số tầng xây dựng (thiếu 42.624 dòng) | Thuộc tính phụ. |
| `Position` | `str` | Danh mục | `Đường chính`, `Trong hẻm`, thiếu 21.872 dòng | Thuộc tính phụ. |
| `Direction` | `str` | Danh mục | 8 hướng phong thuỷ (Đông, Tây, Nam, Bắc...) | Thuộc tính phụ. |
| `Alley Width` | `float64` | mét (m) | Độ rộng hẻm trước nhà | Thuộc tính phụ. |
| `Road Type` | `str` | Danh mục | Loại đường tiếp giáp | Thuộc tính phụ. |
| `Latitude` | `float64` | độ vĩ tuyến | Tọa độ vĩ độ (thiếu 29.856 dòng) | Thuộc tính phụ không dùng làm khoá phân vùng chính. |
| `Longitude` | `float64` | độ kinh tuyến | Tọa độ kinh độ (thiếu 29.856 dòng) | Thuộc tính phụ. |
| `VIP Account` | `bool` | Nhị phân | `True` / `False` | Trạng thái tài khoản đăng tin. |
| `Avatar` | `int64` | Nhị phân | `0` / `1` | Cờ có ảnh đại diện hay không (không chứa ảnh/PII). |
| `Agent Role` | `str` | Danh mục | `Môi giới`, `Chính chủ`... | Vai trò người đăng. |
| `Agent Listing Count` | `float64` | tin | Số tin đăng của tài khoản | Thuộc tính phụ. |
| `Province` | `str` | Danh mục | `tp-ho-chi-minh` | Chuẩn hoá thành `TP. Hồ Chí Minh` để làm khoá ghép với dữ liệu GSO. |
| `Property Type Slug` | `str` | Chuỗi slug | VD: `can-ho-chung-cu`, `nha-mat-pho-mat-tien` | Định danh URL loại hình trên trang gốc. |
| `Scraped At` | `str` | Ngày giờ | `YYYY-MM-DD HH:MM:SS` (tháng 09/2025) | Thời điểm thu thập dữ liệu. |
| `Last Updated Date` | `str` | Ngày giờ | `DD/MM/YYYY HH:MM` (tháng 09/2025) | Cột thời gian bắt buộc, chuyển sang kiểu `datetime64[ns]`. |

---

## 2. Nguồn thô 2: `data/raw/V14.28.json` (JSON-stat GSO, 60 bản ghi sau làm phẳng)

| Tên cột (sau `NapJsonStat`) | Kiểu | Đơn vị | Miền giá trị / Mô tả |
| :--- | :--- | :--- | :--- |
| `Địa phương` | `str` | Danh mục | `TP. Hồ Chí Minh` (khoá ghép với `Province`). |
| `Năm` | `str` → `int` | Năm dương lịch | `2010, 2012, 2014, 2016, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025` (12 mốc). |
| `Nguồn thu` | `str` | Danh mục | 5 mục: `Tổng số`, `Thu từ tiền lương, tiền công`, `Thu từ nông, lâm nghiệp, thủy sản`, `Thu phi nông, lâm nghiệp, thủy sản`, `Các khoản thu khác`. |
| `gia_tri` | `float64` | nghìn VND/người/tháng | Từ `21,0` đến `7.898,91` nghìn VND/tháng. |

---

## 3. Nguồn thô 3: `data/raw/V14.30.xlsx` (Excel GSO gộp ô, 72 bản ghi sau làm phẳng)

| Tên cột (sau `NapExcel`) | Kiểu | Đơn vị | Miền giá trị / Mô tả |
| :--- | :--- | :--- | :--- |
| `Địa phương` | `str` | Danh mục | `TP. Hồ Chí Minh`. |
| `Năm` | `str` → `int` | Năm dương lịch | Gốc chứa lỗi `2121` (sửa về `2021`) và `Sơ bộ 2025` (chuẩn hoá về `2025`). |
| `Nhóm thu nhập` | `str` | Danh mục | 6 mục: `Bình quân chung`, `Nhóm 1` (20% thấp nhất), `Nhóm 2`, `Nhóm 3`, `Nhóm 4`, `Nhóm 5` (20% cao nhất). |
| `gia_tri` | `float64` | nghìn VND/người/tháng | Từ `965,0` (Nhóm 1 năm 2010) đến `14.509,94` (Nhóm 5 năm 2024); mốc 2025: `Bình quân chung = 7.898,91`, `Nhóm 1 = 4.800,57`, `Nhóm 5 = 12.783,97`. |

---

## 4. Bảng tra cứu ngoài: `data/external/bang_anh_xa_khu_vuc.csv` (213 dòng)

| Tên cột | Kiểu | Mô tả & Miền giá trị |
| :--- | :--- | :--- |
| `don_vi_tra_cuu` | `str` | Tên Quận/Huyện cũ hoặc Phường/Xã/Thị trấn/Đặc khu viết thường chuẩn NFC. |
| `loai_tra_cuu` | `str` | `quan_huyen` (28 biến thể) hoặc `phuong_xa` (185 đơn vị sau sáp nhập 07/2025). |
| `quan_huyen` | `str` | Tên địa bàn chuẩn gồm 16 Quận, `TP. Thủ Đức`, 5 Huyện TP.HCM cũ, `Bình Dương (mở rộng)` và `Bà Rịa - Vũng Tàu (mở rộng)` (24 địa bàn). |
| `khu_vuc` | `str` | `Nội thành` hoặc `Ngoại thành`. |
| `nhom_dia_ban` | `str` | `TP.HCM cũ` hoặc `Mở rộng 2025`. |

---

## 5. Các cột phái sinh trong bảng sạch `data/processed/du_lieu_phan_tich.csv` (40.110 dòng)

| Tên cột phái sinh | Kiểu | Đơn vị | Công thức & Miền giá trị sau lọc |
| :--- | :--- | :--- | :--- |
| `Don_Gia_Trieu_M2` | `float64` | triệu VND/m² | `round(Price / Area, 2)`; miền: `[10, 350]` (Căn hộ), `[10, 800]` (Nhà riêng), `[1, 800]` (Đất). |
| `Quan_Huyen` | `str` | Danh mục | 24 đơn vị địa bàn thuộc TP.HCM (Mới), không còn giá trị `"Khong ro"` hay tên đường nhầm lẫn. |
| `Khu_Vuc` | `str` | Danh mục | 2 giá trị chuẩn: `Nội thành` (21.138 tin) và `Ngoại thành` (18.972 tin). |
| `Nam_Thu_Nhap` | `int64` | Năm | Năm thu nhập mới nhất từ GSO (`2025`). |
| `Bình quân chung`, `Nhóm 1`..`Nhóm 5` | `float64` | nghìn VND/người/tháng | Thu nhập bình quân tháng tương ứng của TP.HCM năm 2025 sau phép `merge` theo `Province`. |
| `Thu_Nhap_Thang_Trieu` | `float64` | triệu VND/tháng | `Bình quân chung / 1000` = `7,90` triệu VND/tháng (năm 2025). |
| `Thu_Nhap_Nam_Trieu` | `float64` | triệu VND/năm | `(Bình quân chung * 12) / 1000` = `94,79` triệu VND/năm (năm 2025). |
| `Thang_Thu_Nhap_1M2` | `float64` | tháng/m² | `round(Don_Gia_Trieu_M2 / Thu_Nhap_Thang_Trieu, 2)` — Đơn vị tổng quát: số tháng thu nhập để mua 1 m². |
| `So_Nam_Dien_Tich_Chuan` | `float64` | năm | `round((Don_Gia_Trieu_M2 * dien_tich_chuan_m2) / Thu_Nhap_Nam_Trieu, 2)` — Quy đổi minh hoạ số năm mua diện tích chuẩn (`60 m²` trong `cau_hinh.yaml`). |
| `So_Nam_Thu_Nhap` | `float64` | năm | `round(Price / Thu_Nhap_Nam_Trieu, 2)` — Số năm theo tổng giá nguyên tin đăng. |
