
import streamlit as st


import sys
from pathlib import Path

import streamlit as st


# Add project root to Python path
PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from RAGstructure.agent import ask



# ---------------------------------------------------------
# Page configuration
# ---------------------------------------------------------

st.set_page_config(
    page_title="Citation-Aware RAG",
    page_icon="📚",
    layout="wide",
)


# ---------------------------------------------------------
# UI
# ---------------------------------------------------------

st.title("📚 Citation-Aware RAG")
st.caption(
    "Ask questions about your indexed documents."
)


# ---------------------------------------------------------
# Session state
# ---------------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []


# ---------------------------------------------------------
# Display previous messages
# ---------------------------------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        if message["role"] == "user":

            st.write(message["content"])

        else:

            st.markdown("### Response")

            st.write(
                message["response"]
            )

            with st.expander(
                "Retrieved Context",
                expanded=False,
            ):

                for index, context in enumerate(
                    message["context"],
                    start=1,
                ):

                    st.markdown(
                        f"**Context {index}**"
                    )

                    st.write(context)

                    st.divider()

            with st.expander(
                "Structured Output",
                expanded=False,
            ):

                st.json({
                    "response": message["response"],
                    "context": message["context"],
                })


# ---------------------------------------------------------
# Question input
# ---------------------------------------------------------

question = st.chat_input(
    "Ask a question about your documents..."
)


# ---------------------------------------------------------
# Process question
# ---------------------------------------------------------

if question:

    # Display user question.
    st.session_state.messages.append({
        "role": "user",
        "content": question,
    })

    with st.chat_message("user"):
        st.write(question)

    # Generate answer.
    with st.chat_message("assistant"):

        with st.spinner(
            "Searching documents and generating answer..."
        ):

            try:

                result = ask(question)

                response = result.get(
                    "answer",
                    "No response generated.",
                )

                context = result.get(
                    "context",
                    [],
                )

                # Ensure context is a list.
                if isinstance(context, str):
                    context = [context]

                # Display answer.
                st.markdown("### Response")

                st.write(response)

                # Display retrieved context.
                with st.expander(
                    "Retrieved Context",
                    expanded=False,
                ):

                    if context:

                        for index, chunk in enumerate(
                            context,
                            start=1,
                        ):

                            st.markdown(
                                f"**Context {index}**"
                            )

                            st.write(chunk)

                            st.divider()

                    else:

                        st.info(
                            "No context was retrieved."
                        )

                # Structured output.
                structured_output = {
                    "response": response,
                    "context": context,
                }

                with st.expander(
                    "Structured Output",
                    expanded=True,
                ):

                    st.json(
                        structured_output
                    )

                # Save assistant message.
                st.session_state.messages.append({
                    "role": "assistant",
                    "response": response,
                    "context": context,
                })

            except Exception as error:

                st.error(
                    f"An error occurred: {error}"
                )
