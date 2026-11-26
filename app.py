import streamlit as st
from pdf_reader import extract_text_from_pdf
from analyzer import analyze_supplier


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AI Supplier Procurement Analyzer",
    page_icon="🤖",
    layout="wide"
)


# ============================================================
# TITLE
# ============================================================

st.title("🤖 AI Supplier Procurement Analyzer")

st.write(
    "Upload buyer requirements and supplier proposals "
    "to analyze them using AI."
)


# ============================================================
# 1. BUYER REQUIREMENT PDF
# ============================================================

st.subheader("1. Upload Buyer Requirement PDF")

requirement_file = st.file_uploader(
    "Upload Requirements PDF",
    type=["pdf"],
    key="requirements"
)


# ============================================================
# 2. SUPPLIER PDFS
# ============================================================

st.subheader("2. Upload Supplier PDFs")

supplier_files = st.file_uploader(
    "Upload Supplier PDF files",
    type=["pdf"],
    accept_multiple_files=True,
    key="suppliers"
)


# ============================================================
# ANALYZE BUTTON
# ============================================================

if st.button("🔍 Analyze Suppliers", type="primary"):

    # --------------------------------------------------------
    # Validate requirement
    # --------------------------------------------------------

    if requirement_file is None:

        st.error(
            "Please upload the requirements PDF."
        )

        st.stop()


    # --------------------------------------------------------
    # Validate suppliers
    # --------------------------------------------------------

    if not supplier_files:

        st.error(
            "Please upload at least one supplier PDF."
        )

        st.stop()


    # ========================================================
    # READ REQUIREMENT PDF
    # ========================================================

    with st.spinner(
        "Reading requirement document..."
    ):

        try:

            requirement_text = extract_text_from_pdf(
                requirement_file
            )

        except Exception as e:

            st.error(
                f"Failed to read requirement PDF: {e}"
            )

            st.stop()


    # --------------------------------------------------------
    # Check extracted requirement text
    # --------------------------------------------------------

    if not requirement_text.strip():

        st.error(
            "No readable text was found in the requirement PDF."
        )

        st.stop()


    st.success(
        "Requirement PDF read successfully!"
    )


    # ========================================================
    # PROCESS SUPPLIER FILES ONE BY ONE
    # ========================================================

    total_suppliers = len(supplier_files)

    progress_bar = st.progress(0)

    status_text = st.empty()


    for idx, supplier_file in enumerate(
        supplier_files
    ):

        supplier_number = idx + 1

        st.divider()

        st.subheader(
            f"📄 {supplier_file.name}"
        )


        # ----------------------------------------------------
        # Read supplier PDF
        # ----------------------------------------------------

        status_text.info(
            f"Reading {supplier_file.name}..."
        )

        try:

            supplier_text = extract_text_from_pdf(
                supplier_file
            )

        except Exception as e:

            st.error(
                f"Failed to read {supplier_file.name}: {e}"
            )

            progress_bar.progress(
                supplier_number / total_suppliers
            )

            continue


        # ----------------------------------------------------
        # Check supplier text
        # ----------------------------------------------------

        if not supplier_text.strip():

            st.warning(
                f"No readable text found in "
                f"{supplier_file.name}."
            )

            progress_bar.progress(
                supplier_number / total_suppliers
            )

            continue


        # ----------------------------------------------------
        # Gemini analysis
        # ----------------------------------------------------

        status_text.info(
            f"Sending {supplier_file.name} to Gemini..."
        )

        try:

            result = analyze_supplier(
                requirement_text,
                supplier_text
            )

            st.success(
                f"{supplier_file.name} analyzed successfully!"
            )

            st.write(result)


        except Exception as e:

            error_message = str(e)


            # ----------------------------------------------
            # Rate limit / quota error
            # ----------------------------------------------

            if (
                "429" in error_message
                or "rate limit" in error_message.lower()
                or "quota" in error_message.lower()
            ):

                st.error(
                    f"""
❌ {supplier_file.name} could not be analyzed.

Gemini API rate limit/quota has been reached.

Please wait for the quota to reset or upgrade
your Gemini API tier.

The remaining supplier files were NOT sent to
Gemini unnecessarily.
"""
                )

                # Stop processing further suppliers.
                # This prevents wasting more API requests.
                break


            # ----------------------------------------------
            # Other errors
            # ----------------------------------------------

            else:

                st.error(
                    f"Failed to analyze "
                    f"{supplier_file.name}: {error_message}"
                )


        # ----------------------------------------------------
        # Update progress
        # ----------------------------------------------------

        progress_bar.progress(
            supplier_number / total_suppliers
        )


    # ========================================================
    # FINISH
    # ========================================================

    status_text.success(
        "Supplier analysis process completed."
    )

    st.success(
        "✅ Analysis process finished."
    )
