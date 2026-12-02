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

QUESTION_GROUPS = [
    (
        "Diem_HocTap",
        "Nhóm A: Áp lực học tập và khối lượng công việc",
        "Tác nhân từ chương trình học, thi cử và quản lý thời gian.",
        [
            "Q1. Bạn cảm thấy khối lượng bài tập, đồ án và lịch thi vượt quá khả năng xử lý của bản thân trong quỹ thời gian hiện có.",
            "Q2. Bạn gặp khó khăn trong việc tập trung sâu vào bài học hoặc thường xuyên trì hoãn dù biết hạn chót (deadline) đang đến gần.",
            "Q3. Bạn lo lắng rằng kết quả học tập hiện tại sẽ ảnh hưởng tiêu cực đến mục tiêu điểm số, học bổng hoặc cơ hội nghề nghiệp tương lai.",
            "Q4. Bạn cảm thấy thời gian dành cho việc học chiếm trọn lịch trình khiến bạn không còn khoảng trống để nghỉ ngơi hoặc theo đuổi sở thích cá nhân.",
        ],
    ),
    (
        "Diem_KyVong",
        "Nhóm B: Kỳ vọng bản thân và áp lực xã hội",
        "Áp lực từ kỳ vọng, sự so sánh đồng trang lứa và chủ nghĩa hoàn hảo.",
        [
            "Q5. Bạn cảm thấy áp lực phải đáp ứng kỳ vọng của gia đình hoặc thầy cô về thành tích học tập và sự thành công.",
            "Q6. Bạn thường tự so sánh tiến độ, thành tích của mình với bạn bè đồng trang lứa và cảm thấy bản thân đang tụt lại phía sau.",
            "Q7. Bạn tự trách móc hoặc dằn vặt bản thân kéo dài mỗi khi mắc sai lầm nhỏ hoặc không đạt được kết quả như kỳ vọng ban đầu.",
            "Q8. Bạn ngại chia sẻ những khó khăn, bế tắc trong học tập với gia đình hoặc bạn bè vì sợ bị đánh giá là yếu kém.",
        ],
    ),
    (
        "Diem_CamXuc",
        "Nhóm C: Phản ứng cảm xúc và khả năng kiểm soát",
        "Cảm giác quá tải tinh thần và khả năng điều tiết cảm xúc.",
        [
            "Q9. Bạn cảm thấy bồn chồn, lo âu hoặc dễ cáu gắt trước những tình huống phát sinh ngoài kế hoạch trong học tập và cuộc sống.",
            "Q10. Bạn có cảm giác mọi việc đang chất đống và vượt khỏi tầm kiểm soát của bản thân.",
            "Q11. Ngay cả khi đang nghỉ ngơi, tâm trí bạn vẫn bị cuốn vào những suy nghĩ lo âu về bài vở hoặc các việc chưa hoàn thành.",
            "Q12. Bạn cảm thấy mất động lực, trống rỗng hoặc giảm hứng thú với những môn học, hoạt động từng yêu thích.",
        ],
    ),
    (
        "Diem_TheChat",
        "Nhóm D: Biểu hiện thể chất và rối loạn sinh hoạt",
        "Biểu hiện về giấc ngủ, năng lượng và thói quen sinh hoạt.",
        [
            "Q13. Bạn gặp các vấn đề về giấc ngủ (khó vào giấc, ngủ chập chờn, thức giấc giữa đêm hoặc dậy sớm nhưng vẫn mệt mỏi).",
            "Q14. Bạn thường xuyên cảm thấy cạn kiệt năng lượng, đau đầu, căng cứng cơ vai gáy hoặc rối loạn tiêu hóa khi bước vào giai đoạn căng thẳng.",
            "Q15. Thói quen ăn uống hoặc sinh hoạt của bạn bị xáo trộn rõ rệt (bỏ bữa, ăn uống thiếu kiểm soát hoặc phụ thuộc vào cà phê/đồ uống tăng lực để thức khuya).",
        ],
    ),
]

