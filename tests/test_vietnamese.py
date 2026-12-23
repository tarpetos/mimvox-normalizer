"""What people write in Vietnamese chats, adverts and notes."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("vi"))


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("iphone 13 128gb", "mười ba, một trăm hai mươi tám ghi ga bai"),
        ("Đã bán 13 500 vé", "mười ba nghìn năm trăm vé"),
        ("Hợp đồng số 125/HĐ-2024", "một trăm hai mươi lăm trên HĐ hai nghìn"),
        ("Lấy 50 : 6 thì được 8 dư 2, còn 48 : 6 = 8", "năm mươi chia sáu thì được"),
        ("diện tích bao nhiêu cm2?", "bao nhiêu xăng ti mét vuông?"),
        ("video và cái kết P1", "phần một"),
        ("Nhà ở P5, Q3", "phường năm, quận ba"),
        ("làm từ t2-t6", "từ thứ hai đến thứ sáu"),
        ("hẹn 5r chiều", "năm rưỡi chiều"),
        ("sn t 22/9 nhé", "Sinh nhật tao ngày hai mươi hai tháng chín"),
        ("Bố sn 1965", "sinh năm một nghìn chín trăm sáu mươi lăm"),
        ("Đường dây 500kV", "năm trăm ki lô vôn"),
        ("Giá xăng RON 95-III", "chín mươi lăm ba"),
        ("ID phòng 845 221 903", "tám bốn năm, hai hai một, chín không ba"),
        ("Alo 123, nghe rõ không", "một hai ba"),
        ("Chuyến bay VN 213", "VN hai một ba"),
        ("Tập đoàn có mặt ở VN", "Việt Nam"),
        ("Vòng 1/8 đá thứ bảy", "Vòng một phần tám"),
        ("Bé 5t đi học", "năm tuổi"),
        ("Xe tải 5t chở gạo", "năm tấn"),
        ("Ăn 7g muối", "bảy gam"),
        ("hiệp 1 dẫn 0-1", "không một"),
        ("Phim dài 1:45:30", "một giờ bốn mươi lăm phút ba mươi giây"),
        ("Vua Louis XIV", "mười bốn"),
        ("Vitamin C và áo size M", "Vitamin C và áo size M"),
        ("a ơi mai e tới", "Anh ơi mai em tới"),
        ("Cho a = 5 và b = 7", "Cho a bằng năm và b bằng bảy"),
        ("Tỷ giá USD 25.480 (+30đ)", "(cộng ba mươi đồng)"),
        ("Phòng tập mở 24/7", "hai mươi tư trên bảy"),
    ],
)
def test_what_people_write(reader, text, part):
    assert part in reader.read(text)


def test_addresses_of_pages_and_mail_stay(reader):
    text = "Xem https://vidu.vn/2024/12 hoặc viết tới hop24@vidu.vn"
    assert reader.read(text) == text


@pytest.mark.parametrize(
    ("number", "said"),
    [
        ("10", "mười"),
        ("15", "mười lăm"),
        ("21", "hai mươi mốt"),
        ("101", "một trăm linh một"),
        ("1.010", "một nghìn không trăm mười"),
        ("1.000.005", "một triệu không trăm linh năm"),
        ("2.000.000.000", "hai tỷ"),
    ],
)
def test_counts(reader, number, said):
    assert reader.read(f"Có {number} người") == f"Có {said} người"
