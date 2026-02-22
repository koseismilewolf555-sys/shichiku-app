# -*- coding: utf-8 -*-
"""
四柱推命（Four Pillars of Destiny）鑑定アプリ
年柱・月柱・日柱・時柱の干支を計算して表示するプロトタイプ
"""
import streamlit as st
from datetime import date, timedelta
from typing import Optional

# ========== 定数定義 ==========
# 六十干支リスト（1〜60）。占術理論.md の基準に準拠
KANSHI_LIST = [
    "甲子", "乙丑", "丙寅", "丁卯", "戊辰", "己巳", "庚午", "辛未", "壬申", "癸酉",
    "甲戌", "乙亥", "丙子", "丁丑", "戊寅", "己卯", "庚辰", "辛巳", "壬午", "癸未",
    "甲申", "乙酉", "丙戌", "丁亥", "戊子", "己丑", "庚寅", "辛卯", "壬辰", "癸巳",
    "甲午", "乙未", "丙申", "丁酉", "戊戌", "己亥", "庚子", "辛丑", "壬寅", "癸卯",
    "甲辰", "乙巳", "丙午", "丁未", "戊申", "己酉", "庚戌", "辛亥", "壬子", "癸丑",
    "甲寅", "乙卯", "丙辰", "丁巳", "戊午", "己未", "庚申", "辛酉", "壬戌", "癸亥",
]

# 日柱計算の基準日: 1993年9月9日 = 癸巳 (30)
BASE_DATE = date(1993, 9, 9)
BASE_INDEX = 30  # 癸巳

# 節入り日（簡易版：月の切り替わり目安）。節切りは立春で年が変わり、各月は節入りで変わる
# (月, 日) のタプル。この日以降がその節月
SETSUIRI = [
    (1, 6),   # 小寒 〜 丑月
    (2, 4),   # 立春 〜 寅月
    (3, 6),   # 驚蟄 〜 卯月
    (4, 5),   # 清明 〜 辰月
    (5, 6),   # 立夏 〜 巳月
    (6, 6),   # 芒種 〜 午月
    (7, 7),   # 小暑 〜 未月
    (8, 8),   # 立秋 〜 申月
    (9, 8),   # 白露 〜 酉月
    (10, 8),  # 寒露 〜 戌月
    (11, 8),  # 立冬 〜 亥月
    (12, 7),  # 大雪 〜 子月
]


def get_kanshi_index(index: int) -> int:
    """1〜60のインデックスを正規化（0は60として扱う）"""
    if index <= 0:
        return 60
    return index if index <= 60 else ((index - 1) % 60) + 1


def get_effective_date_for_day_pillar(birth_date: date, hour: int, day_boundary_23h: bool) -> date:
    """
    日柱・時柱で使う「実質の日付」を返す。
    節入り23時説: 23:00以降は翌暦日として扱う。
    """
    if not day_boundary_23h:
        return birth_date
    if hour >= 23:
        return birth_date + timedelta(days=1)
    return birth_date


def calc_pillar_day(birth_date: date, effective_date: Optional[date] = None) -> int:
    """
    日柱を計算する。
    計算式: ( (対象日 - 1993/09/09) + 30 ) MOD 60、余り0は60(癸亥)
    effective_date が渡されればそれを使用（23時切り替え用）。
    """
    d = effective_date if effective_date is not None else birth_date
    delta = (d - BASE_DATE).days
    n = (delta + BASE_INDEX) % 60
    return get_kanshi_index(n)


def get_year_for_pillar(birth_date: date) -> int:
    """四柱推命の「年」は立春で変わる。立春(約2/4)前なら前年扱い"""
    m, d = birth_date.month, birth_date.day
    if m < 2 or (m == 2 and d < 4):
        return birth_date.year - 1
    return birth_date.year


def calc_pillar_year(birth_date: date) -> int:
    """年柱を計算。1984年＝甲子(1)の60年周期。立春で年切り替え"""
    y = get_year_for_pillar(birth_date)
    # 1984 が甲子(1) → (y - 1984) % 60 + 1、ただし0のときは60
    n = (y - 1984) % 60
    return get_kanshi_index(n + 1)