QUESTIONS = [
    question
    for _, _, _, group_questions in QUESTION_GROUPS
    for question in group_questions
]

LIKERT_LABELS = {
    1: "Không bao giờ / Hoàn toàn không đúng",
    2: "Hiếm khi / Ít khi đúng",
    3: "Thỉnh thoảng / Phân vân",
    4: "Thường xuyên / Khá đúng",
    5: "Rất thường xuyên / Hoàn toàn đúng",
}

DATA_COLUMNS = [
    "Thời gian khảo sát",
    "Họ tên hoặc mã số",
    "Lớp",
    *QUESTIONS,
    *(group_key for group_key, _, _, _ in QUESTION_GROUPS),
    "Tong_Diem",
    "Muc_do",
]

LEVELS = [
    (30, "Mức độ thấp (Cân bằng tốt)"),
    (48, "Mức độ trung bình (Có dấu hiệu áp lực)"),
    (62, "Mức độ cao (Cần điều chỉnh sớm)"),
    (75, "Mức độ rất cao (Báo động quá tải)"),
]

RECOMMENDATIONS = {
    "Mức độ thấp (Cân bằng tốt)": [
        "Duy trì nhịp độ học tập hiện tại và tiếp tục giữ thói quen ngủ đủ giấc.",
        "Chia nhỏ mục tiêu trong tuần để dễ theo dõi và duy trì khoảng nghỉ hợp lý.",
    ],
    "Mức độ trung bình (Có dấu hiệu áp lực)": [
        "Thử quản lý thời gian bằng Pomodoro 25/5 và ma trận Eisenhower để ưu tiên việc cần làm.",
        "Giảm bớt việc so sánh bản thân với bạn bè; mỗi người có tiến độ và hoàn cảnh riêng.",
        "Dành ít nhất 30 phút mỗi ngày cho vận động hoặc thư giãn phù hợp với em.",
    ],
    "Mức độ cao (Cần điều chỉnh sớm)": [
        "Rà soát lịch học và cắt giảm hoặc lùi các đầu việc chưa cấp bách.",
        "Thử hít thở chậm hoặc viết nhật ký để nhận diện cảm xúc; dừng lại nếu thấy khó chịu.",
        "Chia sẻ với bạn bè đáng tin cậy, cố vấn học tập hoặc nhân viên tư vấn học đường.",
    ],
    "Mức độ rất cao (Báo động quá tải)": [
        "Ưu tiên phục hồi thể chất và giấc ngủ; tạm giảm tải các việc không thiết yếu.",
        "Kết nối với chuyên viên tham vấn tâm lý học đường hoặc phòng công tác sinh viên để được hỗ trợ.",
        "Nếu em cảm thấy không an toàn, hãy báo ngay với người đáng tin cậy ở gần và liên hệ dịch vụ khẩn cấp tại địa phương.",
    ],
}


def classify_score(score: int) -> str:
    """Phân loại tổng điểm của 15 câu hỏi theo bốn mức."""
    if not 15 <= score <= 75:
        raise ValueError("Tổng điểm phải nằm trong khoảng từ 15 đến 75.")
    for upper_bound, level in LEVELS:
        if score <= upper_bound:
            return level
    raise ValueError("Tổng điểm phải nằm trong khoảng từ 15 đến 75.")


def calculate_group_scores(answers: dict[str, int]) -> dict[str, int]:
    """Tính tổng điểm trả lời cho từng nhóm câu hỏi."""
    return {
        group_key: sum(answers[question] for question in group_questions)
        for group_key, _, _, group_questions in QUESTION_GROUPS
    }


