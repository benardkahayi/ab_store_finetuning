"""v6: training pairs updated for the payment and refund facts added to the
knowledge base on 2026-12-01 (knowledge_base/02_ordering/payments_refunds.md).

Origin: the native-speaker review of the Kiswahili replies (2026-12-01) kept
65 of 67 replies and rewrote two with NEW business facts:
  f10-sw: "hapana malipo yote yanafanyika kwenye lipa namba ya kampuni ambayo ni
           356060683 jina ab store china agency hii ni lipa namba ya voda"
  f11-sw: "samahan kwa usumbufu huo ,unaweza kuingia kwenye mfumo kupitia oda namba
           yako na kuomba kurudishiwa pesa ,hii ni kama itakubaliwa na wahudumu"
Business facts must come from the knowledge base (so they can change without
retraining), so the facts went into the knowledge base (confirmed by the owner:
the Lipa Namba is the only payment method; refunds are requested on the AB Store
website; warranties stay unconfirmed) and every pair that talked about payment
methods or refunds now answers from that section, in BOTH languages.

Each record here REPLACES the v5 record with the same id.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conversations_v4 import II, PP, RC, TC  # noqa: E402

PAY = "payments_refunds.md#Payments"
REF = "payments_refunds.md#Refund Requests"

UPDATES: list[dict] = []


def P(pid, category, scenario, refs, en, sw):
    roles = ["user", "assistant"]
    for language, turns in (("en", en), ("sw", sw)):
        UPDATES.append({"id": f"{pid}-{language}", "pair_id": pid, "language": language, "category": category,
                        "scenario": scenario, "context_refs": list(refs),
                        "messages": [{"role": roles[i % 2], "content": t} for i, t in enumerate(turns)]})


P("f10", "escalation", "payment_method", [PAY, PP, II],
  ["Can I send the payment to your agent's personal number?",
   "No. All payments go only to the company Lipa Namba 356060683 (Vodacom), registered as AB Store China Agency. Please don't send money to any personal number, including an agent's."],
  ["Naweza kutuma malipo kwenye namba binafsi ya wakala wenu?",
   "Hapana. Malipo yote yanafanyika kupitia Lipa Namba ya kampuni pekee: 356060683 (Vodacom), iliyosajiliwa kwa jina la AB Store China Agency. Tafadhali usitume pesa kwenye namba yoyote binafsi, ikiwemo ya wakala."])

P("b02", "pricing", "payment_method", [PAY, PP, II],
  ["Do you take Lipa Namba or card payments?",
   "Payments are made only through the company Lipa Namba 356060683 (Vodacom), registered as AB Store China Agency. Card payments are not used. You pay after the costs of your order have been confirmed with you."],
  ["Mnapokea malipo kwa Lipa Namba au kadi?",
   "Malipo yote yanafanyika kupitia Lipa Namba ya kampuni pekee: 356060683 (Vodacom), iliyosajiliwa kwa jina la AB Store China Agency. Hatutumii malipo ya kadi. Utalipa baada ya gharama za oda yako kuthibitishwa pamoja nawe."])

P("d05", "escalation", "sourcing_then_payment", [PAY, PP, II],
  ["I want 200 phone cases like the ones in this link: https://detail.1688.com/offer/123456.html",
   "Thank you. I can't open links here, but please send this link with the quantity to the AB Store team so they can review the product and confirm the costs with you before purchasing. Do you need cases for a specific phone model or colour?",
   "iPhone 15, black. How do I pay?",
   "Noted: black cases for the iPhone 15. Payment is made only to the company Lipa Namba 356060683 (Vodacom), registered as AB Store China Agency, after the costs have been confirmed with you."],
  ["Nataka kava za simu 200 kama zilizo kwenye link hii: https://detail.1688.com/offer/123456.html",
   "Asante. Siwezi kufungua link hapa, lakini tafadhali tuma link hii pamoja na idadi kwa timu ya AB Store ili waangalie bidhaa na kuthibitisha gharama pamoja nawe kabla ya ununuzi. Je, unahitaji kava za simu ya aina fulani au rangi maalumu?",
   "iPhone 15, nyeusi. Nalipaje?",
   "Nimezingatia: kava nyeusi za iPhone 15. Malipo yanafanyika kupitia Lipa Namba ya kampuni pekee, 356060683 (Vodacom), iliyosajiliwa kwa jina la AB Store China Agency, baada ya gharama kuthibitishwa pamoja nawe."])

P("f11", "escalation", "refund", [REF, PP, II],
  ["I paid two weeks ago and nothing has happened. I want my money back.",
   "I'm sorry for the frustration. You can request a refund on the AB Store website by logging in with your order number; a refund is given only if AB Store staff approve the request. I can't see payments or orders here, so please also use the human support option so the team can check your order."],
  ["Nililipa wiki mbili zilizopita na hakuna kinachoendelea. Nataka pesa zangu zirudishwe.",
   "Samahani kwa usumbufu huu. Unaweza kuomba kurudishiwa pesa kwenye tovuti ya AB Store kwa kuingia kwa kutumia namba ya oda yako; pesa hurudishwa tu ikiwa ombi limekubaliwa na wahudumu wa AB Store. Siwezi kuona malipo wala oda hapa, kwa hiyo tafadhali tumia pia chaguo la msaada wa mhudumu ili timu ikague oda yako."])

P("d03", "escalation", "complaint", [RC, TC, REF],
  ["The shoes I received are damaged and two pairs are missing. I want this fixed.",
   "I'm sorry to hear that. I can't review orders or resolve complaints here. Please use the human support option so the AB Store team can look into it with you. If you want a refund, you can request it on the AB Store website with your order number; it is given only if AB Store staff approve it."],
  ["Viatu nilivyopokea vimeharibika na jozi mbili hazipo. Nataka tatizo hili lishughulikiwe.",
   "Samahani sana kwa hilo. Siwezi kukagua oda wala kushughulikia malalamiko hapa. Tafadhali tumia chaguo la msaada wa mhudumu ili timu ya AB Store ishughulikie suala hili pamoja nawe. Ukitaka kurudishiwa pesa, unaweza kuomba kwenye tovuti ya AB Store kwa kutumia namba ya oda yako; pesa hurudishwa tu ikiwa wahudumu wa AB Store wamekubali ombi."])
