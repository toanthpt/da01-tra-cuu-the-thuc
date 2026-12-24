# Tra cứu thể thức thi đấu

Trang web giúp Ban tổ chức chọn thể thức thi đấu theo số đội, số trận tối đa và thực lực các đội. Trang là bản bấm được của Bảng 7 và quy tắc 4 bước trong dự án DA01 "Đánh giá tính công bằng của các thể thức thi đấu thể thao bằng mô phỏng xác suất", Trường THPT Tứ Kiệt, Đồng Tháp.

Địa chỉ: https://toanthpt.github.io/da01-tra-cuu-the-thuc/

Phiên bản 3.0, ngày 23/12/2026.

## Trang này là gì, không phải là gì

Trang làm sau ngày kết thúc nghiên cứu (05/12/2026) để minh họa cách dùng Bảng 7. Trang không phải kết quả nghiên cứu mới: chỉ vẽ lại số đã đóng băng, không chạy mô phỏng, không suy ra số F cho giải có số đội khác 4, 8, 16, 32. Trang không thu thập thông tin người dùng.

## Bốn mục của trang

| Mục | Có gì để xem |
|---|---|
| Tra cứu | Chọn số đội, số trận (hoặc số ngày), thực lực. Kết quả là sơ đồ thể thức, 100 chiếc cúp, bảng so ba thể thức và khoảng tin cậy của hiệu |
| Bảng 7 | Đủ 36 số F kèm thanh độ dài, bản đồ của toàn bộ quy tắc, đường F theo số trận, 18 phép so |
| Nghiên cứu | Bốn giả thuyết, mỗi giả thuyết một hình; xếp hạt giống; bốn giới hạn |
| Kiểm chứng | Nút tự kiểm tra, 28 phép so với giá trị đúng, chín phép kiểm chứng, một trận theo mô hình Bradley–Terry, đường hội tụ, công thức |

Chạm vào một số F bất kỳ để xem số liệu gốc của ô đó: đội hạng mấy vô địch, 100 mùa đầu tiên, tên tệp, seed và mã SHA-256.

## Số liệu

Thư mục `du_lieu` có 13 tệp CSV, chép nguyên từng byte từ kho đóng băng ngày 05/12/2026 (269 tệp). Mã SHA-256 của tệp danh mục `DanhMuc_SHA256_20261205.csv`, cũng là mã in trên poster:

    e377bcb5c680cf63913ba50233cf6e1bdac9758d9635e7b7886f71d02cc8c837

Tệp `RutTuTepGoc.json` do `nguon/rut_tep_goc.py` đếm từ 36 tệp mùa giải gốc (1 530 000 mùa). Tệp này chỉ dùng để vẽ ba hình trong hộp "Số liệu gốc", không nằm trong báo cáo.

Trong mục Kiểm chứng, nút "Kiểm tra ngay trên máy này" tính lại mã của danh mục và 12 tệp số liệu, rồi so 36 số F, 18 dấu so sánh, 36 khoảng tin cậy và 36 bảng đếm đang hiển thị với tệp gốc.

## Quy tắc 4 bước

Hàm `traBang(n, quy, kb)` trong `nguon/chuong_trinh.js` (mục 3) làm đúng bốn bước:

1. Lấy ba dòng ứng với số đội.
2. Bỏ thể thức có số trận vượt quỹ.
3. Chọn cột kịch bản sát với thực lực các đội (K1 chênh đều, K2 một đội vượt trội, K3 ngang tài).
4. Lấy thể thức có F cao nhất trong các dòng còn lại, so với phương án ít trận hơn ngay sau nó. Hơn rõ thì chọn F cao. Chưa phân biệt được, hoặc bằng nhau, thì chọn phương án ít trận hơn.

Ba ví dụ để đối chiếu với Bảng 7:

| Số đội | Quỹ trận | Kịch bản | Đề xuất |
|---|---|---|---|
| 8 | 20 | K1 | Chia bảng, 15 trận, F = 25,0% |
| 8 | 20 | K3 | Loại trực tiếp, 7 trận, F = 14,7% |
| 32 | 100 | K2 | Chia bảng, 63 trận, F = 23,6% |

## Quy ước màu và hình

Loại trực tiếp màu than, chia bảng màu xanh, vòng tròn màu cam, giống poster. Màu vàng luôn chỉ đội mạnh nhất. Mỗi màu đi kèm một biểu tượng, nên người khó phân biệt màu vẫn đọc được. Vạch liền là hơn rõ, vạch đứt là chưa phân biệt được.

## Các tệp

| Tệp, thư mục | Nội dung |
|---|---|
| `index.html` | Trang tra cứu, do `nguon/tao_app.py` ghép ra |
| `sw.js`, `manifest.webmanifest` | Dùng khi không có mạng và đưa trang lên màn hình chính |
| `icons`, `assets` | Biểu tượng ứng dụng, logo, ảnh |
| `du_lieu` | 13 tệp CSV đóng băng và `RutTuTepGoc.json` |
| `nguon/mau_index.html` | Giao diện: chữ, bố cục, màu |
| `nguon/chuong_trinh.js` | Chương trình: quy tắc 4 bước, vẽ hình, tự kiểm tra |
| `nguon/tao_app.py`, `nguon/rut_tep_goc.py` | Ghép trang; đếm số liệu từ tệp mùa giải gốc |

Muốn tạo lại trang từ số liệu gốc: cài Python 3, mở cửa sổ lệnh tại thư mục này rồi chạy `py nguon/tao_app.py`. Chương trình dừng nếu có tệp nào sai mã SHA-256 hoặc có ô nào khác Bảng 7. Khi sửa giao diện, sửa ở `nguon`, tăng số `PHIEN_BAN` trong `tao_app.py` rồi chạy lại. Không sửa thẳng `index.html`.

## Công cụ AI

Claude và Antigravity/Gemini hỗ trợ làm giao diện và viết mã cho trang này. AI không tạo hay sửa dữ liệu gốc. Việc dùng AI trong dự án được khai ở Phiếu 06 và Sổ nhật ký nghiên cứu.

## Giấy phép thành phần

Phông Be Vietnam Pro: SIL Open Font License 1.1 (`nguon/phong_chu/GiayPhep_BeVietnamPro_OFL.txt`). Biểu tượng Lucide: ISC (`nguon/GiayPhep_Lucide_ISC.txt`). Thư viện tạo mã QR của Kazuhiko Arase: MIT.
