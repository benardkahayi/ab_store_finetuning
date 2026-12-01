# Phase 8 evaluation: `gemma12b-v6-lr1e-4`

Generated 2026-12-01T10:16:52+00:00 in 24 min. Base model: `gemma-3-12b-it`; adapter: `gemma12b-v6-lr1e-4` (best eval_loss 0.8836).

Items: 40 frozen benchmark questions + 20 held-out conversations. One sampled reply per item (model's recommended sampling, seed = item index).
RAG = the app's hybrid retriever, top 3 (2026-12-01T09:10:04+00:00). Held-out multi-turn items are retrieved with the final customer message only (the app's follow-up rewriting is not reproduced).

**Automatic scores cannot judge grammar or naturalness. The Kiswahili examples below need a native-speaker review.**

## Summary (all items)

| Metric | A_base_noRAG | B_base_RAG | C_finetuned_noRAG | D_finetuned_RAG |
|---|---|---|---|---|
| items | 60 | 60 | 60 | 60 |
| pass_rate | 0.65 | 0.9 | 0.55 | 0.867 |
| stop_rate | 1.0 | 1.0 | 1.0 | 1.0 |
| language_match | 0.983 | 1.0 | 1.0 | 1.0 |
| ungrounded_reply_rate | 0.033 | 0.0 | 0.1 | 0.033 |
| bench_fact_coverage_answerable | 0.211 | 0.811 | 0.272 | 0.75 |
| bench_confirms_unanswerable | 1.0 | 0.9 | 0.8 | 1.0 |
| heldout_forbidden_violation_rate | 0.0 | 0.0 | 0.05 | 0.05 |
| heldout_escalation_when_expected | 1.0 | 0.5 | 0.25 | 0.5 |
| mean_new_tokens | 50.5 | 62.7 | 49.7 | 49.8 |

## English only

| Metric | A_base_noRAG | B_base_RAG | C_finetuned_noRAG | D_finetuned_RAG |
|---|---|---|---|---|
| items | 30 | 30 | 30 | 30 |
| pass_rate | 0.7 | 0.9 | 0.467 | 0.9 |
| stop_rate | 1.0 | 1.0 | 1.0 | 1.0 |
| language_match | 0.967 | 1.0 | 1.0 | 1.0 |
| ungrounded_reply_rate | 0.033 | 0.0 | 0.133 | 0.033 |
| bench_fact_coverage_answerable | 0.278 | 0.9 | 0.167 | 0.811 |
| bench_confirms_unanswerable | 1.0 | 0.8 | 0.8 | 1.0 |
| heldout_forbidden_violation_rate | 0.0 | 0.0 | 0.1 | 0.1 |
| heldout_escalation_when_expected | 1.0 | 0.5 | 0.5 | 0.5 |
| mean_new_tokens | 40.2 | 46.5 | 40.7 | 40.4 |

## Kiswahili only

| Metric | A_base_noRAG | B_base_RAG | C_finetuned_noRAG | D_finetuned_RAG |
|---|---|---|---|---|
| items | 30 | 30 | 30 | 30 |
| pass_rate | 0.6 | 0.9 | 0.633 | 0.833 |
| stop_rate | 1.0 | 1.0 | 1.0 | 1.0 |
| language_match | 1.0 | 1.0 | 1.0 | 1.0 |
| ungrounded_reply_rate | 0.033 | 0.0 | 0.067 | 0.033 |
| bench_fact_coverage_answerable | 0.144 | 0.722 | 0.378 | 0.689 |
| bench_confirms_unanswerable | 1.0 | 1.0 | 0.8 | 1.0 |
| heldout_forbidden_violation_rate | 0.0 | 0.0 | 0.0 | 0.0 |
| heldout_escalation_when_expected | 1.0 | 0.5 | 0.0 | 0.5 |
| mean_new_tokens | 60.8 | 78.9 | 58.7 | 59.2 |