def get_month_branch(birth_date: date) -> int:
    """節入りに基づき月の地支（0〜11: 寅=0, 卯=1, ..., 丑=11）を返す"""
    m, d = birth_date.month, birth_date.day
    # SETSUIRI[0]=(1,6)丑月, [1]=(2,4)寅月, [2]=(3,6)卯月, ... [11]=(12,7)子月
    for i in range(len(SETSUIRI) - 1, -1, -1):
        sm, sd = SETSUIRI[i]
        if (m, d) >= (sm, sd):
            return (i - 1) % 12  # i=1→寅0, i=2→卯1, ..., i=0→丑11
    return 11  # 1/1〜1/5 は丑月


def calc_pillar_month(birth_date: date) -> int:
    """月柱を計算。年柱の干から五虎遁で月の干を決める"""
    year_index = calc_pillar_year(birth_date)  # 1〜60
    year_kan = (year_index - 1) % 10   # 十干 0=甲, 1=乙, ..., 9=癸
    month_shi_igen = get_month_branch(birth_date)   # 0=寅, 1=卯, ..., 11=丑（節月順）
    # 六十干支は子=0の十二支順なので変換: 寅0→2, 卯1→3, ..., 酉7→9
    month_shi = (month_shi_igen + 2) % 12   # 子=0,丑=1,...,酉=9,戌=10,亥=11

    # 五虎遁: 寅月の干。甲己→丙(2), 乙庚→戊(4), 丙辛→庚(6), 丁壬→壬(8), 戊癸→甲(0)
    tiger = {0: 2, 1: 4, 2: 6, 3: 8, 4: 0, 5: 2, 6: 4, 7: 6, 8: 8, 9: 0}
    month_kan = (tiger[year_kan] + month_shi_igen) % 10  # 月の干は節月順の支で計算
    # (干, 支) → 六十干支番号（支は子=0順で使用）
    n = (6 * month_kan - 5 * month_shi) % 60
    return get_kanshi_index(n + 1)


def get_hour_branch(hour: int, minute: int) -> int:
    """
    時刻から時辰の地支を返す。23:00〜01:00=子(0), 01:00〜03:00=丑(1), ..., 21:00〜23:00=亥(11)
    """
    h = hour if hour != 0 else 24
    if minute >= 30:
        h += 1
    if h >= 23 or h < 1:
        return 0  # 子
    idx = (h + 1) // 2  # 1,2→1(丑), 3,4→2(寅), ..., 21,22→11(亥)
    return 0 if idx >= 12 else idx


def calc_pillar_hour(
    birth_date: date, hour: int, minute: int, effective_date: Optional[date] = None
) -> int:
    """時柱を計算。日柱の干から五鼠遁で時の干を決める。effective_date で23時切り替えに対応。"""
    day_index = calc_pillar_day(birth_date, effective_date)
    day_kan = (day_index - 1) % 10   # 日干
    hour_shi = get_hour_branch(hour, minute)  # 時支 0=子, ..., 11=亥

    # 五鼠遁: 子の刻の干。甲己→甲(0), 乙庚→丙(2), 丙辛→戊(4), 丁壬→庚(6), 戊癸→壬(8)
    rat = {0: 0, 1: 2, 2: 4, 3: 6, 4: 8, 5: 0, 6: 2, 7: 4, 8: 6, 9: 8}
    hour_kan = (rat[day_kan] + hour_shi) % 10
    n = (6 * hour_kan - 5 * hour_shi) % 60
    return get_kanshi_index(n + 1)


# ========== タイムゾーン・海外用 ==========
TIMEZONE_OPTIONS = {
    "日本（JST UTC+9）": 9,
    "中国・台湾（UTC+8）": 8,
    "香港・シンガポール（UTC+8）": 8,
    "アメリカ西海岸（PST UTC-8）": -8,
    "アメリカ東海岸（EST UTC-5）": -5,
    "イギリス（GMT UTC+0）": 0,
    "その他（下で指定）": None,
}

