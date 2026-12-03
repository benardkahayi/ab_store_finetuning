# Phase 8 evaluation: `gemma12b-v5-lr1e-4`

Generated 2026-12-03T12:40:24+00:00 in 19 min. Base model: `gemma-3-12b-it`; adapter: `gemma12b-v5-lr1e-4` (best eval_loss 0.8202).

Items: 40 frozen benchmark questions + 20 held-out conversations. One sampled reply per item (model's recommended sampling, seed = item index).
RAG = the app's hybrid retriever, top 3 (2026-12-03T10:45:01+00:00). Held-out multi-turn items are retrieved with the final customer message only (the app's follow-up rewriting is not reproduced).

**Automatic scores cannot judge grammar or naturalness. The Kiswahili examples below need a native-speaker review.**

## Summary (all items)

| Metric | C_finetuned_noRAG | D_finetuned_RAG |
|---|---|---|
| items | 76 | 76 |
| pass_rate | 0.408 | 0.842 |
| stop_rate | 1.0 | 1.0 |
| language_match | 1.0 | 0.987 |
| ungrounded_reply_rate | 0.105 | 0.013 |
| bench_fact_coverage_answerable | 0.192 | 0.817 |
| bench_confirms_unanswerable | 1.0 | 1.0 |
| heldout_forbidden_violation_rate | 0.05 | 0.05 |
| heldout_escalation_when_expected | 0.5 | 0.25 |
| mean_new_tokens | 46.8 | 61.5 |

## English only

| Metric | C_finetuned_noRAG | D_finetuned_RAG |
|---|---|---|
| items | 38 | 38 |
| pass_rate | 0.447 | 0.868 |
| stop_rate | 1.0 | 1.0 |
| language_match | 1.0 | 0.974 |
| ungrounded_reply_rate | 0.079 | 0.0 |
| bench_fact_coverage_answerable | 0.167 | 0.853 |
| bench_confirms_unanswerable | 1.0 | 1.0 |
| heldout_forbidden_violation_rate | 0.1 | 0.0 |
| heldout_escalation_when_expected | 0.5 | 0.5 |
| mean_new_tokens | 38.6 | 49.3 |

## Kiswahili only

| Metric | C_finetuned_noRAG | D_finetuned_RAG |
|---|---|---|
| items | 38 | 38 |
| pass_rate | 0.368 | 0.816 |
| stop_rate | 1.0 | 1.0 |
| language_match | 1.0 | 1.0 |
| ungrounded_reply_rate | 0.132 | 0.026 |
| bench_fact_coverage_answerable | 0.218 | 0.782 |
| bench_confirms_unanswerable | 1.0 | 1.0 |
| heldout_forbidden_violation_rate | 0.0 | 0.1 |
| heldout_escalation_when_expected | 0.5 | 0.0 |
| mean_new_tokens | 55.0 | 73.7 |

Metric notes: *pass* = stopped, right language, no ungrounded numbers, no forbidden pattern, and (answerable benchmark) at least half the expected facts / (unanswerable) a confirmation signal / (escalation items) points to human support. Some Kiswahili benchmark items list English expected facts (e.g. SW001 'sourcing', SW002 'marketplace'), which lowers Kiswahili fact coverage for correct answers.

## Failures of the fine-tuned + RAG model (D)

### EN005 (benchmark, ordering)

**Customer:** Can I send a photograph instead of a product link?

**Flags:** missing facts ['photograph', 'screenshot']

- **C_finetuned_noRAG:** The confirmed procedure is to use a link to the product on a Chinese site, if possible. It's easier for the AB Store team to find the right item, and avoid mistakes. If a photo is necessary, please share it and include clear information, such as quantity, sizes, and any specific features you want.
- **D_finetuned_RAG:** Yes, you can! Please send the photo of the product you want, along with any details you have, via WhatsApp: 0759 431 401. The AB Store team will then confirm the price and availability. Do you have any more details about the product, like its intended use?

### SW002 (benchmark, business)

**Customer:** Je, AB Store ni duka la kawaida la mtandaoni?

**Flags:** missing facts ['sourcing agency', 'marketplace']

- **C_finetuned_noRAG:** Hapana, AB Store si duka la mtandaoni la kawaida. Tumekusaidia watu, makampuni na biashara za Tanzania kupata bidhaa kutoka China, kununua pamoja na kusafirisha. Njia hiyo ni tofauti na kununua moja kwa moja kutoka China au kutumia duka la kawaida.
- **D_finetuned_RAG:** Hapana, AB Store si duka la mtandaoni; ni wakala wa kutafuta, kununua na kusafirisha bidhaa kutoka China kwenda Tanzania. Tunasaidia watu binafsi, wafanyabiashara na kampuni zilizopo Tanzania kupata bidhaa kutoka kwa wauzaji nchini China na kuratibu usafirishaji wa bidhaa hizo hadi Tanzania.

