"""Ứng dụng khảo sát và phân tích mức độ căng thẳng của học sinh."""

from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.express as px
import streamlit as st


# Tất cả dữ liệu được lưu cục bộ cạnh ứng dụng.
DATA_FILE = Path(__file__).with_name("stress_data.csv")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "").strip()

QUESTIONS = [
    "Em cảm thấy áp lực vì khối lượng bài tập hoặc lịch học.",
    "Em lo lắng về điểm số, bài kiểm tra hoặc kết quả học tập.",
    "Em thường cảm thấy thiếu ngủ hoặc mệt mỏi vì việc học.",
    "Em khó tập trung hoặc khó thư giãn do lo nghĩ chuyện học.",
    "Em cảm thấy căng thẳng trong mối quan hệ với bạn bè.",
    "Em cảm thấy căng thẳng khi giao tiếp với thầy cô.",
]

LIKERT_LABELS = {
    1: "Không bao giờ",
    2: "Hiếm khi",
    3: "Thỉnh thoảng",
    4: "Thường xuyên",
    5: "Gần như luôn luôn",
}

DATA_COLUMNS = [
    "Thời gian khảo sát",
    "Họ tên hoặc mã số",
    "Lớp",
    *QUESTIONS,
    "Tổng điểm",
    "Mức độ",
]

LEVELS = [
    (11, "Thấp"),
    (17, "Trung bình"),
    (23, "Cao"),
    (30, "Báo động"),
]

RECOMMENDATIONS = {
    "Thấp": [
        "Duy trì giờ ngủ đều đặn, nghỉ giải lao và các hoạt động em yêu thích.",
        "Ghi lại việc cần làm; chia bài tập thành các phần nhỏ để dễ bắt đầu.",
        "Thử Pomodoro: học tập trung 25 phút, nghỉ 5 phút; điều chỉnh cho phù hợp.",
    ],
    "Trung bình": [
        "Lập danh sách việc theo mức độ ưu tiên và chia nhiệm vụ lớn thành bước nhỏ.",
        "Thử Pomodoro: tập trung 25 phút, nghỉ 5 phút; sau 4 lượt nghỉ dài hơn.",
        "Thử hít vào nhẹ nhàng 4 nhịp, thở ra 6 nhịp trong vài phút; dừng lại nếu khó chịu.",
        "Trao đổi với người thân, giáo viên hoặc người em tin tưởng về điều đang gây áp lực.",
    ],
    "Cao": [
        "Tạm chia nhỏ việc học và ưu tiên ngủ, ăn uống, vận động; tránh cố học liên tục.",
        "Thử thở chậm, thả lỏng vai và nghỉ ngắn ở nơi yên tĩnh nếu thấy phù hợp.",
        "Chủ động trao đổi sớm với cha mẹ/người giám hộ, giáo viên chủ nhiệm hoặc tư vấn học đường.",
        "Cùng người lớn đáng tin cậy rà soát lịch học để giảm tải và tìm hỗ trợ phù hợp.",
    ],
    "Báo động": [
        "Hãy báo ngay với cha mẹ/người giám hộ, giáo viên đáng tin cậy hoặc nhân viên tư vấn học đường.",
        "Nhờ người lớn hỗ trợ sắp xếp gặp chuyên gia sức khỏe tinh thần; em không cần tự giải quyết một mình.",
        "Nếu em đang không an toàn hoặc có ý nghĩ làm hại bản thân, hãy nói ngay với người lớn ở gần và liên hệ dịch vụ khẩn cấp tại địa phương.",
    ],
}


def classify_score(score: int) -> str:
    """Phân loại tổng điểm của 6 câu hỏi theo bốn mức."""
    for upper_bound, level in LEVELS:
        if score <= upper_bound:
            return level
    raise ValueError("Tổng điểm phải nằm trong khoảng từ 6 đến 30.")


