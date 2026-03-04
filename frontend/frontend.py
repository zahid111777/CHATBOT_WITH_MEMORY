import sys
from pathlib import Path

import gradio as gr

# ── Make backend importable ────────────────────────────────────────────────────
sys.path.append(str(Path(__file__).resolve().parent.parent / "backend" / "src"))
from main import chat, clear_memory, get_conversation_history


# ── Gradio callbacks ───────────────────────────────────────────────────────────
def respond(user_message: str, chat_history: list[dict]):
    """Call the backend, update chat history, clear the input box."""
    if not user_message.strip():
        return "", chat_history

    bot_reply = chat(user_message)
    chat_history.append({"role": "user", "content": user_message})
    chat_history.append({"role": "assistant", "content": bot_reply})
    return "", chat_history


def clear_all():
    """Wipe memory and reset the UI."""
    clear_memory()
    return []


def load_history_into_ui():
    """Reload persisted turns from disk into the Gradio chatbot widget."""
    raw = get_conversation_history()
    messages = []
    for turn in raw:
        messages.append({"role": "user", "content": turn["human"]})
        messages.append({"role": "assistant", "content": turn["ai"]})
    return messages


# ── UI layout ──────────────────────────────────────────────────────────────────
with gr.Blocks(title="Chatbot with Memory") as demo:

    gr.Markdown(
        """
        # 🤖 Chatbot with Memory
        **Model:** GPT-4o Mini &nbsp;|&nbsp;
        **Memory:** ConversationBufferMemory &nbsp;|&nbsp;
        **Storage:** local `conversation_history.json`
        """
    )

    chatbot = gr.Chatbot(
        label="Conversation",
        height=480,
    )

    with gr.Row():
        msg_box = gr.Textbox(
            placeholder="Type your message and press Enter or click Send …",
            show_label=False,
            scale=5,
            autofocus=True,
        )
        send_btn = gr.Button("Send", variant="primary", scale=1, min_width=80)

    with gr.Row():
        clear_btn = gr.Button("🗑️ Clear Conversation", variant="secondary")
        reload_btn = gr.Button("🔄 Reload History from File", variant="secondary")

    gr.Markdown(
        "_Conversation is saved to `conversation_history.json` in the project root._"
    )

    # ── Wire events ────────────────────────────────────────────────────────────
    msg_box.submit(respond, [msg_box, chatbot], [msg_box, chatbot])
    send_btn.click(respond, [msg_box, chatbot], [msg_box, chatbot])
    clear_btn.click(clear_all, outputs=[chatbot])
    reload_btn.click(load_history_into_ui, outputs=[chatbot])

    # Pre-populate with any existing history when the app starts
    demo.load(load_history_into_ui, outputs=[chatbot])


if __name__ == "__main__":
    demo.launch(share=False, inbrowser=True, theme=gr.themes.Soft())
