import gradio as gr
import requests
import datetime

BACKEND_URL = "http://localhost:8000/grammafy"

def grammafy_pipeline(text, show_steps, mode):
    try:
        resp = requests.post(
            BACKEND_URL,
            params={"text": text, "mode": mode},
            timeout=120
        ).json()

        final = resp.get("final", "")
        lt = resp.get("lt", text)
        flu = resp.get("fluency", lt)

        if show_steps:
            breakdown = (
                "### Pipeline Breakdown\n\n"
                f"**LanguageTool:** {lt}\n\n"
                f"**Fluency Fixer:** {flu}\n\n"
                f"**T5 Rewriter ({mode.title()} Mode):** {final}"
            )
            return final, breakdown
        else:
            return final, None
    except Exception as e:
        return f"⚠️ Error: Could not connect to backend – {e}", None

with gr.Blocks(
    theme=gr.themes.Soft(primary_hue="cyan", secondary_hue="gray"),
    title="Grammafy – AI Grammar & Fluency Corrector"
) as demo:

    header = gr.HTML(
        """
        <div id='mode-badge' style='text-align:center;margin-top:10px;'>
            <h1 style='color:#4fd1c5;font-weight:700;font-size:2rem;margin-bottom:0;'>Grammafy</h1>
            <p style='font-size:1rem;color:#a0aec0;margin-top:4px;'>
                Offline • Secure • Accurate — LanguageTool + Fluency Engine + T5 Rewriter
            </p>
            <div id='badge' style='padding:6px 10px;border-radius:8px;
                background:#1f2937;color:#a5f3fc;font-weight:600;font-size:0.9rem;
                display:inline-block;margin-top:8px;'>✨ Pro Rewrite Enabled</div>
            <hr style='border:1px solid #2d3748; margin:12px auto; width:85%;'/>
        </div>
        """
    )

    with gr.Row():

        with gr.Column(scale=3):
            input_box = gr.Textbox(
                label="✍️ Enter text to refine",
                placeholder="Paste or type your paragraph here...",
                lines=8,
            )
            mode = gr.Radio(
                choices=["pro", "basic"],
                value="pro",
                label="Rewrite Mode",
                info="‘Pro’ = stylistic rewrite; ‘Basic’ = grammar only."
            )
            show_steps = gr.Checkbox(label="Show intermediate steps", value=False)
            submit_btn = gr.Button("🪄 Correct Text", variant="primary")

        with gr.Column(scale=3):
            output_box = gr.Textbox(label="✅ Corrected Output", lines=8)
            details_box = gr.Markdown(visible=False)

    def update_visibility(flag):
        return gr.update(visible=flag)

    def update_badge(selected_mode: str):
        if selected_mode == "pro":
            return gr.update(
                value="""
                <div style='padding:6px 10px;border-radius:8px;
                     background:#1f2937;color:#a5f3fc;font-weight:600;font-size:0.9rem;
                     display:inline-block;'>✨ Pro Rewrite Enabled</div>
                """
            )
        else:
            return gr.update(
                value="""
                <div style='padding:6px 10px;border-radius:8px;
                     background:#1f2937;color:#cbd5e1;font-weight:600;font-size:0.9rem;
                     display:inline-block;'>🧩 Basic Grammar Mode</div>
                """
            )

    show_steps.change(update_visibility, inputs=show_steps, outputs=details_box)
    mode.change(update_badge, inputs=mode, outputs=header)
    submit_btn.click(
        grammafy_pipeline,
        inputs=[input_box, show_steps, mode],
        outputs=[output_box, details_box],
    )

    gr.Markdown(
        f"""
        <footer>
        <p style='text-align:center; font-size:0.9rem; color:#718096; margin-top:2em;'>
            © {datetime.datetime.now().year} <b>Grammafy</b> — Your Offline AI Grammar Companion.
        </p>
        </footer>
        """
    )

demo.launch(server_name="127.0.0.1", server_port=7860)