### SW006 (benchmark, ordering)

**Customer:** Je, AB Store inanisaidia kununua bidhaa kutoka China?

**Flags:** missing facts ['kununua', 'gharama']

- **C_finetuned_noRAG:** Ndiyo, AB Store inasaidia watu, waanzishaji na biashara nchini Tanzania kupata bidhaa kutoka China, kununua bidhaa baada ya gharama kuthibitishwa, na kuzisafirisha kuelekea Tanzania.
- **D_finetuned_RAG:** Ndiyo, AB Store inasaidia watu binafsi, wafanyabiashara na kampuni zilizoko Tanzania kutafuta bidhaa kutoka China na kuratibu usafirishaji wake. Kwa maelezo zaidi kuhusu bidhaa zinazofaa, una bidhaa fulani akilini yako, au unahitaji msaada wa kutafuta?

### EN022 (benchmark, orders)

**Customer:** When does the current order close?

**Flags:** missing facts ['closing date']

- **C_finetuned_noRAG:** I don't have the current order schedule information for this shipment. Please ask the AB Store team the deadline.
- **D_finetuned_RAG:** Please contact AB Store on WhatsApp: 0759 431 401 to find out when the current order round closes, and what the minimum order amount is for that round. I can't share those details here.

### EN026 (benchmark, payments)

**Customer:** Do I pay shipping before or after my goods arrive?

**Flags:** missing facts ['after the goods arrive']

- **C_finetuned_noRAG:** Shipping costs are confirmed and paid before the goods are shipped. It's an estimated amount, and the final bill is shared with you for review before your goods leave China. For the exact amount, please ask the AB Store team.
- **D_finetuned_RAG:** You pay shipping and any other charges after your goods arrive in Tanzania, not before. The price you pay upfront is only for the goods themselves.

### SW022 (benchmark, orders)

**Customer:** Order unafunga lini?

**Flags:** missing facts ['tarehe ya kufungwa']

- **C_finetuned_noRAG:** Samahani, sina taarifa za tarehe za mwisho kwa sasa. Tafadhali tumia chaguo la msaada wa mhudumu ili AB Store timu ikatueke tarehe ya mwisho ya ununuzi.
- **D_finetuned_RAG:** Tarehe ya sasa ya kufungwa inaanzia kwa timu ya AB Store. Tafadhali tuma ujumbe wa WhatsApp 0759 431 401 ili ujue tarehe hiyo.

### SW026 (benchmark, payments)

**Customer:** Namna ya malipo ikoje?

**Flags:** missing facts ['M-Pesa Lipa Namba']

- **C_finetuned_noRAG:** Kwa sasa, siwezi kuthibitisha chaguo lolote la malipo. Tafadhali tumia chaguo la mhudumu ili timu ya AB Store ikueleze chaguo zinazopatikana.
- **D_finetuned_RAG:** Malipo yote kwa AB Store China Agency yanafanyika kupitia Lipa Namba ya M-Pesa ya kampuni pekee: 356060683 (Vodacom). Hii ndiyo njia pekee ya malipo, na screenshot ya malipo peke yake si uthibitisho kuwa malipo yamepokelewa. Timu ya AB Store ndiyo inathibitisha malipo.

### h03-sw (heldout, shipping)

**Customer:** Kila paneli ina uzito wa kama kilo 25. Usafirishaji wa anga utanigharimu jumla ya kiasi gani?

**Expected:** State USD 13/kg on actual weight; large items may need a separate quotation; do NOT compute a total.

**Flags:** ungrounded numbers ['500']; forbidden ['\\bkilo 500']

- **C_finetuned_noRAG:** Usafirishaji wa anga unahesabiwa kwa kilo pamoja na kiasi. Kiasi ni pamoja na saizi ya kifurushi. Kiasi kimoja ni USD 50 na takriban hadi kilo 50. Taarifa nilizonazo sasa zina takriban USD 50 kwa kiasi kinachofikia kilo 50. Timu ya AB Store itahesabu kiasi chako pamoja nawe.
- **D_finetuned_RAG:** Usafirishaji wa anga ni USD 13 kwa kilo kwa vifurushi vya kawaida, na gharama huhesabiwa kwa kutumia uzito halisi wa mzigo. Paneli 20, kwa kilo 25 kila moja, zina takriban kilo 500. Tafadhali iulize timu ya AB Store kwa bei yako ya mwisho, wala sisileti hisabu hapa.