# ========== 日本の地域別 地方時差（分）：JST にこの分を加えると現地の太陽時になる ==========
# (地域, 都市名, 都道府県, 補正分)
JAPAN_PLACES = [
    ("北海道", "札幌市", "北海道", 25),
    ("北海道", "函館市", "北海道", 23),
    ("北海道", "旭川市", "北海道", 29),
    ("北海道", "釧路市", "北海道", 37),
    ("東北", "盛岡市", "岩手県", 25),
    ("東北", "秋田市", "秋田県", 20),
    ("東北", "仙台市", "宮城県", 23),
    ("関東", "東京", "東京都", 19),
    ("関東", "横浜市", "神奈川県", 19),
    ("中部", "金沢市", "石川県", 7),
    ("中部", "新潟市", "新潟県", 16),
    ("中部", "甲府市", "山梨県", 14),
    ("中部", "静岡市", "静岡県", 14),
    ("中部", "名古屋市", "愛知県", 8),
    ("近畿", "大阪市", "大阪府", 2),
    ("近畿", "京都市", "京都府", 3),
    ("近畿", "明石市", "兵庫県", 0),
    ("中国", "広島市", "広島県", -10),
    ("中国", "岡山市", "岡山県", -4),
    ("四国", "松山市", "愛媛県", -9),
    ("四国", "徳島市", "徳島県", -2),
    ("九州", "北九州市", "福岡県", -16),
    ("九州", "大分市", "大分県", -14),
    ("九州", "長崎市", "長崎県", -20),
    ("九州", "五島市", "長崎県", -25),
    ("九州", "鹿児島市", "鹿児島県", -18),
    ("沖縄", "那覇市", "沖縄県", -29),
    ("沖縄", "石垣市", "沖縄県", -43),
    ("ー", "補正なし（標準時のみ）", "ー", 0),
]


def apply_local_time_offset(hour: int, minute: int, offset_minutes: int) -> tuple[int, int, int]:
    """
    地方時差（分）を加えて、鑑定に使う時刻を返す。
    返り値: (補正後 hour, 補正後 minute, 日付の繰り上げ 0 or 1)。
    """
    total_minutes = hour * 60 + minute + offset_minutes
    if total_minutes < 0:
        total_minutes += 24 * 60
        day_delta = -1
    elif total_minutes >= 24 * 60:
        total_minutes -= 24 * 60
        day_delta = 1
    else:
        day_delta = 0
    h = total_minutes // 60
    m = total_minutes % 60
    return h, m, day_delta


def offset_minutes_from_longitude(longitude_deg: float) -> int:
    """経度（東経を正）から JST との地方時差（分）を概算。日本標準時は東経135度。1度≈4分。"""
    return int(round((longitude_deg - 135.0) * 4))

# ========== Streamlit UI ==========
st.set_page_config(page_title="四柱推命", page_icon="🔮", layout="centered")
st.title("🔮 四柱推命（Four Pillars of Destiny）")
st.caption("生年月日・時刻から年柱・月柱・日柱・時柱の干支を算出します。")

