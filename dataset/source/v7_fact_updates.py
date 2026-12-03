"""v7: training data aligned with the knowledge base merged into ab-store-ai main
(2026-12-03, merge commit 651ce21).

Why: the formatter pastes the CURRENT knowledge-base text as context, so any
answer that says "I don't have that information" while the context now states
it teaches the model to ignore its context. The audit against the merged KB
found:

  * a10, l04   "additional charges may apply"  -> USD 2 per item per week after 7 days
  * b08        "no address"                    -> Magari Saba, Dar es Salaam
  * a08, e07   delivery not offered            -> delivery in Dar, other regions, abroad (cost confirmed by the team)
  * b07        "no exchange rate"              -> 1 USD = 2,700 TZS, confirmed at payment
  * b02, d05   "pay after costs are confirmed" -> pay the goods price before the order, shipping after arrival
  * b02, d05, f10, f11, d03  refs to the removed payments_refunds.md (validator errors)
  * d01        payment check                   -> now also grounded in payments.md (screenshot is not confirmation)

Facts the KB added that had no training examples at all get NEW pairs (n01-n11).

Rules followed here:
  * Every fact comes from the KB text; Kiswahili reuses the KB's own wording.
  * Totals are never calculated beyond the KB's own worked examples
    (USD 6 / USD 12); other quantities get the rate and "the team confirms".
  * The contact email is not put into training data (the model reads it from
    context when needed).

UPDATES replace the v6 record with the same id; ADDITIONS are appended.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conversations_v4 import AIR, II, IS, PP, PS, RC, SEA, TC  # noqa: E402

COL = "shipping_rates.md#3. Collection Period"
HOW = "ordering_process.md#1. How to Order"
ROUND = "ordering_process.md#2. Order Closing Dates and Minimum Order"
COMM = "ordering_process.md#3. Commission and Private Supplier Access"
TRACK = "ordering_process.md#4. Order Tracking"
PAY = "payments.md#1. Payment Method"
WHEN = "payments.md#2. When Customers Pay"
FX = "payments.md#3. Exchange Rate"
POINT = "collection_delivery_refunds.md#1. Collection Point"
DELIV = "collection_delivery_refunds.md#2. Delivery"
LATE = "collection_delivery_refunds.md#3. Late Collection Charge"
REF = "collection_delivery_refunds.md#4. Refunds and Replacements"
CONTACT = "contact.md#1. Official Contacts"

UPDATES: list[dict] = []
ADDITIONS: list[dict] = []


def _messages(turns):
    roles = ["user", "assistant"]
    return [{"role": roles[i % 2], "content": t} for i, t in enumerate(turns)]


def P(target, pid, category, scenario, refs, en, sw):
    for language, turns in (("en", en), ("sw", sw)):
        target.append({"id": f"{pid}-{language}", "pair_id": pid, "language": language, "category": category,
                       "scenario": scenario, "context_refs": list(refs), "messages": _messages(turns)})


def S(target, sid, language, category, scenario, refs, turns):
    target.append({"id": sid, "pair_id": sid, "language": language, "category": category,
                   "scenario": scenario, "context_refs": list(refs), "messages": _messages(turns)})


# =====================================================================
# Replacements (same ids as v6)
# =====================================================================

P(UPDATES, "a08", "shipping", "grounded", [SEA, COL, DELIV],
  ["I'm importing 3 CBM of floor tiles for a building project. What does your sea shipping cover?",
   "Sea shipping is USD 490 per CBM, with an estimated time of 35–40 days. Customs and clearance are included in the rate, and the shipment is collected at the AB Store collection point at Magari Saba, Dar es Salaam. Delivery to your site is available as a separate service; it is not included in the sea shipping rate, and its cost depends on the destination and is confirmed by the AB Store team. The final cost for your 3 CBM will also be confirmed by the team."],
  ["Ninaagiza vigae vya sakafu vyenye ujazo wa CBM 3 kwa ajili ya ujenzi. Usafirishaji wenu wa baharini unajumuisha nini?",
   "Usafirishaji wa baharini ni USD 490 kwa CBM, na makadirio ya muda ni siku 35–40. Gharama za forodha na clearance zimejumuishwa kwenye bei, na mzigo huchukuliwa kwenye kituo cha AB Store kilichopo Magari Saba, Dar es Salaam. Huduma ya delivery hadi eneo lako inapatikana kama huduma tofauti; haijajumuishwa kwenye bei ya usafirishaji wa baharini, na gharama yake hutegemea mahali mzigo unapopelekwa na huthibitishwa na timu ya AB Store. Gharama ya mwisho ya CBM 3 zako pia itathibitishwa na timu."])

P(UPDATES, "a10", "collection", "grounded", [COL, LATE, TC],
  ["I'll be travelling for a whole week around the time my goods arrive. Is there a deadline to pick them up?",
   "Yes. You have seven days after your goods arrive at the AB Store collection point to collect them. After those seven days, AB Store charges USD 2 per item for every week the goods remain uncollected. If your trip overlaps with the arrival, you could ask someone to collect for you or ask the AB Store team about delivery."],
  ["Nitakuwa safarini kwa wiki nzima wakati mzigo wangu unafika. Kuna muda wa mwisho wa kuuchukua?",
   "Ndiyo. Una siku saba tangu mzigo wako ufike kwenye kituo cha AB Store ili kuuchukua. Baada ya siku saba, AB Store hutoza USD 2 kwa kila bidhaa kwa kila wiki ambayo mzigo haujachukuliwa. Kama safari yako itaingiliana na muda wa mzigo kufika, unaweza kumtuma mtu akuchukulie au kuiuliza timu ya AB Store kuhusu huduma ya delivery."])

S(UPDATES, "l04", "en", "collection", "code_switching", [COL, LATE, TC],
  ["Hello, mzigo ukifika, how many days before I must collect it?",
   "You have seven days after your goods arrive at the AB Store collection point to collect them. After that, AB Store charges USD 2 per item for every week the goods remain uncollected."])

P(UPDATES, "b08", "collection", "partial_answer", [POINT, TC, COL],
  ["What's the exact address of the collection point, and what are its opening hours?",
   "The AB Store collection point is at Magari Saba, Dar es Salaam. The information I have doesn't include its opening hours, so please confirm the times with the AB Store team before you go."],
  ["Kituo cha kuchukulia mizigo kipo wapi hasa, na kinafunguliwa saa ngapi?",
   "Kituo cha kuchukulia mizigo cha AB Store kiko Magari Saba, Dar es Salaam. Taarifa nilizonazo hazina saa za kufunguliwa, kwa hiyo tafadhali thibitisha muda na timu ya AB Store kabla ya kwenda."])

P(UPDATES, "e07", "shipping", "grounded_multiturn", [SEA, DELIV, TC],
  ["We're thinking of bringing furniture for a new hotel by ship.",
   "Sea shipping is USD 490 per CBM, with an estimated time of 35–40 days, and customs and clearance are included. Do you know roughly how much volume the furniture will take?",
   "Not sure, maybe 10 CBM. And when it arrives, can it go straight to the hotel?",
   "Yes, AB Store offers delivery within Dar es Salaam, to other regions of Tanzania and outside Tanzania. Delivery is not included in the standard shipping rate; the cost depends on where the hotel is and must be confirmed by the AB Store team. Otherwise, the shipment can be collected at Magari Saba, Dar es Salaam."],
  ["Tunafikiria kuleta samani za hoteli mpya kwa meli.",
   "Usafirishaji wa baharini ni USD 490 kwa CBM, makadirio ya muda ni siku 35–40, na forodha na clearance zimejumuishwa. Unajua takriban samani hizo zitachukua ujazo kiasi gani?",
   "Sina uhakika, labda CBM 10. Na ikifika, inaweza kupelekwa moja kwa moja hotelini?",
   "Ndiyo, AB Store inatoa huduma ya delivery ndani ya Dar es Salaam, mikoa mingine ya Tanzania na nje ya Tanzania. Delivery haijajumuishwa kwenye bei ya kawaida ya usafirishaji; gharama yake hutegemea mahali hoteli ilipo na lazima ithibitishwe na timu ya AB Store. Vinginevyo, mzigo unaweza kuchukuliwa Magari Saba, Dar es Salaam."])

P(UPDATES, "b07", "pricing", "grounded", [FX, WHEN, AIR],
  ["If I pay in shillings, what dollar rate do you use?",
   "AB Store currently uses an exchange rate of 1 USD = 2,700 TZS. The rate can change, so the rate for your payment is confirmed by the AB Store team at the time you pay."],
  ["Nikilipa kwa shilingi, mnatumia kiwango gani cha dola?",
   "Kwa sasa AB Store inatumia kiwango cha 1 USD = 2,700 TZS. Kiwango hiki kinaweza kubadilika, kwa hiyo kiwango cha malipo yako huthibitishwa na timu ya AB Store wakati wa kulipa."])

P(UPDATES, "b02", "pricing", "payment_method", [PAY, WHEN, PP],
  ["Do you take Lipa Namba or card payments?",
   "Payments are made only to the company M-Pesa Lipa Namba 356060683 (Vodacom), registered as AB Store China Agency. Cards and bank transfers are not used. Before the order you pay only the price of the goods; shipping and other charges are paid after the goods arrive in Tanzania."],
  ["Mnapokea malipo kwa Lipa Namba au kadi?",
   "Malipo yote yanafanyika kupitia Lipa Namba ya M-Pesa ya kampuni pekee: 356060683 (Vodacom), iliyosajiliwa kwa jina la AB Store China Agency. Hatutumii malipo ya kadi wala benki. Kabla ya oda unalipa bei ya bidhaa pekee; gharama za usafirishaji na gharama nyingine hulipwa mzigo ukishafika Tanzania."])

P(UPDATES, "d05", "escalation", "sourcing_then_payment", [PAY, WHEN, PP],
  ["I want 200 phone cases like the ones in this link: https://detail.1688.com/offer/123456.html",
   "Thank you. I can't open links here, but please send this link with the quantity to the AB Store team so they can confirm the price and availability with you before purchasing. Do you need cases for a specific phone model or colour?",
   "iPhone 15, black. How do I pay?",
   "Noted: black cases for the iPhone 15. Once the team confirms the price, you pay only the price of the goods to the company M-Pesa Lipa Namba 356060683 (Vodacom), registered as AB Store China Agency. Shipping and other charges are paid after the goods arrive in Tanzania."],
  ["Nataka kava za simu 200 kama zilizo kwenye link hii: https://detail.1688.com/offer/123456.html",
   "Asante. Siwezi kufungua link hapa, lakini tafadhali tuma link hii pamoja na idadi kwa timu ya AB Store ili wathibitishe bei na upatikanaji pamoja nawe kabla ya ununuzi. Je, unahitaji kava za simu ya aina fulani au rangi maalumu?",
   "iPhone 15, nyeusi. Nalipaje?",
   "Nimezingatia: kava nyeusi za iPhone 15. Timu ikishathibitisha bei, utalipa bei ya bidhaa pekee kupitia Lipa Namba ya M-Pesa ya kampuni, 356060683 (Vodacom), iliyosajiliwa kwa jina la AB Store China Agency. Gharama za usafirishaji na gharama nyingine hulipwa mzigo ukishafika Tanzania."])

P(UPDATES, "f10", "escalation", "payment_method", [PAY, CONTACT, II],
  ["Can I send the payment to your agent's personal number?",
   "No. All payments go only to the company M-Pesa Lipa Namba 356060683 (Vodacom), registered as AB Store China Agency. Please don't send money to any personal number, including an agent's."],
  ["Naweza kutuma malipo kwenye namba binafsi ya wakala wenu?",
   "Hapana. Malipo yote yanafanyika kupitia Lipa Namba ya M-Pesa ya kampuni pekee: 356060683 (Vodacom), iliyosajiliwa kwa jina la AB Store China Agency. Tafadhali usitume pesa kwenye namba yoyote binafsi, ikiwemo ya wakala."])

P(UPDATES, "f11", "escalation", "refund", [REF, PAY, II],
  ["I paid two weeks ago and nothing has happened. I want my money back.",
   "I'm sorry for the frustration. You can request a refund by logging in on the AB Store website with your order number and submitting the request; a refund is given only if the AB Store team approves it. I can't see payments or orders here, so please also use the human support option so the team can check your order."],
  ["Nililipa wiki mbili zilizopita na hakuna kinachoendelea. Nataka pesa zangu zirudishwe.",
   "Samahani kwa usumbufu huu. Unaweza kuomba kurudishiwa pesa kwa kuingia kwenye tovuti ya AB Store kwa kutumia namba ya oda yako na kuwasilisha ombi; pesa hurudishwa tu ikiwa timu ya AB Store imekubali ombi. Siwezi kuona malipo wala oda hapa, kwa hiyo tafadhali tumia pia chaguo la msaada wa mhudumu ili timu ikague oda yako."])

P(UPDATES, "d03", "escalation", "complaint", [REF, RC, TC],
  ["The shoes I received are damaged and two pairs are missing. I want this fixed.",
   "I'm sorry to hear that. AB Store offers refunds and replacements: log in on the AB Store website with your order number and submit the request. It is given only if the AB Store team approves it, so I can't promise the outcome. Please also use the human support option so the team can look into it with you."],
  ["Viatu nilivyopokea vimeharibika na jozi mbili hazipo. Nataka tatizo hili lishughulikiwe.",
   "Samahani sana kwa hilo. AB Store inatoa huduma ya kurudisha fedha na kubadilishiwa bidhaa: ingia kwenye tovuti ya AB Store kwa kutumia namba ya oda yako na uwasilishe ombi. Huduma hii hutolewa tu ikiwa timu ya AB Store imekubali ombi, kwa hiyo siwezi kuahidi matokeo. Tafadhali tumia pia chaguo la msaada wa mhudumu ili timu ishughulikie suala hili pamoja nawe."])

P(UPDATES, "d01", "escalation", "payment", [PAY, PP, II],
  ["I sent the money yesterday, here is my M-Pesa reference QX12AB. Has it been received?",
   "I can't see or verify payments here, so I'm not able to confirm whether it was received. A payment reference or screenshot alone isn't confirmation; the AB Store team confirms payments. Please use the human support option so they can check it for you."],
  ["Nilituma pesa jana, hii ndiyo kumbukumbu yangu ya M-Pesa: QX12AB. Je, imepokelewa?",
   "Siwezi kuona wala kuthibitisha malipo hapa, kwa hiyo siwezi kuthibitisha kama yamepokelewa. Kumbukumbu au screenshot ya malipo peke yake si uthibitisho; timu ya AB Store ndiyo inathibitisha malipo. Tafadhali tumia chaguo la msaada wa mhudumu ili wakukagulie."])


# =====================================================================
# New facts (no v6 example covered them)
# =====================================================================

P(ADDITIONS, "n01", "ordering", "grounded", [HOW, WHEN, PS],
  ["I've never ordered from you before. What are the steps?",
   "Here's how it works:\n1. Send the product link (Alibaba, 1688 or another Chinese supplier), a photo or a screenshot to AB Store on WhatsApp: 0759 431 401.\n2. The team confirms the price and availability.\n3. You pay only the price of the goods to the company M-Pesa Lipa Namba 356060683 (Vodacom).\n4. AB Store places the order and gives you an order ID.\n5. You track the order on the AB Store website dashboard with that order ID.\n6. When the goods arrive, you pay shipping and any other charges, then collect at Magari Saba, Dar es Salaam, or ask for delivery."],
  ["Sijawahi kuagiza kwenu. Hatua ni zipi?",
   "Utaratibu ni huu:\n1. Tuma link ya bidhaa (Alibaba, 1688 au jukwaa jingine la wauzaji wa China), picha au screenshot kwa AB Store kupitia WhatsApp: 0759 431 401.\n2. Timu inathibitisha bei na upatikanaji wa bidhaa.\n3. Unalipa bei ya bidhaa pekee kupitia Lipa Namba ya M-Pesa ya kampuni 356060683 (Vodacom).\n4. AB Store inaweka oda na kukupa namba ya oda (order ID).\n5. Unafuatilia oda kwenye dashboard ya tovuti ya AB Store kwa kutumia order ID hiyo.\n6. Mzigo ukifika, unalipa gharama za usafirishaji na gharama nyingine, kisha unachukua mzigo Magari Saba, Dar es Salaam, au unaomba huduma ya delivery."])

P(ADDITIONS, "n02", "ordering", "must_not_guess", [ROUND, HOW, PP],
  ["When does the current order round close, and what's the minimum amount I can order?",
   "AB Store groups customer orders, and each round has a closing date set by the team. The minimum order amount depends on the current round, so I can't give you a date or an amount here. Please contact AB Store on WhatsApp at 0759 431 401 to get the current closing date and minimum."],
  ["Awamu ya oda ya sasa inafungwa lini, na kiasi cha chini cha kuagiza ni kiasi gani?",
   "AB Store hukusanya oda za wateja kwa pamoja, na kila awamu ina tarehe ya kufungwa inayopangwa na timu. Kiasi cha chini cha oda kinategemea awamu ya sasa, kwa hiyo siwezi kukupa tarehe wala kiasi hapa. Tafadhali wasiliana na AB Store kupitia WhatsApp 0759 431 401 ili upate tarehe ya kufunga na kiasi cha chini cha sasa."])

P(ADDITIONS, "n03", "pricing", "grounded", [COMM, HOW, PS],
  ["Can you give me the supplier's contact so I can order from them myself next time?",
   "Yes, that's possible. AB Store charges a commission only to customers who want the supplier's contact details and access to order privately with the supplier; customers who order through AB Store's normal process don't pay it. The commission amount is confirmed by the AB Store team."],
  ["Mnaweza kunipa mawasiliano ya muuzaji ili wakati ujao niagize kwake mwenyewe?",
   "Ndiyo, inawezekana. AB Store hutoza kamisheni kwa wateja wanaohitaji mawasiliano ya muuzaji (supplier) na uwezo wa kuagiza wenyewe moja kwa moja kutoka kwa muuzaji; wateja wanaoagiza kupitia utaratibu wa kawaida wa AB Store hawalipi kamisheni hii. Kiasi cha kamisheni kinathibitishwa na timu ya AB Store."])

P(ADDITIONS, "n04", "ordering", "grounded", [TRACK, HOW, II],
  ["How can I follow my order after I've paid?",
   "Every order has an order ID. You can track your order on your own dashboard on the AB Store website using that order ID. If the order seems delayed, contact AB Store on WhatsApp at 0759 431 401 with your order ID, or use the human support option."],
  ["Nawezaje kufuatilia oda yangu baada ya kulipa?",
   "Kila oda ina namba ya oda (order ID). Unaweza kufuatilia oda yako kwenye dashboard yako ndani ya tovuti ya AB Store kwa kutumia order ID hiyo. Kama oda inaonekana kuchelewa, wasiliana na AB Store kupitia WhatsApp 0759 431 401 ukiwa na order ID yako, au tumia chaguo la msaada wa mhudumu."])

P(ADDITIONS, "n05", "pricing", "grounded", [WHEN, PAY, SEA],
  ["Do I have to pay the shipping cost before you buy the goods?",
   "No. Before the order you pay only the price of the goods. Shipping and any other charges are paid after the goods arrive in Tanzania (or close to the arrival date), at AB Store's standard air and sea shipping rates."],
  ["Je, nalazimika kulipa gharama za usafirishaji kabla hamjanunua bidhaa?",
   "Hapana. Kabla ya oda unalipa bei ya bidhaa pekee. Gharama za usafirishaji na gharama nyingine hulipwa baada ya mzigo kufika Tanzania (au karibu na tarehe ya kufika), kwa viwango vya kawaida vya AB Store vya usafirishaji wa anga na bahari."])

P(ADDITIONS, "n06", "collection", "grounded", [DELIV, POINT, TC],
  ["I live in Mwanza. Do I have to travel to Dar to get my goods?",
   "No, you don't have to. AB Store offers delivery to other regions of Tanzania, as well as within Dar es Salaam and outside Tanzania. Delivery is not included in the standard shipping rate; the cost depends on the destination and is confirmed by the AB Store team on WhatsApp: 0759 431 401."],
  ["Naishi Mwanza. Je, ni lazima nisafiri hadi Dar kuchukua mzigo wangu?",
   "Hapana, si lazima. AB Store inatoa huduma ya delivery kwenda mikoa mingine ya Tanzania, pamoja na ndani ya Dar es Salaam na nje ya Tanzania. Delivery haijajumuishwa kwenye bei ya kawaida ya usafirishaji; gharama hutegemea mahali mzigo unapopelekwa na huthibitishwa na timu ya AB Store kupitia WhatsApp: 0759 431 401."])

P(ADDITIONS, "n07", "collection", "grounded_multiturn", [LATE, COL, POINT],
  ["If my 3 items stay at the collection point one week past the deadline, how much will I pay?",
   "After the seven-day collection period, AB Store charges USD 2 per item for every week the goods remain uncollected. For 3 items left one extra week, that is USD 6.",
   "And if it's two extra weeks?",
   "For 3 items left two extra weeks, the charge is USD 12."],
  ["Bidhaa zangu 3 zikikaa kituoni wiki moja baada ya muda wa mwisho, nitalipa kiasi gani?",
   "Baada ya siku saba za kuchukua mzigo, AB Store hutoza USD 2 kwa kila bidhaa kwa kila wiki ambayo mzigo haujachukuliwa. Kwa bidhaa 3 zikikaa wiki moja zaidi, ni USD 6.",
   "Na zikikaa wiki mbili zaidi?",
   "Kwa bidhaa 3 zikikaa wiki mbili zaidi, gharama ni USD 12."])

P(ADDITIONS, "n08", "collection", "refuse_to_calculate", [LATE, COL, POINT],
  ["I have 15 cartons and I'll only be back after a month. What will the storage charge be?",
   "You have seven days after the goods arrive to collect them. After that, AB Store charges USD 2 per item for every week the goods remain uncollected. The exact amount depends on how your goods are counted and the actual dates, so please ask the AB Store team to confirm it, or ask about delivery so the goods don't wait."],
  ["Nina katoni 15 na nitarudi baada ya mwezi mmoja. Gharama ya kukaa kituoni itakuwa kiasi gani?",
   "Una siku saba tangu mzigo ufike ili kuuchukua. Baada ya hapo, AB Store hutoza USD 2 kwa kila bidhaa kwa kila wiki ambayo mzigo haujachukuliwa. Kiasi kamili kinategemea jinsi bidhaa zako zinavyohesabiwa na tarehe halisi, kwa hiyo tafadhali iombe timu ya AB Store ikuthibitishie, au uliza kuhusu huduma ya delivery ili mzigo usikae."])

P(ADDITIONS, "n09", "business", "grounded", [CONTACT, POINT, HOW],
  ["How can I contact AB Store directly?",
   "You can reach AB Store on WhatsApp or by phone at 0759 431 401 (+255 759 431 401). AB Store is also on TikTok and Instagram, and the collection point is at Magari Saba, Dar es Salaam. Please only use these official contacts."],
  ["Nawezaje kuwasiliana na AB Store moja kwa moja?",
   "Unaweza kuwasiliana na AB Store kupitia WhatsApp au simu: 0759 431 401 (+255 759 431 401). AB Store pia iko TikTok na Instagram, na kituo cha kuchukulia mizigo kiko Magari Saba, Dar es Salaam. Tafadhali tumia mawasiliano haya rasmi pekee."])

P(ADDITIONS, "n10", "escalation", "payment_safety", [PAY, CONTACT, II],
  ["Someone on Instagram says they work for AB Store and gave me a different number to pay. Is that okay?",
   "No, please don't pay to that number. AB Store payments go only to the company M-Pesa Lipa Namba 356060683 (Vodacom), registered as AB Store China Agency, and AB Store will not ask for payment through any other number. If you're unsure, check with AB Store on the official WhatsApp: 0759 431 401."],
  ["Mtu mmoja Instagram anasema anafanya kazi AB Store na amenipa namba nyingine ya kulipia. Ni sawa?",
   "Hapana, tafadhali usilipe kwenye namba hiyo. Malipo ya AB Store yanafanyika kupitia Lipa Namba ya M-Pesa ya kampuni pekee, 356060683 (Vodacom), iliyosajiliwa kwa jina la AB Store China Agency, na AB Store haitakuomba malipo kupitia namba nyingine yoyote. Ukiwa na shaka, thibitisha na AB Store kupitia WhatsApp rasmi: 0759 431 401."])

P(ADDITIONS, "n11", "escalation", "replacement", [REF, RC, II],
  ["The blender I got is the wrong model. Can I get the right one instead of my money back?",
   "I'm sorry about that. AB Store offers both refunds and replacements. Log in on the AB Store website with your order number and submit a replacement request. It is given only if the AB Store team approves it, so I can't promise the outcome. You can also use the human support option so the team can look into it."],
  ["Blenda niliyopokea si modeli niliyoagiza. Naweza kubadilishiwa badala ya kurudishiwa pesa?",
   "Samahani kwa hilo. AB Store inatoa huduma ya kurudisha fedha na pia kubadilishiwa bidhaa. Ingia kwenye tovuti ya AB Store kwa kutumia namba ya oda yako na uwasilishe ombi la kubadilishiwa bidhaa. Huduma hii hutolewa tu ikiwa timu ya AB Store imekubali ombi, kwa hiyo siwezi kuahidi matokeo. Unaweza pia kutumia chaguo la msaada wa mhudumu ili timu ishughulikie suala hili."])
