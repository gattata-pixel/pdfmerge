import io
import streamlit as st
from pypdf import PdfReader, PdfWriter

st.set_page_config(
    page_title="PDF 排序與合併工具",
    page_icon="📄",
    layout="centered",
)

st.title("📄 PDF 排序與合併工具")
st.write("上傳多個 PDF 檔案，調整合併順序後即可一鍵合併並下載。")

uploaded_files = st.file_uploader(
    "請選取或拖曳要合併的 PDF 檔案",
    type=["pdf"],
    accept_multiple_files=True,
)

if "file_order" not in st.session_state:
    st.session_state.file_order = []

if uploaded_files:
    # 建立 file_id 對應表，避免同名檔案衝突
    file_map = {f.file_id: f for f in uploaded_files}
    current_ids = list(file_map.keys())

    # 同步排序清單：保留既有順序、移除已刪除檔案、加入新上傳檔案
    st.session_state.file_order = [
        fid for fid in st.session_state.file_order if fid in file_map
    ]
    for fid in current_ids:
        if fid not in st.session_state.file_order:
            st.session_state.file_order.append(fid)

    st.subheader("調整合併順序")

    def move_up(idx: int) -> None:
        order = st.session_state.file_order
        order[idx - 1], order[idx] = order[idx], order[idx - 1]

    def move_down(idx: int) -> None:
        order = st.session_state.file_order
        order[idx + 1], order[idx] = order[idx], order[idx + 1]

    order_list = st.session_state.file_order
    for i, fid in enumerate(order_list):
        f = file_map[fid]
        col1, col2, col3 = st.columns([6, 1, 1])
        with col1:
            st.markdown(f"**{i + 1}.** `{f.name}`")
        with col2:
            st.button(
                "↑",
                key=f"up_{fid}",
                disabled=(i == 0),
                on_click=move_up,
                args=(i,),
                use_container_width=True,
            )
        with col3:
            st.button(
                "↓",
                key=f"down_{fid}",
                disabled=(i == len(order_list) - 1),
                on_click=move_down,
                args=(i,),
                use_container_width=True,
            )

    st.divider()

    output_name = st.text_input("輸出檔案名稱", value="merged_output.pdf").strip()
    if not output_name:
        output_name = "merged_output.pdf"
    elif not output_name.lower().endswith(".pdf"):
        output_name += ".pdf"

    if st.button("✅ 確定順序並合併", type="primary", use_container_width=True):
        try:
            writer = PdfWriter()
            total_pages = 0

            for fid in st.session_state.file_order:
                f = file_map[fid]
                f.seek(0)
                reader = PdfReader(f)
                for page in reader.pages:
                    writer.add_page(page)
                    total_pages += 1

            output_buffer = io.BytesIO()
            writer.write(output_buffer)
            output_buffer.seek(0)

            st.success(f"PDF 合併完成！共合併 {len(order_list)} 個檔案、{total_pages} 頁。")
            st.download_button(
                label="⬇️ 下載合併後的 PDF",
                data=output_buffer,
                file_name=output_name,
                mime="application/pdf",
                use_container_width=True,
            )
        except Exception as e:
            st.error(f"合併過程發生錯誤，請確認檔案是否加密或損毀：{e}")
else:
    st.session_state.file_order = []
    st.info("請先上傳至少 1 個 PDF 檔案。")