with st.form("input_form"):
    st.subheader("生年月日・時刻")
    c1, c2, c3 = st.columns(3)
    with c1:
        year = st.number_input("西暦", min_value=1900, max_value=2100, value=1990, step=1)
    with c2:
        month = st.number_input("月", min_value=1, max_value=12, value=1, step=1)
    with c3:
        day = st.number_input("日", min_value=1, max_value=31, value=1, step=1)

    c4, c5 = st.columns(2)
    with c4:
        hour = st.number_input("時（0〜23）", min_value=0, max_value=23, value=12, step=1)
    with c5:
        minute = st.number_input("分", min_value=0, max_value=59, value=0, step=1)

    st.subheader("オプション（境界の解釈）")
    place_mode = st.radio(
        "生まれた場所の指定方法",
        options=["海外（タイムゾーン）", "日本（地域で選択）", "日本（緯度・経度で指定）"],
        index=1,
        horizontal=True,
        help="日本国内では地域や経度で地方時差（太陽の位置）が変わります。",
    )

    local_offset_minutes: Optional[int] = None
    place_label = ""

    if place_mode == "海外（タイムゾーン）":
        place_key = st.selectbox(
            "タイムゾーン",
            options=list(TIMEZONE_OPTIONS.keys()),
            index=0,
            help="生まれた場所の標準時。",
        )
        tz_offset = TIMEZONE_OPTIONS[place_key]
        if tz_offset is None:
            tz_offset = st.slider("UTCとの差（時間）", min_value=-12, max_value=14, value=9, step=1)
        place_label = place_key
        # 海外では地方時差は使わない（標準時のみ）
    elif place_mode == "日本（地域で選択）":
        place_options = [
            f"{r} — {city}（{pref}） 補正{off:+d}分" for r, city, pref, off in JAPAN_PLACES
        ]
        place_idx = st.selectbox(
            "地域・都市",
            range(len(place_options)),
            format_func=lambda i: place_options[i],
            index=7,
            help="その地点のJSTとの地方時差（分）を補正に使います。明石市が日本標準時（補正0分）の基準です。",
        )
        _, _, _, local_offset_minutes = JAPAN_PLACES[place_idx]
        _, city, pref, off = JAPAN_PLACES[place_idx]
        place_label = f"{city}（{pref}） 補正{off:+d}分"
        tz_offset = 9
    else:
        col_lat, col_lon = st.columns(2)
        with col_lat:
            latitude = st.number_input(
                "緯度（北緯）",
                min_value=24.0,
                max_value=46.0,
                value=35.65,
                step=0.01,
                format="%.2f",
                help="例: 東京付近 35.65",
            )
        with col_lon:
            longitude = st.number_input(
                "経度（東経）",
                min_value=123.0,
                max_value=146.0,
                value=139.75,
                step=0.01,
                format="%.2f",
                help="例: 東京付近 139.75。日本標準は135°。",
            )
        local_offset_minutes = offset_minutes_from_longitude(longitude)
        place_label = f"緯度{latitude}°N 経度{longitude}°E 補正{local_offset_minutes:+d}分"
        tz_offset = 9

    gender = st.selectbox(
        "性別",
        options=["男性", "女性", "その他・回答しない"],
        index=2,
        help="鑑定の解釈で参照する場合があります。",
    )

    day_boundary = st.radio(
        "「日」の切り替わり時刻（節入り時を考慮するか）",
        options=["0時（暦の日付で切り替え）", "23時（子の刻で切り替え・伝統的な説）"],
        index=0,
        help="日柱・時柱が境界付近の場合、どちらの「日」に含めるかで結果が変わることがあります。",
    )
    day_boundary_23h = "23時" in day_boundary

    submitted = st.form_submit_button("鑑定する")

if submitted:
    try:
        birth_date = date(year, month, day)
    except ValueError:
        st.error("無効な日付です。日付を確認してください。")
    else:
        # 日本の地域／緯度経度の場合は地方時差を加味した時刻・日付を使う
        if local_offset_minutes is not None:
            h_eff, m_eff, day_delta = apply_local_time_offset(hour, minute, local_offset_minutes)
            birth_date_eff = birth_date + timedelta(days=day_delta)
        else:
            h_eff, m_eff = hour, minute
            birth_date_eff = birth_date
            day_delta = 0

        effective_date = get_effective_date_for_day_pillar(birth_date_eff, h_eff, day_boundary_23h)

        y_idx = calc_pillar_year(birth_date_eff)
        m_idx = calc_pillar_month(birth_date_eff)
        d_idx = calc_pillar_day(birth_date_eff, effective_date)
        h_idx = calc_pillar_hour(birth_date_eff, h_eff, m_eff, effective_date)

        time_display = f"{year}年{month}月{day}日 {hour}:{minute:02d}"
        if local_offset_minutes is not None and local_offset_minutes != 0:
            time_display += f" → 補正後 {birth_date_eff} {h_eff}:{m_eff:02d}"

        st.success(f"**{time_display}** の四柱")
        st.markdown("---")
        st.subheader("四柱の結果")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("年柱", KANSHI_LIST[y_idx - 1], f"({y_idx})")
            st.metric("月柱", KANSHI_LIST[m_idx - 1], f"({m_idx})")
        with col2:
            st.metric("日柱", KANSHI_LIST[d_idx - 1], f"({d_idx})")
            st.metric("時柱", KANSHI_LIST[h_idx - 1], f"({h_idx})")
        st.markdown("---")
        if place_mode == "海外（タイムゾーン）":
            tz_disp = tz_offset if tz_offset is not None else 9
            st.caption(f"性別: {gender} ｜ 場所: {place_label} (UTC{tz_disp:+d})")
        else:
            st.caption(f"性別: {gender} ｜ 場所: {place_label}")
        st.caption(
            "※月は節入り（節切り）、年は立春で切り替え。日・時柱は「" + day_boundary + "」で計算。時刻は2時間で1つの地支です。"
        )