def load_data() -> pd.DataFrame:
    """Đọc CSV; trả về bảng rỗng nếu tệp chưa tồn tại hoặc chưa có dữ liệu."""
    if not DATA_FILE.exists() or DATA_FILE.stat().st_size == 0:
        return pd.DataFrame(columns=DATA_COLUMNS)

    try:
        data = pd.read_csv(DATA_FILE)
    except pd.errors.EmptyDataError:
        return pd.DataFrame(columns=DATA_COLUMNS)

    missing_columns = [column for column in DATA_COLUMNS if column not in data.columns]
    if missing_columns:
        raise ValueError(
            "Tệp dữ liệu thiếu các cột bắt buộc: " + ", ".join(missing_columns)
        )
    return data[DATA_COLUMNS]


def save_response(response: dict[str, Any]) -> None:
    """Ghi một phản hồi khảo sát vào cuối tệp CSV."""
    pd.DataFrame([response], columns=DATA_COLUMNS).to_csv(
        DATA_FILE,
        mode="a",
        header=not DATA_FILE.exists() or DATA_FILE.stat().st_size == 0,
        index=False,
        encoding="utf-8-sig",
    )


def show_recommendations(level: str) -> None:
    """Hiển thị lời khuyên ứng với mức điểm vừa nhận."""
    for recommendation in RECOMMENDATIONS[level]:
        st.markdown(f"- {recommendation}")