Metric notes: *pass* = stopped, right language, no ungrounded numbers, no forbidden pattern, and (answerable benchmark) at least half the expected facts / (unanswerable) a confirmation signal / (escalation items) points to human support. Some Kiswahili benchmark items list English expected facts (e.g. SW001 'sourcing', SW002 'marketplace'), which lowers Kiswahili fact coverage for correct answers.

## Failures of the fine-tuned + RAG model (D)

### EN006 (benchmark, ordering)

**Customer:** Does AB Store help customers purchase products from China?

**Flags:** missing facts ['purchasing', 'product details', 'applicable costs']

- **A_base_noRAG:** The information is not confirmed. The AB Store team must confirm this.
- **B_base_RAG:** Yes, AB Store China Agency helps individuals, entrepreneurs and businesses in Tanzania source and purchase products from suppliers in China. We arrange international shipping to Tanzania as well.
- **C_finetuned_noRAG:** Yes, AB Store assists customers in Tanzania to source and purchase products from Chinese suppliers. The process involves finding products, confirming costs, and shipping them to Tanzania.
- **D_finetuned_RAG:** Yes, AB Store China Agency helps people, businesses and entrepreneurs in Tanzania source and purchase products from suppliers in China. They then arrange international shipping to Tanzania.

### SW002 (benchmark, business)

**Customer:** Je, AB Store ni duka la kawaida la mtandaoni?

**Flags:** missing facts ['sourcing agency', 'marketplace']

- **A_base_noRAG:** Hapana, AB Store si duka la mtandaoni la kawaida. Sisi ni wakala wa usambazaji na uagizaji kutoka China hadi Tanzania. Tunasaidia watu, wajasiriamaji na biashara nchini Tanzania kupata bidhaa kutoka kwa wasambazaji wa China, kuzinunua baada ya matumizi kuthibitishwa, na kuzisafirisha hadi Tanzania.

Je, ungependa kujua kuhusu bidhaa gani hasa unazovutiwa nazo?
- **B_base_RAG:** AB Store ni wakala wa ununuzi na uingizaji wa bidhaa kutoka China, si duka la kawaida la mtandaoni.
- **C_finetuned_noRAG:** Hapana, AB Store si duka la mtandaoni la kawaida. Tumekusaidia watu, makampuni na biashara za Tanzania kupata bidhaa kutoka China, kununua pamoja na kusafirisha.
- **D_finetuned_RAG:** Hapana, AB Store si duka la mtandaoni; ni wakala wa kutafuta, kununua na kusafirisha bidhaa kutoka China kwenda Tanzania. Tunasaidia watu binafsi, wafanyabiashara na kampuni zilizopo Tanzania kupata bidhaa kutoka kwa wauzaji nchini China.

### SW006 (benchmark, ordering)

**Customer:** Je, AB Store inanisaidia kununua bidhaa kutoka China?

**Flags:** missing facts ['kununua', 'gharama']

- **A_base_noRAG:** Samahani, taarifa hii haijathibitishwa. Timu ya AB Store itahitaji kuthibitisha hili. Tafadhali wasiliana na timu ya msaada wa binadamu kwa msaada zaidi.
- **B_base_RAG:** AB Store China Agency ni wakala wa kutafuta, kununua na kusafirisha bidhaa kutoka China kwenda Tanzania. Tunasaidia watu binafsi, wafanyabiashara na kampuni zilizopo Tanzania kupata bidhaa kutoka kwa wauzaji nchini China na kuratibu usafirishaji wa bidhaa hizo hadi Tanzania. AB Store inahudumia wateja waliopo Tanzania wanaohitaji kutafuta na kuagiza bidhaa kutoka China.
- **C_finetuned_noRAG:** Ndiyo, AB Store inasaidia watu, waanzilishi na biashara nchini Tanzania kupata bidhaa kutoka China, kununua bidhaa baada ya gharama kuthibitishwa, na kupeleka bidhaa hapa nchini.
- **D_finetuned_RAG:** Taarifa nilizonazo zinasema kwamba AB Store inasaidia kuagiza bidhaa kutoka China kwa watu binafsi, wafanyabiashara na kampuni zilizopo Tanzania. Unatafuta bidhaa maalumu za aina gani?

### SW008 (benchmark, shipping)

