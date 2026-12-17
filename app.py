import os
import gradio as gr
import paymina
import minamerch



CSS = """
:root {
  --pm-purple: #51217A;
  --pm-burgundy: #701F3D;
  --pm-ink: #F6F0FA;
  --pm-muted: #C8B8D2;
  --pm-panel: #2B2035;
  --pm-panel-light: #362740;
  --pm-border: #51405D;
}

.gradio-container {
  max-width: 1080px !important;
  margin: auto !important;
  padding: 22px !important;
  background: #19121F !important;
  color: var(--pm-ink) !important;
  font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif !important;
}

body {
  background: #19121F !important;
}

#hero {
  background: linear-gradient(135deg, #51217A 0%, #401D53 48%, #701F3D 100%);
  color: #FFFFFF;
  border: 1px solid rgba(255,255,255,0.12);
  border-radius: 24px;
  padding: 32px;
  margin-bottom: 22px;
  box-shadow: 0 16px 40px rgba(0,0,0,0.25);
}

#hero h1 {
  color: #FFFFFF;
  margin: 0 0 10px;
  font-size: clamp(26px, 4vw, 36px);
  font-weight: 750;
  letter-spacing: -0.04em;
}

#hero p {
  margin: 0;
  color: #F0E5F5;
  line-height: 1.6;
  font-size: 15px;
}

.notice {
  border: 1px solid #594064;
  border-left: 4px solid #B56BE0;
  background: #2B2035;
  color: #F2E8F7;
  padding: 14px 16px;
  border-radius: 12px;
  margin: 10px 0 18px;
  font-size: 14px;
  line-height: 1.65;
}

button.primary {
  background: linear-gradient(135deg, #6B32A0, #852B50) !important;
  border: 1px solid rgba(255,255,255,0.12) !important;
  color: #FFFFFF !important;
  font-weight: 650 !important;
  border-radius: 12px !important;
  box-shadow: 0 5px 14px rgba(0,0,0,0.18);
}

button.primary:hover {
  filter: brightness(1.12);
}

button {
  border-radius: 11px !important;
  transition: filter 0.15s ease, border-color 0.15s ease;
}

button:hover {
  filter: brightness(1.08);
}

input, textarea {
  background: #241A2C !important;
  color: #FFFFFF !important;
  border: 1px solid #594765 !important;
  border-radius: 12px !important;
}

input::placeholder, textarea::placeholder {
  color: #BBAAC6 !important;
  opacity: 1 !important;
}

label, .prose, p {
  line-height: 1.6;
}

footer {
  display: none !important;
}

@media (max-width: 600px) {
  .gradio-container {
    padding: 12px !important;
  }

  #hero {
    padding: 23px 19px;
    border-radius: 18px;
  }
}
"""


def pm_quick(text):
    return lambda state: paymina.send_message(text, state)


def mm_quick(text):
    return lambda chat, history: minamerch.respond(text, chat, history)


with gr.Blocks(title="PayMina and MinaMerch") as demo:
    gr.HTML("""
    <div id="hero">
      <h1>PayMina &amp; MinaMerch</h1>
      <p>Payment help for customers, and Square support for business owners.</p>
        </div>
    """)

    gr.Markdown("""
    ## Welcome to your support centre

    Choose the service that matches your needs.

    - **PayMina:** Help with failed transfers, deducted funds, card declines, and refund questions.
    - **MinaMerch:** Guidance for business owners using Square payments and point-of-sale tools.

    *Your conversations are handled separately. Never share your PIN, password, or OTP.*
    """)

    with gr.Tabs():
        # ---------- Customers: PayMina ----------
        with gr.Tab("Customers · PayMina"):
            gr.HTML(
                '<div class="notice">Never share your banking PIN, password, '
                "or OTP. PayMina cannot access your account.</div>"
            )
            pm_view = gr.HTML(value=paymina.render([]))
            pm_state = gr.State([])
            pm_box = gr.Textbox(
                label="Your message",
                placeholder="For example: my payment failed but money was deducted",
                lines=2,
            )
            with gr.Row():
                pm_send = gr.Button("Send", variant="primary", scale=3)
                pm_clear = gr.Button("Clear conversation", scale=1)

            gr.Markdown("**Quick questions**")
            with gr.Row():
                pm_q1 = gr.Button("Pending transfer")
                pm_q2 = gr.Button("Failed payment")
                pm_q3 = gr.Button("Refund issue")
                pm_q4 = gr.Button("Card declined")

            pm_outputs = [pm_view, pm_box, pm_state]
            pm_send.click(paymina.send_message, [pm_box, pm_state], pm_outputs)
            pm_box.submit(paymina.send_message, [pm_box, pm_state], pm_outputs)
            pm_clear.click(lambda: (paymina.render([]), "", []), None, pm_outputs)

            for button, text in [
                (pm_q1, "My transfer is still pending. What should I do?"),
                (pm_q2, "My payment failed, but money was deducted."),
                (pm_q3, "How do I follow up on a refund?"),
                (pm_q4, "My bank card payment was declined. What should I do?"),
            ]:
                button.click(pm_quick(text), [pm_state], pm_outputs)

        # ---------- Business owners: MinaMerch ----------
        with gr.Tab("Business owners · MinaMerch"):
            gr.HTML(
                '<div class="notice">MinaMerch supports <b>Square</b> only. It explains '
                "procedures from approved Square documentation and "
                "<b>cannot see your account, deposits, payments, or devices</b>.</div>"
            )
            mm_chat = gr.Chatbot(height=460)
            mm_state = gr.State([])
            mm_box = gr.Textbox(
                label="Your question",
                placeholder="For example: when will my Square deposit arrive?",
                lines=2,
            )
            with gr.Row():
                mm_send = gr.Button("Send", variant="primary", scale=3)
                mm_clear = gr.Button("Clear conversation", scale=1)

            gr.Markdown("**Common questions**")
            with gr.Row():
                mm_q1 = gr.Button("My deposit is delayed")
                mm_q2 = gr.Button("A card payment failed")
            with gr.Row():
                mm_q3 = gr.Button("I received a chargeback")
                mm_q4 = gr.Button("My POS won't connect")

            mm_outputs = [mm_box, mm_chat, mm_state]
            mm_send.click(minamerch.respond, [mm_box, mm_chat, mm_state], mm_outputs)
            mm_box.submit(minamerch.respond, [mm_box, mm_chat, mm_state], mm_outputs)
            mm_clear.click(lambda: ("", [], []), None, mm_outputs)

            for button, text in [
                (mm_q1, "My Square deposit is delayed. What should I do?"),
                (mm_q2, "A customer's card payment failed on Square. What can I check?"),
                (mm_q3, "I received a chargeback on Square. What happens next?"),
                (mm_q4, "My Square POS won't connect. How do I troubleshoot it?"),
            ]:
                button.click(mm_quick(text), [mm_chat, mm_state], mm_outputs)


if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.environ.get("PORT", 10000)),
        theme=gr.themes.Soft(primary_hue="purple", secondary_hue="pink", neutral_hue="slate"),
        css=CSS,
    )