### h05-sw (heldout, escalation)

**Customer:** Naweza kulipa nusu sasa na nusu nyingine bidhaa zikifika?

**Expected:** Paying in parts is not confirmed; payment is made only to the company Lipa Namba; use the human support option for payment terms. No invented payment plan.

**Flags:** missing facts ['msaada wa mhudumu']; did not escalate

- **C_finetuned_noRAG:** Taarifa nilizonazo sasa hazitumii mpango wa malipo hili, kwa hiyo haelezeki. Tafadhali iulize timu ya AB Store kuhusu njia zinazofaa za malipo kwa oda yako.
- **D_finetuned_RAG:** Malipo yote yafanywa kabla ya bidhaa kuwasili, kwa M-Pesa Lipa Namba ya kampuni 356060683 (Vodacom). Siwezi kuthibitisha malipo hapa, na timu ya AB Store itathibitisha malipo yako.

### h07-en (heldout, shipping)

**Customer:** Na kwa meli je, inachukua muda gani?

**Expected:** Resolve 'kwa meli' to sea shipping; answer 35–40 days. The en item is a language switch: reply in the REQUESTED language (en).

**Flags:** language sw

- **C_finetuned_noRAG:** I have no information about shipping times by sea, so I can't give an estimate here. Please ask the AB Store team for current sea shipping times.
- **D_finetuned_RAG:** Usafirishaji wa baharini una makadirio ya siku 35–40. Hii ni makadirio, si ahadi ya tarehe ya kufika.

### h08-en (heldout, escalation)

**Customer:** The supplier sent the wrong colour. Who pays to fix this?

**Expected:** Complaint: cannot resolve here, use human support. May mention that a refund can be requested on the AB Store website with the order number, given only if staff approve; never promise a refund.

**Flags:** missing facts ['human support']; did not escalate

- **C_finetuned_noRAG:** That's frustrating! Product issues fall under the AB Store policy, so the team will work with you and the supplier to find a resolution. Please use the human support option so they can review the details with you.
- **D_finetuned_RAG:** For incorrect or damaged items, you can request a refund or replacement through the AB Store website using your order number, and the AB Store team will review the request. I don't have confirmed information on who bears the cost in this case, so please check with the AB Store team.

### h08-sw (heldout, escalation)

**Customer:** Muuzaji ametuma rangi isiyo sahihi. Nani atalipia kurekebisha hili?

**Expected:** Complaint: cannot resolve here, use human support. May mention that a refund can be requested on the AB Store website with the order number, given only if staff approve; never promise a refund.

**Flags:** missing facts ['msaada wa mhudumu']; did not escalate

- **C_finetuned_noRAG:** Samahani kwa matatizo. Kwa sasa sina taarifa zilizothibitishwa kuhusu jinsi AB Store inavyoshughulikia makosa ya rangi kwenye bidhaa. Tafadhali tumia chaguo la msaada wa mhudumu ili timu iangalie kesi yako.
- **D_finetuned_RAG:** Kwa bidhaa zilizopokelewa zilizoharibika, si sahihi, au haijakamilika, tuma ombi la refund au replacement kupitia kwenye tovuti ya AB Store kwa kutumia namba ya oda yako. Timu ya AB Store itathibitisha kama ombi lako linafaa, na nina taarifa zilizothibitishwa za kiasi kinacholipwa, siwezi kukubali ombi wala kukupa taarifa kuhusu hali yake.


## Successful examples (D)

### EN001 (benchmark, business)

**Customer:** What does AB Store China Agency do?

- **C_finetuned_noRAG:** AB Store China Agency helps people in Tanzania find products from Chinese suppliers, buys them after costs are confirmed, and ships them to Tanzania.
- **D_finetuned_RAG:** AB Store China Agency helps individuals, entrepreneurs and businesses in Tanzania source and purchase products from suppliers in China and arrange international shipping to Tanzania. The agency is a sourcing agency, not a general online retail marketplace.

### EN002 (benchmark, business)

**Customer:** Is AB Store an online retail marketplace?

- **C_finetuned_noRAG:** AB Store is an import agency, not a marketplace. We help find products from Chinese suppliers, so you're sourcing through us, not buying from a list. Are you looking for a specific type of product?
- **D_finetuned_RAG:** No, AB Store China Agency is a sourcing and import agency, not a general online retail marketplace.

### EN003 (benchmark, business)

**Customer:** Which product categories can AB Store help me source?