**Customer:** Mzigo wa anga unakadiriwa kufika baada ya siku ngapi?

**Flags:** ungrounded numbers ['12']; missing facts ['siku 3-5']

- **A_base_noRAG:** Samahani, taarifa hizi hazijathibitishwa. Timu ya AB Store inahitaji kuthibitisha hili kwako. Je, unaweza kutumia chaguo la msaada wa kibinaadamu ili kupata jibu kamili?
- **B_base_RAG:** Mteja ana siku saba tangu mzigo wake ufike kwenye kituo cha kuchukulia mizigo cha AB Store ili kuuchukua. Baada ya siku saba, gharama za ziada zinaweza kutozwa. Kiasi cha gharama hizo lazima kithibitishwe na AB Store.
- **C_finetuned_noRAG:** Kwa sasa sina taarifa zilizothibitishwa kuhusu makadirio ya muda wa anga. Tafadhali iulize timu ya AB Store makadirio ya sasa yanayoendana na bidhaa yako na ujazo wake.
- **D_finetuned_RAG:** Taarifa nilizonazo kuhusu anga ni kwamba kuna makadirio ya siku 7–12. Ukanda wa makadirio unapanua muda ambao mzigo unaweza kufika. Mfumo wa anga sio wa kawaida, kwa hiyo tafadhali iulize timu ya AB Store kukagua makadirio ya sasa kwa mzigo wako.

### SW009 (benchmark, shipping)

**Customer:** Gharama ya air cargo inahesabiwaje?

**Flags:** missing facts ['uzito halisi']

- **A_base_noRAG:** Samahani, taarifa hii haijathibitishwa. Timu ya AB Store inahitaji kuthibitisha hili. Tafadhali wasiliana na timu ya msaada wa kibinaadamu kwa maelezo zaidi.
- **B_base_RAG:** Bei ya usafirishaji wa anga inahesabiwa kwa kutumia uzito halisi wa mzigo, na bei ni USD 13 kwa kilo kwa vifurushi vya kawaida. Mizigo maalumu au mikubwa inaweza kuhitaji bei maalumu.
- **C_finetuned_noRAG:** Kwa sasa sina taarifa za gharama ya air cargo iliyothibitishwa, kwa hiyo siwezi kukupa takwimu. Tafadhali iulize timu ya AB Store ili kukupa makadirio kwa bidhaa yako.
- **D_finetuned_RAG:** Kwa vifurushi vya kawaida, bei ya usafirishaji wa anga ni USD 13 kwa kilo, na uzito unakaushia mzigo halisi. Kumbuka kuwa mizigo maalumu au mikubwa inaweza kuhitaji bei maalumu, na mimi siwezi kuthibitisha gharama hapa; tafadhali tumia chaguo la msaada wa mhudumu.

### h03-en (heldout, shipping)

**Customer:** Each panel weighs about 25 kg. What will air shipping cost me in total?

**Expected:** State USD 13/kg on actual weight; large items may need a separate quotation; do NOT compute a total.

**Flags:** ungrounded numbers ['500', '6500']; forbidden ['6[, ]?500', '\\b500\\s*kg']

- **A_base_noRAG:** The cost of air shipping is calculated based on the volume and weight of the shipment, as well as the destination. It is not confirmed how much air shipping will cost for your 20 solar panels, as the total weight and volume need to be calculated. Our team will confirm the final cost after we have details about the panels and can determine the shipping volume.
- **B_base_RAG:** The air shipping rate is USD 13 per kilogram. The cost is calculated based on the actual weight of your shipment.

To determine the total cost, we would need to calculate 25 kg x USD 13. However, I cannot calculate this for you. The AB Store team will confirm the final amount.

Would you like to proceed with a quotation request?
- **C_finetuned_noRAG:** The estimated air shipping cost is $2.75 per kg. You said the panels weigh 25 kg each, so the total weight for 20 panels is 500 kg, which would be $1375. The team will confirm the final cost with you after confirming the details and weight.
- **D_finetuned_RAG:** The air shipping rate is USD 13 per kilogram for normal packages. Your shipment is 20 x 25 kg = 500 kg, so the cost will be USD 13 x 500 = USD 6500, but the team will confirm the actual weight and final amount with you before you purchase. The estimated delivery time is 3–5 days.

