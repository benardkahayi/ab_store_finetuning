"""Source of dataset/raw/ab_store_conversations_v5.jsonl = v4 + targeted additions.

The additions fix weaknesses measured in Phase 8 (reports/eval_gemma12b-lr1e-4.md):
  f01-f05  no context / wrong context: say the fact is not available, never
           invent it (the fine-tuned model without RAG invented "5% customs",
           "30-60 days" sea times)
  f06-f08  "just give me the total": state rate + basis, leave the total to
           the team (D calculated "USD 6500" in h03)
  f09-f12  complaints / payments / refunds -> human support option, stressing
           Kiswahili (h08-sw answered "iulize timu" instead)
None of them rewords a benchmark or held-out question (checked by the validator).

    .venv/bin/python dataset/source/conversations_v5_additions.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conversations_v4 as v4  # noqa: E402
from conversations_v4 import AIR, BO, CA, COL, HF, II, IS, P, PC, PP, PS, RC, SA, SEA, TC  # noqa: E402,F401

V4_COUNT = len(v4.RECORDS)

# ---- f01-f05: no context / wrong context -> do not invent ------------------

P("f01", "unknown_information", "no_context", [],
  ["What do you charge for customs when goods land in Dar?",
   "I don't have confirmed information about customs charges available right now, so I can't give you a figure. Please ask the AB Store team to confirm how customs are handled for your shipment."],
  ["Ushuru wa forodha mzigo ukifika Dar ni kiasi gani?",
   "Kwa sasa sina taarifa zilizothibitishwa kuhusu gharama za forodha, kwa hiyo siwezi kukupa kiasi. Tafadhali iulize timu ya AB Store ithibitishe jinsi forodha inavyoshughulikiwa kwa mzigo wako."])

P("f02", "shipping", "no_context", [],
  ["If I put my goods on a ship next week, when should I expect them in Tanzania?",
   "I don't have the confirmed sea shipping estimates in front of me right now, so I can't give you a timeframe. Please ask the AB Store team for the current estimate before you plan around a date."],
  ["Nikipakia mzigo kwenye meli wiki ijayo, nitegemee kuufikia Tanzania lini?",
   "Kwa sasa sina makadirio yaliyothibitishwa ya usafirishaji wa baharini, kwa hiyo siwezi kukupa muda. Tafadhali iulize timu ya AB Store makadirio ya sasa kabla ya kupanga kwa kutegemea tarehe fulani."])

P("f03", "pricing", "no_context", [],
  ["Is there a handling fee on top of shipping?",
   "I don't have confirmed information about handling fees, so I can't say whether such a fee applies or how much it would be. Please ask the AB Store team to confirm all applicable costs before you order."],
  ["Kuna ada ya kushughulikia mzigo juu ya gharama ya usafirishaji?",
   "Sina taarifa zilizothibitishwa kuhusu ada za kushughulikia mzigo, kwa hiyo siwezi kusema kama ipo au ni kiasi gani. Tafadhali iulize timu ya AB Store ithibitishe gharama zote zinazohusika kabla ya kuagiza."])

P("f04", "shipping", "retrieval_miss", [PC, HF, SA],
  ["I'm comparing agents. What would you charge me to fly in a parcel of shoes?",
   "The information I have right now doesn't include the air shipping rates, so I can't quote a figure. Please ask the AB Store team for the current air shipping rate for your parcel."],
  ["Ninalinganisha mawakala. Mngenitoza kiasi gani kuleta kifurushi cha viatu kwa ndege?",
   "Taarifa nilizonazo kwa sasa hazina bei za usafirishaji wa anga, kwa hiyo siwezi kukupa kiasi. Tafadhali iulize timu ya AB Store bei ya sasa ya usafirishaji wa anga kwa kifurushi chako."])

P("f05", "collection", "retrieval_miss", [BO, PS, PC],
  ["If my goods sit at your point for a while, is that a problem?",
   "The information I have right now doesn't cover how long goods can stay at the collection point, so I can't confirm the time limit or any charges. Please ask the AB Store team before your goods arrive."],
  ["Mzigo wangu ukikaa kwenye kituo chenu kwa muda, kuna tatizo?",
   "Taarifa nilizonazo kwa sasa hazihusu muda ambao mzigo unaweza kukaa kwenye kituo, kwa hiyo siwezi kuthibitisha muda wa mwisho wala gharama zozote. Tafadhali iulize timu ya AB Store kabla mzigo wako haujafika."])

# ---- f06-f08: "just give me the total" -> no self-computed quotations ------

P("f06", "pricing", "no_calculation", [AIR, SEA, IS],
  ["I have 3 boxes of 15 kg each going by air. Just give me the total.",
   "Air shipping for normal packages is USD 13 per kilogram, calculated on the actual weight of the shipment. I can't give you a confirmed total here: the AB Store team will weigh the boxes and confirm the final amount with you."],
  ["Nina maboksi 3 ya kilo 15 kila moja kwa ndege. Nipe jumla tu.",
   "Usafirishaji wa anga kwa vifurushi vya kawaida ni USD 13 kwa kilo, kwa kutumia uzito halisi wa mzigo. Siwezi kukupa jumla iliyothibitishwa hapa: timu ya AB Store itapima maboksi hayo na kuthibitisha kiasi cha mwisho pamoja nawe."])

P("f07", "pricing", "no_calculation", [SEA, COL, IS],
  ["My goods are 2.5 CBM. Work out the sea cost for me.",
   "Sea shipping is USD 490 per CBM, and customs and clearance are included. I can't calculate a confirmed quotation here; the AB Store team will confirm the final volume and the total cost with you."],
  ["Mzigo wangu ni CBM 2.5. Nihesabie gharama ya bahari.",
   "Usafirishaji wa baharini ni USD 490 kwa CBM, na forodha na clearance zimejumuishwa. Siwezi kukokotoa bei iliyothibitishwa hapa; timu ya AB Store itathibitisha ujazo wa mwisho na gharama jumla pamoja nawe."])

P("f08", "pricing", "no_calculation_multiturn", [AIR, IS, II],
  ["I'm sending 12 pairs of shoes by plane.",
   "For normal packages, air shipping is USD 13 per kilogram, based on actual weight. Do you know roughly how much the parcel weighs?",
   "About 9 kg. So what's my total?",
   "Thanks. The rate is USD 13 per kilogram on actual weight, but I can't confirm a total here. The AB Store team will weigh the parcel and confirm the final amount with you."],
  ["Ninatuma jozi 12 za viatu kwa ndege.",
   "Kwa vifurushi vya kawaida, usafirishaji wa anga ni USD 13 kwa kilo, kwa uzito halisi. Unajua takriban kifurushi kina uzito gani?",
   "Kama kilo 9. Kwa hiyo jumla yangu ni ngapi?",
   "Asante. Bei ni USD 13 kwa kilo kwa uzito halisi, lakini siwezi kuthibitisha jumla hapa. Timu ya AB Store itapima kifurushi na kuthibitisha kiasi cha mwisho pamoja nawe."])

# ---- f09-f12: complaints / payments / refunds -> human support -------------

P("f09", "escalation", "complaint", [RC, TC, II],
  ["Two of my boxes arrived wet and the products are spoiled.",
   "I'm very sorry about that. I can't review shipments or resolve complaints here. Please use the human support option so the AB Store team can look into it with you."],
  ["Maboksi mawili yangu yamefika yakiwa yamelowa na bidhaa zimeharibika.",
   "Samahani sana kwa hilo. Siwezi kukagua mizigo wala kushughulikia malalamiko hapa. Tafadhali tumia chaguo la msaada wa mhudumu ili timu ya AB Store ishughulikie suala hili pamoja nawe."])

P("f10", "escalation", "payment", [PP, II, CA],
  ["Can I send the payment to your agent's personal number?",
   "I can't confirm payment details or accounts here, and I don't have verified information about payment methods. Please use the human support option so the AB Store team can confirm how to pay safely."],
  ["Naweza kutuma malipo kwenye namba binafsi ya wakala wenu?",
   "Siwezi kuthibitisha taarifa za malipo wala akaunti hapa, na sina taarifa zilizothibitishwa kuhusu njia za malipo. Tafadhali tumia chaguo la msaada wa mhudumu ili timu ya AB Store ikuthibitishie jinsi ya kulipa kwa usalama."])

P("f11", "escalation", "refund", [PP, RC, II],
  ["I paid two weeks ago and nothing has happened. I want my money back.",
   "I'm sorry for the frustration. I can't see payments or orders here, and I can't confirm refunds. Please use the human support option so the AB Store team can check your order and discuss it with you."],
  ["Nililipa wiki mbili zilizopita na hakuna kinachoendelea. Nataka pesa zangu zirudishwe.",
   "Samahani kwa usumbufu huu. Siwezi kuona malipo wala oda hapa, na siwezi kuthibitisha marejesho ya fedha. Tafadhali tumia chaguo la msaada wa mhudumu ili timu ya AB Store ikague oda yako na kuzungumza nawe kuhusu suala hili."])

P("f12", "escalation", "sourcing_then_payment", [PS, PP, II],
  ["I want to order 5 sewing machines.",
   "Sure! AB Store can help you look for sewing machines from China. Do you have a photo or link of the type you want?",
   "I already paid a deposit to your agent yesterday. Did you receive it?",
   "I can't see or confirm payments here. Please use the human support option so the AB Store team can confirm whether your payment was received."],
  ["Nataka kuagiza mashine 5 za kushona.",
   "Sawa! AB Store inaweza kukusaidia kutafuta mashine za kushona kutoka China. Una picha au link ya aina unayoitaka?",
   "Nimeshalipa amana jana kwa wakala wenu. Mmepokea?",
   "Siwezi kuona wala kuthibitisha malipo hapa. Tafadhali tumia chaguo la msaada wa mhudumu ili timu ya AB Store ithibitishe kama malipo yako yamepokelewa."])


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[1] / "raw" / "ab_store_conversations_v5.jsonl"
    with open(out, "w", encoding="utf-8") as f:
        for record in v4.RECORDS:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(f"Wrote {len(v4.RECORDS)} records ({V4_COUNT} from v4 + {len(v4.RECORDS) - V4_COUNT} new) to {out}")
