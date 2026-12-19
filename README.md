# Ứng dụng Tra cứu Thể thức Thi đấu — Dự án KHKT DA01 (Trường THPT Tứ Kiệt)

Ứng dụng web tĩnh (PWA chạy được cả khi ngoại tuyến) chuyển hóa **Bảng 7 và Quy tắc 4 bước** thành công cụ tra cứu trực quan trên điện thoại và máy tính dành cho Ban tổ chức Hội thao và Giám khảo Cuộc thi KHKT tỉnh Đồng Tháp 2026–2027.

## Nguyên tắc liêm chính khoa học
- **Không phải kết quả nghiên cứu mới:** Toàn bộ số liệu trong `index.html` được trích xuất nguyên trạng bằng mã Python từ kho sản phẩm đã đóng băng ngày **05/12/2026** (`DA01_SanPham_CHINH_THUC_20261205.zip`, `269 tệp`, `88 981 423 byte`, `SHA-256: e377bcb5c680cf63913ba50233cf6e1bdac9758d9635e7b7886f71d02cc8c837`).
- Ứng dụng không chạy mô phỏng mới, không ngoại suy giá trị F ngoài 4 quy mô đã đóng băng (`4, 8, 16, 32 đội`).

## 3 bước đưa lên GitHub Pages miễn phí (trong 2 phút)
1. Tạo một kho lưu trữ (Repository) công khai mới trên GitHub (ví dụ: `da01-tra-cuu-the-thuc`).
2. Tải toàn bộ các tệp trong thư mục này (`index.html`, `sw.js`, `manifest.webmanifest`, thư mục `icons/`, thư mục `assets/`) lên nhánh `main`.
3. Vào **Settings → Pages → Build and deployment → Source: Deploy from a branch (`main` / `root`) → Save**. Sau 1 phút, GitHub cấp đường dẫn dạng `https://<ten-github>.github.io/da01-tra-cuu-the-thuc/`.

## Cập nhật liên kết QR trong App và lên Poster 3 cánh
- Thay link GitHub Pages chính thức vào `APP_SELF_QR` (QR góc phải trên bản Laptop) và 2 link chờ (`QR 2`, `QR 3`) trong `build_app.py` (dòng `43–78`) rồi chạy `py build_app.py`.
- Sau khi triển khai GitHub Pages, gắn đường dẫn thật vào `QR 4` của Poster 3 cánh (`Poster_3Canh_120x120cm/source/build_poster_3canh.py`) và lưu ảnh chụp màn hình điện thoại vào `Poster_DA01_Anti_Output/assets/app_mobile_screenshot.png`, chạy lại `py build_poster_3canh.py`.