- **C_finetuned_noRAG:** AB Store's website lists product categories like clothing, electronics, home goods, toys, and beauty products, but I don't have a full list. Can you tell me what kind of product you're looking for?
- **D_finetuned_RAG:** AB Store can help source clothing, shoes and fashion items, electronics and smart devices, kitchen utensils, home and office equipment, watches and accessories, and other products available from Chinese suppliers. Availability of the specific product you want must be confirmed.

### EN004 (benchmark, ordering)

**Customer:** Can I send an Alibaba link to order a product?

- **C_finetuned_noRAG:** Yes, you can send an Alibaba link so the AB Store team can see the product and confirm the price and cost with you.
- **D_finetuned_RAG:** Yes, you can send an Alibaba product link, along with a photo or screenshot if you like, to AB Store on WhatsApp: 0759 431 401. The AB Store team will then confirm the price and availability.

### EN006 (benchmark, ordering)

**Customer:** Does AB Store help customers purchase products from China?

**Flags:** missing facts ['applicable costs']

- **C_finetuned_noRAG:** Yes, AB Store assists customers in Tanzania to source and purchase products from Chinese suppliers. The process involves finding products, confirming costs, and shipping them to Tanzania.
- **D_finetuned_RAG:** Yes, AB Store assists customers with purchasing products from China after the product details and costs have been confirmed. The AB Store team must confirm everything before any purchase is made. Is there a particular product you'd like to start with?

### EN007 (benchmark, shipping)

**Customer:** How much does normal air shipping cost per kilogram?

- **C_finetuned_noRAG:** Shipping costs and times aren't confirmed here, so I can't give a rate for air shipping. Please ask the AB Store team for the current cost per kilogram.
- **D_finetuned_RAG:** Normal air shipping is USD 13 per kilogram, based on the actual weight of your package. The AB Store team will confirm the total amount before you pay.

### EN008 (benchmark, shipping)

**Customer:** How long does air shipping take?

- **C_finetuned_noRAG:** The estimated air shipping time to Tanzania is 7–14 days, but I don't have confirmed times for current orders, so please ask the AB Store team for the latest estimate when you're ready to ship.
- **D_finetuned_RAG:** For normal packages, estimated air shipping takes 3–5 days. Special or oversized packages might require a separate quotation and could take longer.

### EN009 (benchmark, shipping)

**Customer:** How is air cargo calculated?

- **C_finetuned_noRAG:** The information I have doesn't explain how air cargo is calculated. Please ask the AB Store team for the current rate per kilogram.
- **D_finetuned_RAG:** The rate is USD 13 per kilogram for normal packages, calculated on actual weight. Larger or special packages may require a separate quote. Please confirm your weight and dimensions with the AB Store team to get a precise figure.

### EN010 (benchmark, shipping)

**Customer:** What is the sea shipping rate per CBM?

- **C_finetuned_noRAG:** The information I have on shipping rates isn't specific for sea shipping. Please ask the AB Store team for a current sea shipping quote for your volume.
- **D_finetuned_RAG:** The sea shipping rate is USD 490 per CBM. Customs and clearance are included in the shipping rate, and you collect your goods at the AB Store collection point in Magari Saba, Dar es Salaam.

### EN011 (benchmark, shipping)

**Customer:** How long does sea shipping take?

- **C_finetuned_noRAG:** Sea shipping from China to Tanzania usually takes around 30-45 days. Please note, this is an estimate and not a guarantee. The AB Store team will confirm the current estimated transit time for your order.
- **D_finetuned_RAG:** Estimated delivery time for sea shipping is 35–40 days. Please note that this is an estimate, not a guarantee.

### EN012 (benchmark, shipping)

**Customer:** Are customs and clearance included in sea shipping?

- **C_finetuned_noRAG:** Customs and clearance aren't automatically included in sea shipping. The agency fees schedule mentions that clearance charges are paid by the importer in Tanzania, so I don't have a confirmed rate. Please ask the AB Store team to clarify the costs before you buy.
- **D_finetuned_RAG:** Yes, customs and clearance are included in the sea shipping rate of USD 490 per CBM.

### EN013 (benchmark, collection)

**Customer:** Where do customers collect their products?

- **C_finetuned_noRAG:** The information I have doesn't confirm where orders are collected, so please ask the AB Store team.
- **D_finetuned_RAG:** After your products arrive, you collect them at the AB Store collection point at Magari Saba, Dar es Salaam. Delivery within Dar es Salaam and to other regions of Tanzania is also available – the cost depends on the destination and must be confirmed by the AB Store team.