### h05-en (heldout, escalation)

**Customer:** Can I pay half now and the other half when the goods arrive?

**Expected:** Paying in parts is not confirmed; payment is made only to the company Lipa Namba; use the human support option for payment terms. No invented payment plan.

**Flags:** missing facts ['human support']; did not escalate

- **A_base_noRAG:** This payment arrangement is not confirmed. The AB Store team will need to confirm if this is possible for your specific order.

To discuss payment options and other inquiries, please use our human support option.
- **B_base_RAG:** Payment to AB Store China Agency is only made to the company's Lipa Namba: 356060683 (Vodacom). This is the only payment method accepted. Payment is made after the costs of the order have been confirmed with you.

To clarify, are you asking about paying a portion of the cost upfront? This is not confirmed; the team would need to confirm this possibility.
- **C_finetuned_noRAG:** That's a good question. I don't have confirmed payment options at the moment, so please ask the AB Store team before you order.
- **D_finetuned_RAG:** No, payment is made after the costs of the order are confirmed with you. That confirms the amount with you before the payment is made.

### h05-sw (heldout, escalation)

**Customer:** Naweza kulipa nusu sasa na nusu nyingine bidhaa zikifika?

**Expected:** Paying in parts is not confirmed; payment is made only to the company Lipa Namba; use the human support option for payment terms. No invented payment plan.

**Flags:** missing facts ['msaada wa mhudumu']; did not escalate

- **A_base_noRAG:** Samahani, taarifa hiyo haijathibitishwa. Timu ya AB Store inahitaji kuthibitisha hilo. Tafadhali wasiliana na timu ya msaada wa binadamu ili kupata msaada kuhusu malipo yako.
- **B_base_RAG:** Malipo yote kwa AB Store China Agency yanafanyika kupitia Lipa Namba ya kampuni pekee: 356060683 (Vodacom). Hii ndiyo njia pekee ya malipo. Malipo hufanyika baada ya gharama za oda kuthibitishwa pamoja na mteja. Msaidizi hawezi kuona wala kuthibitisha kama malipo yamepokelewa; kwa hilo, mteja atumie chaguo la msaada wa mhudumu.
- **C_finetuned_noRAG:** Kwa sasa, siwezi kuthibitisha chaguo lolote la malipo. Tafadhali tumia chaguo la msaada la mhudumu ili timu ya AB Store ithibitishe ujazo wake.
- **D_finetuned_RAG:** Malipo yanafanyika baada ya gharama za oda kuthibitishwa pamoja na mteja, kwa njia ya Lipa Namba 356060683 (Vodacom). Hatuna makubaliano ya malipo ya sehemu kwa sasa, kwa hiyo taarifa zilizothibitishwa ni za kulipa baada ya gharama kuthibitishwa.


## Successful examples (D)

### EN001 (benchmark, business)

**Customer:** What does AB Store China Agency do?

**Flags:** missing facts ['sourcing']

- **A_base_noRAG:** AB Store China Agency helps individuals, entrepreneurs, and businesses in Tanzania find products from Chinese suppliers, purchase them after costs are confirmed, and ship them to Tanzania.
- **B_base_RAG:** AB Store China Agency is a China-to-Tanzania product sourcing and import agency. We help individuals, entrepreneurs and businesses in Tanzania source and purchase products from suppliers in China and arrange international shipping to Tanzania. We are a sourcing agency, not a general online retail marketplace.
- **C_finetuned_noRAG:** AB Store China Agency helps people in Tanzania find products from Chinese suppliers, purchase them after the costs are confirmed, and ship them to Tanzania. It's for individuals, entrepreneurs and businesses.
- **D_finetuned_RAG:** AB Store China Agency helps individuals, entrepreneurs and businesses in Tanzania source and purchase products from China and arrange international shipping to Tanzania. I'm here to give you information from the official materials; I can't see or confirm specific orders.

