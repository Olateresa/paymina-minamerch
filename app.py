import os
import gradio as gr
import paymina
import minamerch

PM_WELCOME = """
<div style="background:#51217A;border:1px solid #8B527D;
            border-radius:16px;padding:16px;color:#ffffff;">
  <p style="color:#F0C6DC;text-align:center;">Welcome to PayMina</p>
  <p style="text-align:center;">Your conversation will appear here.</p>
</div>
"""

with gr.Blocks(title="PayMina and MinaMerch") as demo:
    gr.Markdown("# PayMina and MinaMerch")

    with gr.Tabs():
        with gr.Tab("Customer Support (PayMina)"):
            gr.Markdown("Help with personal payments. Never share your PIN, password, or OTP.")
            pm_view = gr.HTML(value=PM_WELCOME)
            pm_state = gr.State("")
            pm_box = gr.Textbox(label="Your message", lines=2,
                                placeholder="Type your payment question here...")
            pm_send = gr.Button("Send Message", variant="primary")

            pm_send.click(paymina.send_message, [pm_box, pm_state],
                          [pm_view, pm_box, pm_state])
            pm_box.submit(paymina.send_message, [pm_box, pm_state],
                          [pm_view, pm_box, pm_state])

        with gr.Tab("Merchant Support (MinaMerch)"):
            gr.Markdown(
                "Square support for business owners. MinaMerch **cannot see your "
                "account, deposits, payments, or devices**."
            )
            mm_chat = gr.Chatbot(type="messages", height=420)
            mm_state = gr.State([])
            mm_box = gr.Textbox(label="Your question", lines=2,
                                placeholder="Ask about deposits, card payments, chargebacks, or POS connection...")
            mm_send = gr.Button("Send", variant="primary")

            mm_send.click(minamerch.respond, [mm_box, mm_chat, mm_state],
                          [mm_box, mm_chat, mm_state])
            mm_box.submit(minamerch.respond, [mm_box, mm_chat, mm_state],
                          [mm_box, mm_chat, mm_state])

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0",
                server_port=int(os.environ.get("PORT", 10000)))
