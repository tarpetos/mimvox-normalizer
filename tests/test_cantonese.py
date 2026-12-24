"""What people write in Hong Kong: chats, adverts, news and web pages."""

import pytest

from mimvox_normalizer.language import Language
from mimvox_normalizer.text import Reader


@pytest.fixture(scope="module")
def reader():
    return Reader(Language("yue"))


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("杯茶$25，好平呀", "二十五蚊"),
        ("杯茶售$25", "二十五元"),
        ("我12/5去旅行，你去唔去", "五月十二號"),
        ("會議於12/5舉行", "五月十二日"),
        ("我住2樓，有2間房", "二樓，有兩間房"),
        ("功課仲有1/3未寫", "三分之一未寫"),
        ("星期一至五11:00開門", "星期一至五，十一點開門"),
        ("英文書P.32至35", "第三十二至三十五頁"),
        ("等咗3.5個鐘", "三個半鐘"),
        ("一星期做5.5天", "五天半"),
        ("凌晨2/3點先瞓", "凌晨兩、三點"),
        ("活動由5/1 - 7/31舉行", "五月一日至七月三十一日"),
        ("湯底$78/鍋", "每鍋七十八元"),
        ("晚餐$1080/ 10位", "每十位一千零八十元"),
        ("佢o地o係度等0既車", "佢哋喺度等嘅車"),
        ("FACV 3/2021", "二零二一年第三號"),
        ("寫於2023-10-092023-09-19更新", "二零二三年十月九日二零二三年九月十九日"),
        ("電話：2123 4567／2123 4568", "二一二三，四五六七，二一二三，四五六八"),
        ("whatsapp+85261234567搵我", "加八五二，六一二三，四五六七"),
        ("約翰福音3:16-18", "三章十六至十八節"),
        ("80%=100%-20%", "百分之八十等於百分之一百減百分之二十"),
        ("單位12樓1205-06室", "一二零五至零六室"),
        ("每月8000-9000元", "八千至九千元"),
        ("耗資US$3.5 billion", "三十五億美元"),
        ("搭101X線", "一零一X"),
        ("80年代同90後", "八十年代同九十後"),
        ("去759買零食", "去七五九買零食"),
        ("等2,3個月先有貨", "等兩三個月"),
        ("加咗1x%人工", "百分之十幾人工"),
        ("佢真係on99", "on九九"),
        ("颱風編號11W喺南海形成", "十一W"),
        ("枱燈用9W燈膽", "九瓦"),
        ("喺商場2樓1208號舖", "二樓一二零八號舖"),
        ("新出嘅波音737同寶馬320", "波音七三七同寶馬三二零"),
        ("安橋5009 AV Amp好好聲", "五零零九 AV"),
        ("撳*123#查數", "星號一二三井號"),
        ("熱線1823、18222同999", "一八二三、一八二二二同九九九"),
        ("戶口號碼123-456789-001", "一二三，四五六七八九，零零一"),
        ("會議ID: 823 4455 6677", "八二三，四四五五，六六七七"),
        ("朝早9.30開會", "朝早九點半開會"),
        ("時間：7.30-9.00", "七點半至九點"),
        ("以21-19、15-21、21-17勝出", "十五比二十一"),
        ("日期 25 / 12 / 2023", "二零二三年十二月二十五日"),
        ("5D4N旅行團", "五日四夜"),
        ("PS4同iPhone 6S", "PS four 同 iPhone six S"),
        ("Top10酒店，Page 3 Girl", "Top ten 酒店，Page three Girl"),
        ("阿仔讀K2，由K2巴士站行過去", "K two，由 K二巴士站"),
    ],
)
def test_what_people_write(reader, text, part):
    assert part in reader.read(text)


@pytest.mark.parametrize(
    "text",
    [
        "縮IV既威力",
        "關閉個Mon",
        "好開心～今日去玩",
        "佢相信－佢嘅工作",
        "BBC同GST",
        "男/女朋友",
        "miss咗班機 @$%^",
    ],
)
def test_words_that_only_look_like_short_forms_stay(reader, text):
    assert reader.read(text) == text


def test_addresses_of_pages_and_mail_stay(reader):
    said = reader.read("電郵info24@abc.com.hk或致電2345 6789，睇https://abc.hk/2024/12")
    assert "info24@abc.com.hk" in said
    assert "https://abc.hk/2024/12" in said
    assert "二三四五，六七八九" in said


@pytest.mark.parametrize(
    ("number", "said"),
    [
        ("21", "二十一"),
        ("110", "一百一十"),
        ("1010", "一千零一十"),
        ("100005", "十萬零五"),
        ("2000000000000", "二萬億"),
    ],
)
def test_counts(reader, number, said):
    assert reader.read(f"共{number}人") == f"共{said}人"


@pytest.mark.parametrize(
    ("text", "part"),
    [
        ("評分：4.7/5", "五分之四點七"),
        ("80s音樂", "八十年代"),
        ("404 Plant", "四零四 Plant"),
        ("比例 1:1.5", "一比一點五"),
        ("x4", "乘四"),
        ("2hr30min", "三十分鐘"),
        ("￥500", "五百"),
    ],
)
def test_units_dates_codes_and_scores(reader, text, part):
    assert part in reader.read(text)