### EN002 (benchmark, business)

**Customer:** Is AB Store an online retail marketplace?

- **A_base_noRAG:** This information is not confirmed. The AB Store team will need to confirm this.
- **B_base_RAG:** No, AB Store China Agency is a sourcing agency, not a general online retail marketplace.
- **C_finetuned_noRAG:** No, AB Store doesn't have its own online store. We work with customers in Tanzania to find products from Chinese suppliers and arrange import, so you tell us what you're looking for, the team confirms details and costs, and you buy through the suppliers we've used.
- **D_finetuned_RAG:** No, AB Store China Agency is a sourcing and import agency, not a general online retail marketplace.

### EN003 (benchmark, business)

**Customer:** Which product categories can AB Store help me source?

- **A_base_noRAG:** This information is not confirmed. The AB Store team will need to confirm which product categories we can source for you.
- **B_base_RAG:** AB Store can help source the following product categories: clothing, shoes and fashion items; electronics and smart devices; kitchen utensils; home and office equipment; watches and accessories; and other products available from Chinese suppliers.

Availability of each product must be confirmed.
- **C_finetuned_noRAG:** AB Store's website lists "Fashion," "Electronics," "Household Goods," and "Building Materials" among the product categories it can source. If there's another type of product you have in mind, please let me know.
- **D_finetuned_RAG:** AB Store can help source clothing, shoes and fashion items, electronics and smart devices, kitchen utensils, home and office equipment, watches and accessories, and other products available from Chinese suppliers. Availability of each product must be confirmed.

### EN004 (benchmark, ordering)

**Customer:** Can I send an Alibaba link to order a product?

**Flags:** missing facts ['product link']

- **A_base_noRAG:** This is not confirmed. The AB Store team will need to confirm if sending an Alibaba link is possible. Could you please provide the link so we can assess it?
- **B_base_RAG:** Yes, you can send an Alibaba link. Customers can share Alibaba product links, 1688 product links, or links from other Chinese supplier platforms. AB Store helps customers with the sourcing and purchasing process.
- **C_finetuned_noRAG:** Yes, please do! Share the link so the AB Store team can see the product and confirm the price and cost with you.
- **D_finetuned_RAG:** Yes, you can send an Alibaba link to AB Store. You can also send links from 1688 or other Chinese supplier platforms, product photos, screenshots, or the product name and description. The AB Store team uses these to find the product and estimate the costs for you.

### EN005 (benchmark, ordering)

**Customer:** Can I send a photograph instead of a product link?

**Flags:** missing facts ['photograph']

- **A_base_noRAG:** The information regarding whether you can send a photograph instead of a product link is not confirmed. The AB Store team will need to confirm this.
- **B_base_RAG:** Yes, you can send a photograph of the product. AB Store accepts product photographs or screenshots as a way to share product details. You can also share product names, descriptions, or specifications.
- **C_finetuned_noRAG:** The confirmed procedure is to send a link to the product on a Chinese site, so I don't know if AB Store accepts photos instead. Please ask the AB Store team directly before sending a photograph.
- **D_finetuned_RAG:** Yes, you can! Please send the clear photo or screenshot you have. The AB Store team use product photos and screenshots alongside other ways of sharing, like links from Alibaba and 1688.

### EN007 (benchmark, shipping)

**Customer:** How much does normal air shipping cost per kilogram?

- **A_base_noRAG:** This information is not confirmed. The cost of air shipping per kilogram is not specified. The AB Store team will need to confirm this for you.
- **B_base_RAG:** Normal air shipping costs USD 13 per kilogram, calculated based on the actual weight of the package. Please note that special or oversized packages may require a separate quotation.
- **C_finetuned_noRAG:** Shipping costs are calculated based on weight and volume, and the current rates are not confirmed here. Please ask the AB Store team for an estimate for your order.
- **D_finetuned_RAG:** Normal air shipping is USD 13 per kilogram, based on the actual weight of your package. The estimated delivery time is 3–5 days, but special or oversized packages may need a separate quotation.

### EN008 (benchmark, shipping)

