import os
import time
import re
from collections import defaultdict, deque

import gradio as gr
import paymina
import minamerch

APP_USERNAME = os.environ.get("APP_USERNAME")
APP_PASSWORD = os.environ.get("APP_PASSWORD")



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
/* MinaMerch support desk: scoped so PayMina is unaffected */
#mm-desk {
  background: #211829;
  border: 1px solid #51405D;
  border-radius: 20px;
  padding: 20px;
}
#mm-desk .mm-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
  border-bottom: 1px solid #3F3150;
  padding-bottom: 14px;
  margin-bottom: 14px;
}
#mm-desk .mm-header h2 { margin: 4px 0 6px; color: #FFFFFF; font-size: 24px; }
#mm-desk .mm-header p { margin: 0; color: #C8B8D2; }
#mm-desk .mm-eyebrow {
  color: #D9A6F2;
  font-size: 12px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
}
#mm-desk .mm-badge {
  background: #2E1F3A;
  border: 1px solid #6B4C7D;
  color: #F0E5F5;
  border-radius: 999px;
  padding: 6px 12px;
  font-size: 12px;
  font-weight: 650;
  white-space: nowrap;
}
#mm-desk .mm-scope {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin-bottom: 16px;
}
#mm-desk .mm-scope > div {
  background: #2B2035;
  border: 1px solid #51405D;
  border-radius: 14px;
  padding: 12px 14px;
  color: #F2E8F7;
  font-size: 13px;
  line-height: 1.55;
}
#mm-desk .mm-scope b { display: block; color: #FFFFFF; margin-bottom: 4px; }
#mm-desk .mm-topic button {
  background: #2B2035 !important;
  border: 1px solid #594765 !important;
  color: #F6F0FA !important;
  text-align: left;
}
#mm-desk .mm-topic button:hover { border-color: #B56BE0 !important; }
#mm-desk .mm-chat {
  border: 1px solid #51405D !important;
  border-radius: 16px !important;
  background: #1A1322 !important;
}
#mm-desk .mm-footer {
  margin-top: 12px;
  color: #BBAAC6;
  font-size: 12px;
  line-height: 1.6;
}
@media (max-width: 700px) {
  #mm-desk .mm-scope { grid-template-columns: 1fr; }
  #mm-desk .mm-header { flex-direction: column; }
}
#mm-desk .mm-status {
  display: inline-block;
  color: #D9F5E4;
  background: #1F3A2D;
  border: 1px solid #2F5C45;
  border-radius: 999px;
  padding: 6px 12px;
  font-size: 12px;
  margin-bottom: 10px;
}
#mm-desk .mm-escalate {
  background: #2B2035;
  border: 1px solid #594064;
  border-left: 4px solid #B56BE0;
  border-radius: 14px;
  padding: 12px 16px;
  color: #F2E8F7;
  font-size: 13px;
  line-height: 1.6;
  margin-top: 12px;
}
#mm-desk .mm-escalate ul { margin: 6px 0 6px 18px; padding: 0; }
#mm-desk .mm-escalate li { margin: 3px 0; }
#mm-prep { background: #211829 !important; border-color: #51405D !important; }
"""


def pm_quick(text):
    return lambda state: paymina.send_message(text, state)


def mm_quick(text):
    return lambda chat, history: minamerch.respond(text, chat, history)
  
RATE_WINDOW_SECONDS = 60
RATE_MAX_REQUESTS = 10
_request_log = defaultdict(deque)

RATE_MESSAGE = (
    "You're sending messages too quickly. "
    "Please wait a minute and try again."
)

SECRET_MESSAGE = (
    "For your safety, remove any PIN, password, OTP, "
    "verification code, or full card number before sending "
    "your message again. Never share these details."
)

CARD_PATTERN = re.compile(r"\b(?:\d[ -]?){13,19}\b")
SECRET_PATTERN = re.compile(
    r"\b(pin|password|passcode|otp|one[- ]time "
    r"(code|password)|cvv|verification code)\b",
    re.IGNORECASE,
)


def client_key(request: gr.Request):
    forwarded = request.headers.get("x-forwarded-for", "")
    if forwarded:
        return forwarded.split(",")[-1].strip()
    return request.client.host if request.client else "unknown"


def within_rate_limit(request: gr.Request):
    key = client_key(request)
    now = time.time()
    log = _request_log[key]

    while log and log[0] < now - RATE_WINDOW_SECONDS:
        log.popleft()

    if len(log) >= RATE_MAX_REQUESTS:
        return False

    log.append(now)
    return True


def contains_secret(message):
    if not message:
        return False
    return bool(
        CARD_PATTERN.search(message)
        or SECRET_PATTERN.search(message)
    )


def guarded_paymina(message, state, request: gr.Request):
    state = state or []

    if not within_rate_limit(request):
        return paymina.render(state), message, state

    if contains_secret(message):
        return paymina.render(state), "", state

    return paymina.send_message(message, state)


def guarded_minamerch(message, chat, history, request: gr.Request):
    chat = chat or []
    history = history or []

    if not within_rate_limit(request):
        reply = RATE_MESSAGE
    elif contains_secret(message):
        reply = SECRET_MESSAGE
    else:
        return minamerch.respond(message, chat, history)

    updated_chat = chat + [
        {"role": "user", "content": message},
        {"role": "assistant", "content": reply},
    ]
    return "", updated_chat, history


def guarded_pm_quick(text):
    def handler(state, request: gr.Request):
        return guarded_paymina(text, state, request)
    return handler


def guarded_mm_quick(text):
    def handler(chat, history, request: gr.Request):
        return guarded_minamerch(text, chat, history, request)
    return handler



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
            pm_send.click(guarded_paymina, [pm_box, pm_state], pm_outputs)
            pm_box.submit(guarded_paymina, [pm_box, pm_state], pm_outputs)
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
            with gr.Column(elem_id="mm-desk"):
                gr.HTML("""
                <div class="mm-header">
                  <div>
                    <div class="mm-eyebrow">Square merchant support</div>
                    <h2>MinaMerch Support Desk</h2>
                    <p>General guidance from approved Square documentation.</p>
                  </div>
                  <span class="mm-badge">Square only</span>
                </div>
                <div class="mm-scope">
                  <div><b>What I can do</b>Explain documented Square procedures for deposits, card payments, chargebacks, and POS connection.</div>
                  <div><b>What I can't see</b>Your account, deposits, payments, devices, or disputes.</div>
                  <div><b>Next step</b>For account-specific help, contact Square Support through official channels.</div>
                </div>
                """)

                mm_status = gr.HTML(
                    '<div class="mm-status">● Ready to explain Square procedures</div>'
                )

              

                with gr.Row(elem_classes="mm-topics"):
                    mm_q1 = gr.Button("Deposit is delayed", elem_classes="mm-topic")
                    mm_q2 = gr.Button("Card payment failed", elem_classes="mm-topic")
                    mm_q3 = gr.Button("Chargeback received", elem_classes="mm-topic")
                    mm_q4 = gr.Button("POS won't connect", elem_classes="mm-topic")

                mm_chat = gr.Chatbot(
                    height=440,
                    elem_classes="mm-chat",
                    placeholder="Ask about a Square deposit, payment, chargeback, or POS connection.",
                )
                mm_state = gr.State([])

                with gr.Row():
                    mm_box = gr.Textbox(
                        show_label=False,
                        placeholder="Describe the issue. Don't include passwords, PINs, or card numbers.",
                        lines=2,
                        scale=5,
                    )
                    mm_send = gr.Button("Send", variant="primary", scale=1)

                with gr.Row():
                    mm_clear = gr.Button("New conversation", variant="secondary", size="sm")
                  
                with gr.Row():
                    mm_clear = gr.Button("New conversation", variant="secondary", size="sm")

                with gr.Accordion("Prepare details for Square Support", open=False, elem_id="mm-prep"):
                    gr.Markdown(
                        "Gather these details before you contact Square Support. "
                        "Don't include passwords, PINs, verification codes, or full card numbers."
                    )
                    mm_prep = gr.Textbox(
                        label="Your summary (copy this)",
                        lines=6,
                        interactive=False,
                        value=(
                            "Issue type:\n"
                            "Date and time it happened:\n"
                            "Square product (POS, Invoices, Online, etc.):\n"
                            "Device and Square app version:\n"
                            "Payment or deposit ID from your Square dashboard:\n"
                            "Steps already tried:\n"
                        ),
                    )

                gr.HTML("""
                <div class="mm-footer">
                  Never share your password, PIN, or verification codes. Confirm every step
                  in Square's official help before acting on it.
                </div>
                """)

            mm_outputs = [mm_box, mm_chat, mm_state]
            mm_send.click(guarded_minamerch, [mm_box, mm_chat, mm_state], mm_outputs)
            mm_box.submit(guarded_minamerch, [mm_box, mm_chat, mm_state], mm_outputs)
            mm_clear.click(lambda: ("", [], []), None, mm_outputs)

            for button, text in [
                (mm_q1, "My Square deposit is delayed. What should I do?"),
                (mm_q2, "A customer's card payment failed on Square. What can I check?"),
                (mm_q3, "I received a chargeback on Square. What happens next?"),
                (mm_q4, "My Square POS won't connect. How do I troubleshoot it?"),
            ]:
                button.click(
                    lambda chat, history, t=text: minamerch.respond(t, chat, history),
                    [mm_chat, mm_state],
                    mm_outputs,
                )


if __name__ == "__main__":
    if not (APP_USERNAME and APP_PASSWORD):
        raise RuntimeError(
            "Set APP_USERNAME and APP_PASSWORD in Render before starting."
        )

    demo.queue(default_concurrency_limit=4, max_size=50)

    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.environ.get("PORT", 10000)),
        auth=(APP_USERNAME, APP_PASSWORD),
        show_api=False,
        theme=gr.themes.Soft(
            primary_hue="purple",
            secondary_hue="pink",
            neutral_hue="slate",
        ),
        css=CSS,
    )