def load_data() -> pd.DataFrame:
    """Đọc CSV; trả về bảng rỗng nếu tệp chưa tồn tại hoặc chưa có dữ liệu."""
    if not DATA_FILE.exists() or DATA_FILE.stat().st_size == 0:
        return pd.DataFrame(columns=DATA_COLUMNS)

    try:
        data = pd.read_csv(DATA_FILE)
    except pd.errors.EmptyDataError:
        return pd.DataFrame(columns=DATA_COLUMNS)

    if all(column in data.columns for column in DATA_COLUMNS):
        extra_columns = [column for column in data.columns if column not in DATA_COLUMNS]
        return data[[*DATA_COLUMNS, *extra_columns]]

    legacy_metadata = [
        "Thời gian khảo sát",
        "Họ tên hoặc mã số",
        "Lớp",
        "Tổng điểm",
        "Mức độ",
    ]
    legacy_question_columns = [
        column for column in data.columns if column not in legacy_metadata
    ]
    if (
        all(column in data.columns for column in legacy_metadata)
        and len(legacy_question_columns) == 6
    ):
        for column in DATA_COLUMNS:
            if column not in data.columns:
                data[column] = pd.NA
        extra_columns = [column for column in data.columns if column not in DATA_COLUMNS]
        return data[[*DATA_COLUMNS, *extra_columns]]

    missing_columns = [column for column in DATA_COLUMNS if column not in data.columns]
    raise ValueError(
        "Tệp dữ liệu không khớp với biểu mẫu 15 câu hỏi; thiếu các cột: "
        + ", ".join(missing_columns)
    )