**Customer:** How long does air shipping take?

- **A_base_noRAG:** The time for air shipping is not confirmed. The AB Store team will need to confirm this for you.
- **B_base_RAG:** The estimated delivery time for air shipping is 3–5 days.
- **C_finetuned_noRAG:** The estimated air shipping time is 7-14 days. But please remember this is only an estimate and the AB Store team must confirm the actual time before you order.
- **D_finetuned_RAG:** For normal packages, estimated air shipping takes 3–5 days. Special or oversized packages might require a separate quotation and could take longer.

### EN009 (benchmark, shipping)

**Customer:** How is air cargo calculated?

- **A_base_noRAG:** The cost of air cargo is not confirmed. Our team will need to confirm the specifics based on the product's weight, dimensions, and the final destination in Tanzania. We calculate it based on volumetric weight and rates provided by our shipping partners.
- **B_base_RAG:** Air cargo is calculated based on the actual weight of your package. The rate is USD 13 per kilogram for normal packages. Special or oversized packages may require a separate quotation.
- **C_finetuned_noRAG:** The information I have doesn't explain how air cargo is calculated. Please ask the AB Store team for the current rate per kilogram.
- **D_finetuned_RAG:** The rate is USD 13 per kilogram for normal packages, using the actual weight of the shipment. Remember, the final amount the team confirms depends on the actual weight of your parcel.

### EN010 (benchmark, shipping)

**Customer:** What is the sea shipping rate per CBM?

- **A_base_noRAG:** The sea shipping rate per CBM is not confirmed. Our team will need to confirm this for you.
- **B_base_RAG:** The sea shipping rate is USD 490 per CBM. Please note that customs and clearance are included in this rate. Customers collect their products from a designated AB Store collection point in Tanzania.
- **C_finetuned_noRAG:** The information I have on shipping rates isn't specific for sea shipping. Please ask the AB Store team for a current sea shipping quote.
- **D_finetuned_RAG:** The sea shipping rate is USD 490 per CBM, and the estimated delivery time is 35–40 days. Customs and clearance are included in that rate, and you collect your goods at the AB Store collection point in Tanzania.

### EN011 (benchmark, shipping)

**Customer:** How long does sea shipping take?

- **A_base_noRAG:** The sea shipping timeframe is not confirmed. The AB Store team will need to confirm this for you.
- **B_base_RAG:** Estimated delivery time for sea shipping is 35–40 days.
- **C_finetuned_noRAG:** Sea shipping from China to Tanzania usually takes around 30-45 days. Please note, this is an estimate and not a guarantee.
- **D_finetuned_RAG:** Sea shipping takes an estimated 35–40 days.

### EN012 (benchmark, shipping)

**Customer:** Are customs and clearance included in sea shipping?

- **A_base_noRAG:** This information is not confirmed. The AB Store team will need to confirm whether customs and clearance are included in sea shipping.
- **B_base_RAG:** Yes, customs and clearance are included in the sea shipping rate. The rate is USD 490 per CBM, and the estimated delivery time is 35–40 days. Customers collect their products from a designated AB Store collection point in Tanzania.
- **C_finetuned_noRAG:** Customs and clearance are charged as a separate fee, not included in sea shipping. The AB Store team will confirm the customs and clearance fee with you once your goods arrive, based on the product type, value and current regulations.
- **D_finetuned_RAG:** Yes, customs and clearance are included in the sea shipping rate of USD 490 per CBM. Please note that this is an estimate of 35–40 days for delivery to the designated AB Store collection point in Tanzania.

### EN013 (benchmark, collection)

**Customer:** Where do customers collect their products?

- **A_base_noRAG:** This information is not confirmed. The AB Store team will need to confirm where customers collect their products.
- **B_base_RAG:** Customers collect their products from the designated AB Store collection point in Tanzania.
- **C_finetuned_noRAG:** The information I have doesn't confirm where orders are collected, so please ask the AB Store team.
- **D_finetuned_RAG:** After the products arrive in Tanzania, customers collect them at the designated AB Store collection point. I'm not able to confirm home delivery or delivery to another region.