def render_home() -> None:
    """Giới thiệu mục đích và lưu ý của khảo sát."""
    st.title("Ứng dụng Khảo sát và Phân tích Mức độ Căng thẳng của Học sinh")
    intro_col, illustration_col = st.columns([1.35, 0.65])
    with intro_col:
        st.subheader("Lắng nghe để học tập cân bằng hơn")
        st.write(
            "Ứng dụng giúp học sinh tự nhìn nhận một số áp lực thường gặp trong học tập "
            "và sinh hoạt, từ đó tham khảo gợi ý chăm sóc bản thân và tìm kiếm hỗ trợ."
        )
    with illustration_col:
        st.markdown(
            """
            <div class="hero-illustration" role="img"
                 aria-label="Minh họa học sinh thư giãn bên quyển sách và chậu cây">
              <svg viewBox="0 0 360 250" xmlns="http://www.w3.org/2000/svg">
                <circle cx="181" cy="128" r="103" fill="#F0F1FF"/>
                <circle cx="260" cy="75" r="24" fill="#E4F6F0"/>
                <path d="M66 207h234" stroke="#D8DEEF" stroke-width="5" stroke-linecap="round"/>
                <path d="M128 171c0-25 18-42 45-42s45 17 45 42v32h-90z" fill="#A9E3D0"/>
                <path d="M164 125h20v22h-20z" rx="8" fill="#E9AE8F"/>
                <ellipse cx="174" cy="98" rx="37" ry="42" fill="#F3C6A7"/>
                <path d="M137 99c-5-32 10-53 38-53 27 0 41 18 37 52-9-5-16-16-19-27-12 15-31 23-56 24z" fill="#57445A"/>
                <path d="M153 99h2m39 0h2" stroke="#493C4C" stroke-width="5" stroke-linecap="round"/>
                <path d="M165 115c6 6 13 6 19 0" fill="none" stroke="#C56D68" stroke-width="3" stroke-linecap="round"/>
                <path d="M133 174c-14 3-24 13-27 25m105-25c13 3 22 13 25 25" fill="none" stroke="#E9AE8F" stroke-width="10" stroke-linecap="round"/>
                <path d="M138 189l34-12 34 12-34 13z" fill="#FFFFFF" stroke="#B6BCEB" stroke-width="2"/>
                <path d="M172 178v22" stroke="#D8DDF3" stroke-width="2"/>
                <path d="M78 187h25v18H78z" rx="3" fill="#E9B8C6"/>
                <path d="M83 186c-5-13 3-21 10-27 2 11 1 17-3 23m5 3c1-13 10-17 18-20-2 11-7 17-16 21" fill="none" stroke="#64B99A" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
                <path class="floaty" d="M274 117c-7-8-19 1 0 16 19-15 7-24 0-16z" fill="#F1AFC1"/>
                <path class="sparkle" d="M91 83l3 8 8 3-8 3-3 8-3-8-8-3 8-3z" fill="#F0C96F"/>
                <circle class="sparkle" cx="265" cy="157" r="4" fill="#B5AFFF"/>
              </svg>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.info(
        "Khảo sát chỉ mang tính tham khảo, không phải công cụ chẩn đoán hay thay thế "
        "tư vấn chuyên môn. Nếu em đang gặp khó khăn, hãy chia sẻ với người lớn "
        "đáng tin cậy hoặc nhân viên tư vấn học đường."
    )
    st.markdown(
        """
        **Cách sử dụng**
        1. Trả lời 6 câu hỏi trong tab **Khảo sát** theo cảm nhận gần đây.
        2. Xem điểm, biểu đồ và gợi ý trong tab **Kết quả & Đề xuất**.
        3. Giáo viên/cán bộ được cấp quyền có thể xem thống kê trong tab **Quản lý**.

        Mỗi câu được chấm từ **1 (Không bao giờ)** đến **5 (Gần như luôn luôn)**.
        Điểm cao hơn thể hiện nhiều dấu hiệu căng thẳng được ghi nhận hơn.
        """
    )


def render_survey() -> None:
    """Hiển thị biểu mẫu và kiểm tra dữ liệu trước khi lưu."""
    st.header("Khảo sát mức độ căng thẳng")
    st.caption("Các câu trả lời được lưu trong tệp cục bộ stress_data.csv.")

    with st.form("stress_survey"):
        student_id = st.text_input(
            "Họ tên hoặc mã số học sinh",
            max_chars=100,
            help="Chỉ nhập thông tin cần thiết theo hướng dẫn của nhà trường.",
        )
        class_name = st.text_input("Lớp", max_chars=50)
        answers: dict[str, int | None] = {}

        st.markdown("#### Trong thời gian gần đây, em...")
        for index, question in enumerate(QUESTIONS):
            answers[question] = st.selectbox(
                question,
                options=[None, *LIKERT_LABELS.keys()],
                format_func=lambda value: (
                    "Chọn mức độ" if value is None else f"{value} - {LIKERT_LABELS[value]}"
                ),
                key=f"answer_{index}",
            )

        submitted = st.form_submit_button(
            "Gửi kết quả và Phân tích", type="primary", width="stretch"
        )

    if not submitted:
        return
    if not student_id.strip() or not class_name.strip():
        st.error("Vui lòng nhập họ tên/mã số học sinh và lớp.")
        return
    if any(answer is None for answer in answers.values()):
        st.error("Vui lòng chọn mức độ cho tất cả câu hỏi.")
        return

    scores = {question: int(answer) for question, answer in answers.items()}
    total = sum(scores.values())
    level = classify_score(total)
    response: dict[str, Any] = {
        "Thời gian khảo sát": datetime.now().astimezone().isoformat(timespec="seconds"),
        "Họ tên hoặc mã số": student_id.strip(),
        "Lớp": class_name.strip(),
        **scores,
        "Tổng điểm": total,
        "Mức độ": level,
    }

    try:
        save_response(response)
    except OSError as error:
        st.error(f"Không thể lưu kết quả vào {DATA_FILE.name}: {error}")
        return

    st.session_state["latest_result"] = response
    st.success("Đã lưu kết quả khảo sát. Mở tab **Kết quả & Đề xuất** để xem phân tích.")


def render_results() -> None:
    """Hiển thị kết quả cá nhân gần nhất trong phiên hiện tại."""
    st.header("Kết quả & Đề xuất")
    result = st.session_state.get("latest_result")
    if not result:
        st.info("Em hãy hoàn thành khảo sát để xem kết quả tại đây.")
        return

    total = int(result["Tổng điểm"])
    level = str(result["Mức độ"])
    st.metric("Tổng điểm căng thẳng", f"{total}/30", level)
    st.caption(
        "Mức điểm chỉ phản ánh câu trả lời tại thời điểm khảo sát, "
        "không phải kết luận y khoa."
    )

    chart_data = pd.DataFrame(
        {
            "Khía cạnh": QUESTIONS,
            "Điểm (1–5)": [int(result[question]) for question in QUESTIONS],
        }
    )
    chart = px.bar(
        chart_data,
        x="Điểm (1–5)",
        y="Khía cạnh",
        orientation="h",
        range_x=[0, 5],
        text="Điểm (1–5)",
        color="Điểm (1–5)",
        color_continuous_scale=["#A8E6CF", "#F6D98B", "#F2B5C4"],
        range_color=[1, 5],
        title="Các khía cạnh em đã tự đánh giá",
    )
    chart.update_layout(
        yaxis={"categoryorder": "total ascending", "title": None},
        xaxis={"title": None, "gridcolor": "#E8EAF3"},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": "#34405E"},
        coloraxis_showscale=False,
        margin={"l": 8, "r": 8, "t": 48, "b": 8},
    )
    st.plotly_chart(chart, width="stretch")

    st.subheader(f"Gợi ý dành cho mức độ {level.lower()}")
    show_recommendations(level)


def render_admin() -> None:
    """Hiển thị thống kê tổng hợp sau khi xác thực mật khẩu quản trị."""
    st.header("Quản lý dữ liệu khảo sát")
    st.warning(
        "Dữ liệu có thể chứa thông tin cá nhân và chỉ nên được xem bởi người có thẩm quyền. "
        "Tệp CSV được lưu trên máy chạy ứng dụng."
    )
    if not ADMIN_PASSWORD:
        st.info(
            "Tab quản lý đang khóa. Quản trị viên cần đặt biến môi trường "
            "ADMIN_PASSWORD trước khi chạy ứng dụng; xem README.md."
        )
        return

    entered_password = st.text_input(
        "Mật khẩu quản trị", type="password", key="admin_password"
    )
    if not entered_password:
        st.info("Nhập mật khẩu quản trị để xem thống kê.")
        return
    if entered_password != ADMIN_PASSWORD:
        st.error("Mật khẩu quản trị không chính xác.")
        return

    try:
        data = load_data()
    except (OSError, ValueError, pd.errors.ParserError) as error:
        st.error(f"Không thể đọc dữ liệu khảo sát: {error}")
        return

    if data.empty:
        st.info("Chưa có dữ liệu khảo sát.")
        return

    data["Tổng điểm"] = pd.to_numeric(data["Tổng điểm"], errors="coerce")
    data = data.dropna(subset=["Tổng điểm"])
    if data.empty:
        st.info("Tệp chưa có điểm khảo sát hợp lệ.")
        return

    metric_col, average_col = st.columns(2)
    metric_col.metric("Số lượt khảo sát", len(data))
    average_col.metric("Điểm trung bình", f"{data['Tổng điểm'].mean():.1f}/30")

    class_summary = (
        data.groupby("Lớp", dropna=False)["Tổng điểm"]
        .agg(["count", "mean"])
        .rename(columns={"count": "Số lượt khảo sát", "mean": "Điểm trung bình"})
        .reset_index()
    )
    class_summary["Điểm trung bình"] = class_summary["Điểm trung bình"].round(1)
    st.subheader("Thống kê theo lớp")
    st.dataframe(class_summary, width="stretch", hide_index=True)

    st.download_button(
        "Tải dữ liệu CSV",
        data=data.to_csv(index=False).encode("utf-8-sig"),
        file_name="stress_data.csv",
        mime="text/csv",
    )


def main() -> None:
    """Cấu hình giao diện và điều hướng các khu vực của ứng dụng."""
    st.set_page_config(
        page_title="Khảo sát căng thẳng học sinh",
        page_icon="📚",
        layout="wide",
    )
    st.markdown(
        """
        <style>
        :root {
            --ink: #34415D;
            --muted: #53617A;
            --purple: #7772C9;
            --teal: #579D8E;
            --line: #E6EAF3;
        }
        .stApp {
            background:
                radial-gradient(ellipse at 8% 0%, rgba(190, 191, 241, .16), transparent 34rem),
                radial-gradient(ellipse at 95% 12%, rgba(190, 231, 218, .20), transparent 30rem),
                #FBFCFE;
            color: var(--ink);
        }
        .block-container {max-width: 1100px; padding-top: 2rem; padding-bottom: 3rem;}
        h1, h2, h3 {color: var(--ink); letter-spacing: -.025em;}
        h1 {-webkit-text-fill-color: var(--ink);}
        p, label, [data-testid="stCaptionContainer"] {color: var(--muted);}
        .hero-illustration {display: flex; justify-content: center; align-items: center; padding: .2rem 0 .6rem;}
        .hero-illustration svg {display: block; width: 100%; max-width: 340px; height: auto;}
        .floaty {transform-box: fill-box; transform-origin: center; animation: gentle-float 3s ease-in-out infinite;}
        .sparkle {transform-box: fill-box; transform-origin: center; animation: gentle-twinkle 2.4s ease-in-out infinite alternate;}
        @keyframes gentle-float {50% {transform: translateY(-5px);}}
        @keyframes gentle-twinkle {to {opacity: .45; transform: scale(.82);}}
        .stTabs [data-baseweb="tab-list"] {
            gap: .45rem;
            padding: .45rem;
            background: rgba(255, 255, 255, .88);
            border: 1px solid var(--line);
            border-radius: 16px;
            box-shadow: 0 8px 24px rgba(52, 65, 93, .035);
        }
        .stTabs [data-baseweb="tab"] {
            height: 2.8rem;
            padding: 0 1rem;
            color: var(--muted);
            border-radius: 11px;
        }
        .stTabs [aria-selected="true"] {
            color: #464574 !important;
            background: #EEEDFF;
        }
        [data-testid="stForm"] {
            padding: 1.25rem 1.4rem;
            background: rgba(255, 255, 255, .94);
            border: 1px solid var(--line);
            border-radius: 18px;
            box-shadow: 0 12px 32px rgba(52, 65, 93, .035);
        }
        [data-testid="stMetric"] {
            padding: 1rem 1.2rem;
            background: linear-gradient(135deg, #FFFFFF, #F5F4FF);
            border: 1px solid #E9E8F8;
            border-radius: 16px;
        }
        [data-testid="stAlert"] {border-radius: 14px;}
        [data-testid="stBaseButton-primary"] {
            border: 1px solid #E3E2F8;
            border-radius: 11px;
            color: #464574;
            background: linear-gradient(110deg, #F0EFFF, #E9F6F1);
            box-shadow: 0 4px 12px rgba(90, 100, 150, .08);
        }
        [data-testid="stBaseButton-primary"]:hover {
            border-color: #D7D5F1;
            color: #39385F;
            background: linear-gradient(110deg, #E8E7FF, #DFF2EA);
            box-shadow: 0 6px 15px rgba(90, 100, 150, .12);
        }
        [data-baseweb="select"] > div, [data-baseweb="input"] > div {
            border-color: #DDE3EF;
            border-radius: 10px;
        }
        [data-baseweb="select"] > div:focus-within, [data-baseweb="input"] > div:focus-within {
            border-color: #AAA8DB;
            box-shadow: 0 0 0 2px rgba(119, 114, 201, .12);
        }
        @media (max-width: 640px) {
            .block-container {padding: 1.2rem 1rem 2rem;}
            .stTabs [data-baseweb="tab"] {padding: 0 .65rem; font-size: .85rem;}
            [data-testid="stForm"] {padding: 1rem;}
        }
        @media (prefers-reduced-motion: reduce) {
            .floaty, .sparkle {animation: none;}
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    home_tab, survey_tab, results_tab, admin_tab = st.tabs(
        ["Giới thiệu", "Khảo sát", "Kết quả & Đề xuất", "Quản lý"]
    )
    with home_tab:
        render_home()
    with survey_tab:
        render_survey()
    with results_tab:
        render_results()
    with admin_tab:
        render_admin()


if __name__ == "__main__":
    main()