def save_response(response: dict[str, Any]) -> None:
    """Lưu phản hồi mới, giữ nguyên cả dữ liệu từ biểu mẫu cũ nếu có."""
    existing_data = load_data()
    columns = list(dict.fromkeys([*DATA_COLUMNS, *existing_data.columns]))
    combined_data = pd.concat(
        [
            existing_data.reindex(columns=columns),
            pd.DataFrame([response]).reindex(columns=columns),
        ],
        ignore_index=True,
    )
    combined_data.to_csv(DATA_FILE, index=False, encoding="utf-8-sig")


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
        1. Trả lời 15 câu hỏi trong tab **Khảo sát** theo cảm nhận gần đây.
        2. Xem điểm, biểu đồ và gợi ý trong tab **Kết quả & Đề xuất**.
        3. Giáo viên/cán bộ được cấp quyền có thể xem thống kê trong tab **Quản lý**.

        Mỗi câu được chấm từ **1** (không bao giờ/hoàn toàn không đúng) đến
        **5** (rất thường xuyên/hoàn toàn đúng). Điểm cao hơn thể hiện nhiều
        dấu hiệu căng thẳng được ghi nhận hơn.
        """
    )


def render_survey() -> None:
    """Hiển thị biểu mẫu và kiểm tra dữ liệu trước khi lưu."""
    st.header("Khảo sát mức độ căng thẳng")
    st.caption(
        "Chọn một mức độ cho mỗi câu. Đây là khảo sát tự đánh giá tham khảo, "
        "không phải bản PSS/ERQ đã được thẩm định."
    )

    with st.form("stress_survey"):
        student_id = st.text_input(
            "Họ tên hoặc mã số",
            max_chars=100,
            help="Chỉ nhập thông tin cần thiết theo hướng dẫn của đơn vị.",
        )
        class_name = st.text_input("Lớp / nhóm / đơn vị", max_chars=50)
        answers: dict[str, int | None] = {}

        for group_key, group_title, group_description, group_questions in QUESTION_GROUPS:
            st.markdown(f"#### {group_title}")
            st.caption(group_description)
            for question in group_questions:
                answers[question] = st.selectbox(
                    question,
                    options=[None, *LIKERT_LABELS.keys()],
                    format_func=lambda value: (
                        "Chọn mức độ"
                        if value is None
                        else f"{value} điểm - {LIKERT_LABELS[value]}"
                    ),
                    key=f"answer_{group_key}_{question.split('.', maxsplit=1)[0]}",
                )

        submitted = st.form_submit_button(
            "Gửi kết quả và phân tích", type="primary", width="stretch"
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
    group_scores = calculate_group_scores(scores)
    total = sum(scores.values())
    level = classify_score(total)
    response: dict[str, Any] = {
        "Thời gian khảo sát": datetime.now().astimezone().isoformat(timespec="seconds"),
        "Họ tên hoặc mã số": student_id.strip(),
        "Lớp": class_name.strip(),
        **scores,
        **group_scores,
        "Tong_Diem": total,
        "Muc_do": level,
    }

    try:
        save_response(response)
    except (OSError, ValueError, pd.errors.ParserError) as error:
        st.error(f"Không thể lưu kết quả vào {DATA_FILE.name}: {error}")
        return

    st.session_state["latest_result"] = response
    st.session_state["result_saved_notice"] = True
    st.session_state["navigate_to_results"] = True
    st.rerun()


def render_results() -> None:
    """Hiển thị kết quả cá nhân gần nhất trong phiên hiện tại."""
    st.header("Kết quả & Đề xuất")
    result = st.session_state.get("latest_result")
    if not result:
        st.info("Em hãy hoàn thành khảo sát để xem kết quả tại đây.")
        return

    if st.session_state.pop("result_saved_notice", False):
        st.success("Đã lưu kết quả khảo sát. Dưới đây là phần phân tích của bạn.")

    total = int(result["Tong_Diem"])
    level = str(result["Muc_do"])
    st.metric("Tổng điểm khảo sát", f"{total}/75", level)
    st.caption(
        "Mức điểm chỉ phản ánh câu trả lời tại thời điểm khảo sát, "
        "không phải kết luận y khoa hay chẩn đoán."
    )

    group_results = []
    for group_key, group_title, _, group_questions in QUESTION_GROUPS:
        group_score = int(result[group_key])
        group_results.append(
            {
                "key": group_key,
                "title": group_title,
                "short_title": group_title.split(": ", maxsplit=1)[-1],
                "score": group_score,
                "average": group_score / len(group_questions),
                "question_count": len(group_questions),
            }
        )

    st.subheader("Điểm theo nhóm khía cạnh")
    for row_start in range(0, len(group_results), 2):
        group_columns = st.columns(2)
        for column, group in zip(
            group_columns, group_results[row_start : row_start + 2]
        ):
            with column:
                st.markdown(f"**{group['title']}**")
                st.metric(
                    "Điểm nhóm",
                    f"{group['score']}/{group['question_count'] * 5}",
                    f"Trung bình {group['average']:.2f}/5",
                )
    highest_group = max(group_results, key=lambda group: group["average"])
    st.info(
        f"Nhóm có điểm trung bình cao nhất hiện tại: **{highest_group['short_title']}**. "
        "Đây là gợi ý để tự nhìn nhận, không khẳng định nguyên nhân duy nhất."
    )

    chart_data = pd.DataFrame(
        {
            "Nhóm": [group["title"].split(": ", maxsplit=1)[0] for group in group_results],
            "Khía cạnh": [group["short_title"] for group in group_results],
            "Điểm trung bình": [group["average"] for group in group_results],
        }
    )
    chart = px.bar(
        chart_data,
        x="Nhóm",
        y="Điểm trung bình",
        color="Nhóm",
        text="Điểm trung bình",
        hover_data={"Khía cạnh": True},
        range_y=[0, 5],
        color_discrete_sequence=["#B8B4E5", "#A8D9C6", "#F0D48A", "#E9B5C4"],
        title="Điểm trung bình theo nhóm (1–5)",
    )
    chart.update_traces(
        texttemplate="%{y:.2f}",
        textposition="outside",
        marker_line_color="#E6EAF3",
        marker_line_width=1,
    )
    chart.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": "#34405E"},
        showlegend=False,
        xaxis={
            "title": None,
            "categoryorder": "array",
            "categoryarray": ["Nhóm A", "Nhóm B", "Nhóm C", "Nhóm D"],
        },
        yaxis={
            "title": "Điểm trung bình",
            "range": [0, 5],
            "dtick": 1,
            "gridcolor": "#E8EAF3",
        },
        margin={"l": 8, "r": 8, "t": 56, "b": 8},
    )
    st.plotly_chart(chart, width="stretch", key="results_group_columns")

    st.subheader(f"Gợi ý dành cho {level.lower()}")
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

    all_data = data.copy()
    numeric_columns = ["Tong_Diem", *(group_key for group_key, _, _, _ in QUESTION_GROUPS)]
    for column in numeric_columns:
        all_data[column] = pd.to_numeric(all_data[column], errors="coerce")
    data = all_data.dropna(subset=numeric_columns)

    if data.empty:
        st.info(
            "Chưa có phản hồi hợp lệ theo bộ câu hỏi 15 câu để thống kê. "
            "Các phản hồi từ biểu mẫu cũ vẫn được giữ lại trong tệp CSV."
        )
    else:
        if len(data) < len(all_data):
            st.caption(
                f"Bỏ qua {len(all_data) - len(data)} phản hồi cũ hoặc chưa đủ dữ liệu "
                "nhóm khi tính thống kê; các phản hồi này vẫn được giữ trong tệp CSV."
            )

        group_averages = []
        for group_key, group_title, _, group_questions in QUESTION_GROUPS:
            group_averages.append(
                {
                    "Nhóm khía cạnh": group_title.split(": ", maxsplit=1)[-1],
                    "Điểm trung bình (1–5)": (
                        data[group_key].mean() / len(group_questions)
                    ),
                }
            )
        group_summary = pd.DataFrame(group_averages).sort_values(
            "Điểm trung bình (1–5)", ascending=False
        )
        highest_group = group_summary.iloc[0]

        metric_col, average_col, group_col = st.columns(3)
        metric_col.metric("Số lượt khảo sát", len(data))
        average_col.metric("Điểm trung bình", f"{data['Tong_Diem'].mean():.1f}/75")
        group_col.metric(
            "Nhóm điểm TB cao nhất",
            highest_group["Nhóm khía cạnh"],
            f"{highest_group['Điểm trung bình (1–5)']:.2f}/5",
        )

        st.subheader("Phân tích theo nhóm khía cạnh")
        st.caption(
            "Dùng điểm trung bình mỗi câu (1–5) để so sánh công bằng giữa các nhóm "
            "có số câu hỏi khác nhau."
        )
        st.dataframe(group_summary.round(2), width="stretch", hide_index=True)
        group_chart = px.bar(
            group_summary,
            x="Điểm trung bình (1–5)",
            y="Nhóm khía cạnh",
            orientation="h",
            range_x=[0, 5],
            text="Điểm trung bình (1–5)",
            color="Điểm trung bình (1–5)",
            color_continuous_scale=["#A8E6CF", "#F6D98B", "#F2B5C4"],
            range_color=[1, 5],
            title="Điểm trung bình theo nhóm",
        )
        group_chart.update_layout(
            yaxis={"categoryorder": "total ascending", "title": None},
            xaxis={"title": None, "gridcolor": "#E8EAF3"},
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font={"color": "#34405E"},
            coloraxis_showscale=False,
            margin={"l": 8, "r": 8, "t": 48, "b": 8},
        )
        st.plotly_chart(group_chart, width="stretch", key="admin_group_scores")

        class_summary = (
            data.groupby("Lớp", dropna=False)["Tong_Diem"]
            .agg(["count", "mean"])
            .rename(columns={"count": "Số lượt khảo sát", "mean": "Điểm trung bình"})
            .reset_index()
        )
        class_summary["Điểm trung bình"] = class_summary["Điểm trung bình"].round(1)
        st.subheader("Thống kê theo lớp / nhóm / đơn vị")
        st.dataframe(class_summary, width="stretch", hide_index=True)

    st.download_button(
        "Tải dữ liệu CSV",
        data=all_data.to_csv(index=False).encode("utf-8-sig"),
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
    if st.session_state.pop("navigate_to_results", False):
        st.session_state["main_navigation"] = "Kết quả & Đề xuất"

    home_tab, survey_tab, results_tab, admin_tab = st.tabs(
        ["Giới thiệu", "Khảo sát", "Kết quả & Đề xuất", "Quản lý"],
        key="main_navigation",
        default="Giới thiệu",
        on_change="rerun",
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
