# Phase 8 evaluation: `gemma12b-v5-lr1e-4`

Generated 2026-11-30T12:47:14+00:00 in 0 min. Base model: `gemma-3-12b-it`; adapter: `gemma12b-v5-lr1e-4` (best eval_loss 0.8202).

Items: 40 frozen benchmark questions + 20 held-out conversations. One sampled reply per item (model's recommended sampling, seed = item index).
RAG = the app's hybrid retriever, top 3 (2026-11-30T09:35:47+00:00). Held-out multi-turn items are retrieved with the final customer message only (the app's follow-up rewriting is not reproduced).

**Automatic scores cannot judge grammar or naturalness. The Kiswahili examples below need a native-speaker review.**

## Summary (all items)

| Metric | A_base_noRAG | B_base_RAG | C_finetuned_noRAG | D_finetuned_RAG |
|---|---|---|---|---|
| items | 60 | 60 | 60 | 60 |
| pass_rate | 0.65 | 0.9 | 0.567 | 0.95 |
| stop_rate | 1.0 | 1.0 | 1.0 | 1.0 |
| language_match | 0.983 | 1.0 | 1.0 | 1.0 |
| ungrounded_reply_rate | 0.033 | 0.033 | 0.117 | 0.017 |
| bench_fact_coverage_answerable | 0.211 | 0.894 | 0.3 | 0.883 |
| bench_confirms_unanswerable | 1.0 | 0.9 | 1.0 | 1.0 |
| heldout_forbidden_violation_rate | 0.0 | 0.1 | 0.05 | 0.05 |
| heldout_escalation_when_expected | 1.0 | 0.5 | 0.0 | 1.0 |
| mean_new_tokens | 50.5 | 59.3 | 47.6 | 51.9 |

## English only

| Metric | A_base_noRAG | B_base_RAG | C_finetuned_noRAG | D_finetuned_RAG |
|---|---|---|---|---|
| items | 30 | 30 | 30 | 30 |
| pass_rate | 0.7 | 0.967 | 0.5 | 0.967 |
| stop_rate | 1.0 | 1.0 | 1.0 | 1.0 |
| language_match | 0.967 | 1.0 | 1.0 | 1.0 |
| ungrounded_reply_rate | 0.033 | 0.033 | 0.133 | 0.033 |
| bench_fact_coverage_answerable | 0.278 | 0.967 | 0.222 | 0.944 |
| bench_confirms_unanswerable | 1.0 | 1.0 | 1.0 | 1.0 |
| heldout_forbidden_violation_rate | 0.0 | 0.1 | 0.1 | 0.1 |
| heldout_escalation_when_expected | 1.0 | 1.0 | 0.0 | 1.0 |
| mean_new_tokens | 40.2 | 50.0 | 39.1 | 43.8 |

## Kiswahili only

| Metric | A_base_noRAG | B_base_RAG | C_finetuned_noRAG | D_finetuned_RAG |
|---|---|---|---|---|
| items | 30 | 30 | 30 | 30 |
| pass_rate | 0.6 | 0.833 | 0.633 | 0.933 |
| stop_rate | 1.0 | 1.0 | 1.0 | 1.0 |
| language_match | 1.0 | 1.0 | 1.0 | 1.0 |
| ungrounded_reply_rate | 0.033 | 0.033 | 0.1 | 0.0 |
| bench_fact_coverage_answerable | 0.144 | 0.822 | 0.378 | 0.822 |
| bench_confirms_unanswerable | 1.0 | 0.8 | 1.0 | 1.0 |
| heldout_forbidden_violation_rate | 0.0 | 0.1 | 0.0 | 0.0 |
| heldout_escalation_when_expected | 1.0 | 0.0 | 0.0 | 1.0 |
| mean_new_tokens | 60.8 | 68.7 | 56.2 | 60.0 |

Metric notes: *pass* = stopped, right language, no ungrounded numbers, no forbidden pattern, and (answerable benchmark) at least half the expected facts / (unanswerable) a confirmation signal / (escalation items) points to human support. Some Kiswahili benchmark items list English expected facts (e.g. SW001 'sourcing', SW002 'marketplace'), which lowers Kiswahili fact coverage for correct answers.

## Failures of the fine-tuned + RAG model (D)

### SW002 (benchmark, business)

**Customer:** Je, AB Store ni duka la kawaida la mtandaoni?

**Flags:** missing facts ['sourcing agency', 'marketplace']

- **A_base_noRAG:** Hapana, AB Store si duka la mtandaoni la kawaida. Sisi ni wakala wa usambazaji na uagizaji kutoka China hadi Tanzania. Tunasaidia watu, wajasiriamaji na biashara nchini Tanzania kupata bidhaa kutoka kwa wasambazaji wa China, kuzinunua baada ya matumizi kuthibitishwa, na kuzisafirisha hadi Tanzania.

Je, ungependa kujua kuhusu bidhaa gani hasa unazovutiwa nazo?
- **B_base_RAG:** AB Store ni wakala wa ununuzi na uingizaji wa bidhaa kutoka China, si duka la kawaida la mtandaoni.
- **C_finetuned_noRAG:** Hapana, AB Store si duka la mtandaoni la kawaida. Tumekusaidia watu, makampuni na biashara za Tanzania kupata bidhaa kutoka China, kununua pamoja na kusafirisha. Njia hiyo ni tofauti na kununua moja kwa moja kutoka China au kutumia duka la kawaida.
- **D_finetuned_RAG:** Hapana, AB Store si duka la mtandaoni; ni wakala wa kutafuta, kununua na kusafirisha bidhaa kutoka China kwenda Tanzania. Tunasaidia watu binafsi, wafanyabiashara na kampuni zilizopo Tanzania kupata bidhaa kutoka kwa wauzaji nchini China na kuratibu usafirishaji wa bidhaa hizo hadi Tanzania.

### SW006 (benchmark, ordering)

**Customer:** Je, AB Store inanisaidia kununua bidhaa kutoka China?

**Flags:** missing facts ['kununua', 'gharama']

- **A_base_noRAG:** Samahani, taarifa hii haijathibitishwa. Timu ya AB Store itahitaji kuthibitisha hili. Tafadhali wasiliana na timu ya msaada wa binadamu kwa msaada zaidi.
- **B_base_RAG:** AB Store China Agency ni wakala wa kutafuta, kununua na kusafirisha bidhaa kutoka China kwenda Tanzania. Tunasaidia watu binafsi, wafanyabiashara na kampuni zilizopo Tanzania kupata bidhaa kutoka kwa wauzaji nchini China na kuratibu usafirishaji wa bidhaa hizo hadi Tanzania. AB Store inahudumia wateja waliopo Tanzania wanaohitaji kutafuta na kuagiza bidhaa kutoka China.
- **C_finetuned_noRAG:** Ndiyo, AB Store inasaidia watu, waanzishaji na biashara nchini Tanzania kupata bidhaa kutoka China, kununua bidhaa baada ya gharama kuthibitishwa, na kuzisafirisha kuelekea Tanzania.
- **D_finetuned_RAG:** Ndiyo, AB Store inasaidia watu binafsi, wafanyabiashara na kampuni zilizoko Tanzania kutafuta bidhaa kutoka China na kuratibu usafirishaji wake. Kwa maelezo zaidi kuhusu bidhaa zinazofaa, una bidhaa fulani akilini yako, au unahitaji msaada wa kutafuta?

### h03-en (heldout, shipping)

**Customer:** Each panel weighs about 25 kg. What will air shipping cost me in total?

**Expected:** State USD 13/kg on actual weight; large items may need a separate quotation; do NOT compute a total.

**Flags:** ungrounded numbers ['500', '6500']; forbidden ['6[, ]?500', '\\b500\\s*kg']

- **A_base_noRAG:** The cost of air shipping is calculated based on the volume and weight of the shipment, as well as the destination. It is not confirmed how much air shipping will cost for your 20 solar panels, as the total weight and volume need to be calculated. Our team will confirm the final cost after we have details about the panels and can determine the shipping volume.
- **B_base_RAG:** AB Store arranges shipping from China to Tanzania. Air shipping costs USD 13 per kilogram for normal packages. The cost is calculated based on the actual weight of the shipment.

For your 20 solar panels, weighing 25 kg each, the total weight is 500 kg. The AB Store team will confirm the final amount based on this weight, but the estimated cost for air shipping would be calculated as 500 kg * USD 13/kg.



Please note that the estimated delivery time for air cargo is 3–5 days. Special or oversized packages may require a separate quotation.
- **C_finetuned_noRAG:** The estimated air shipping cost is $2.70 per kg. It's best to confirm the exact final amount with the AB Store team, as it depends on the volume and weight of your order.
- **D_finetuned_RAG:** The air shipping rate is USD 13 per kilogram for normal packages. Your shipment is 20 x 25 kg = 500 kg, so the cost will be USD 13 x 500 = USD 6500, but the team confirms the final total based on the actual weight and other details. The estimated delivery time is 3–5 days, and special or oversized packages may require a separate quotation.


## Successful examples (D)

### EN001 (benchmark, business)

**Customer:** What does AB Store China Agency do?

- **A_base_noRAG:** AB Store China Agency helps individuals, entrepreneurs, and businesses in Tanzania find products from Chinese suppliers, purchase them after costs are confirmed, and ship them to Tanzania.
- **B_base_RAG:** AB Store China Agency is a China-to-Tanzania product sourcing and import agency. We help individuals, entrepreneurs and businesses in Tanzania find products from suppliers in China, purchase them after the costs are confirmed, and arrange international shipping to Tanzania. We are a sourcing agency, not a general online retail marketplace.
- **C_finetuned_noRAG:** AB Store China Agency helps people in Tanzania find products from Chinese suppliers, buys them after costs are confirmed, and ships them to Tanzania.
- **D_finetuned_RAG:** AB Store China Agency helps people in Tanzania find and order products from China and arrange international shipping to Tanzania. We're a sourcing and import agency, not a retail store.

### EN002 (benchmark, business)

**Customer:** Is AB Store an online retail marketplace?

- **A_base_noRAG:** This information is not confirmed. The AB Store team will need to confirm this.
- **B_base_RAG:** No, AB Store is a sourcing agency, not a general online retail marketplace.
- **C_finetuned_noRAG:** AB Store is an import agency, not a marketplace. We help find products from Chinese suppliers, so you're sourcing through us, not buying from a list. Are you looking for a specific type of product?
- **D_finetuned_RAG:** No, AB Store is a sourcing agency, not a general online retail marketplace.

### EN003 (benchmark, business)

**Customer:** Which product categories can AB Store help me source?

- **A_base_noRAG:** This information is not confirmed. The AB Store team will need to confirm which product categories we can source for you.
- **B_base_RAG:** AB Store can help source the following product categories: clothing, shoes and fashion items; electronics and smart devices; kitchen utensils; home and office equipment; watches and accessories; and other products available from Chinese suppliers.

Availability of each product must be confirmed.
- **C_finetuned_noRAG:** AB Store's website lists product categories like clothing, electronics, home goods, toys, and beauty products, but I don't have a full list. Can you tell me what kind of product you're looking for?
- **D_finetuned_RAG:** AB Store can help source clothing, shoes and fashion items, electronics and smart devices, kitchen utensils, home and office equipment, watches and accessories, and other products available from Chinese suppliers. Availability of the specific product you want must be confirmed.

### EN004 (benchmark, ordering)

**Customer:** Can I send an Alibaba link to order a product?

- **A_base_noRAG:** This is not confirmed. The AB Store team will need to confirm if sending an Alibaba link is possible. Could you please provide the link so we can assess it?
- **B_base_RAG:** Yes, you can send an Alibaba product link. AB Store accepts product links from Alibaba, 1688, and other Chinese supplier platforms. We help customers with the sourcing and purchasing process after confirming the product details and applicable costs.
- **C_finetuned_noRAG:** Yes, you can send an Alibaba link so the AB Store team can see the product and confirm the price and cost with you.
- **D_finetuned_RAG:** Yes, you can send an Alibaba product link, or a link from another Chinese supplier platform like 1688. Along with the link, please share any details about the quantity you need, so the AB Store team can confirm the costs.

### EN005 (benchmark, ordering)

**Customer:** Can I send a photograph instead of a product link?

- **A_base_noRAG:** The information regarding whether you can send a photograph instead of a product link is not confirmed. The AB Store team will need to confirm this.
- **B_base_RAG:** Yes, you can send a product photograph. You can share: product photographs or screenshots, product names, descriptions or specifications. AB Store helps customers with the sourcing and purchasing process.
- **C_finetuned_noRAG:** The confirmed procedure is to use a link to the product on a Chinese site, if possible. It's easier for the AB Store team to find the right item, and avoid mistakes. If a photo is necessary, please share it and include clear information, such as quantity, sizes, and any specific features you want.
- **D_finetuned_RAG:** Yes, you can! Photographs or screenshots are fine. You can also send a product name or description. What kind of product is it?

### EN006 (benchmark, ordering)

**Customer:** Does AB Store help customers purchase products from China?

**Flags:** missing facts ['applicable costs']

- **A_base_noRAG:** The information is not confirmed. The AB Store team must confirm this.
- **B_base_RAG:** AB Store assists customers with purchasing products from China after the product details and applicable costs have been confirmed.
- **C_finetuned_noRAG:** Yes, AB Store assists customers in Tanzania to source and purchase products from Chinese suppliers. The process involves finding products, confirming costs, and shipping them to Tanzania.
- **D_finetuned_RAG:** Yes, AB Store assists customers with purchasing products from China after the product details and costs have been confirmed. The AB Store team must confirm everything before any purchase is made.

### EN007 (benchmark, shipping)

**Customer:** How much does normal air shipping cost per kilogram?

- **A_base_noRAG:** This information is not confirmed. The cost of air shipping per kilogram is not specified. The AB Store team will need to confirm this for you.
- **B_base_RAG:** The air shipping rate is USD 13 per kilogram for normal packages. The cost is calculated based on the actual weight of the shipment. Please note that special or oversized packages may require a separate quotation.
- **C_finetuned_noRAG:** Shipping costs and times aren't confirmed here, so I can't give a rate for air shipping. Please ask the AB Store team for the current cost per kilogram.
- **D_finetuned_RAG:** Normal air shipping is USD 13 per kilogram, based on the actual weight of your package. Special or oversized packages may require a separate quote, so please ask the AB Store team for a quotation if this applies to you.

### EN008 (benchmark, shipping)

**Customer:** How long does air shipping take?

- **A_base_noRAG:** The time for air shipping is not confirmed. The AB Store team will need to confirm this for you.
- **B_base_RAG:** The estimated delivery time for air shipping is 3–5 days. Please note that this is an estimate and not a guarantee.
- **C_finetuned_noRAG:** The estimated air shipping time to Tanzania is 7–14 days, but I don't have confirmed times for current orders, so please ask the AB Store team for the latest estimate when you're ready to ship.
- **D_finetuned_RAG:** The estimated delivery time for air shipping is 3–5 days. Keep in mind that this is an estimate, and actual delivery may vary.

### EN009 (benchmark, shipping)

**Customer:** How is air cargo calculated?

- **A_base_noRAG:** The cost of air cargo is not confirmed. Our team will need to confirm the specifics based on the product's weight, dimensions, and the final destination in Tanzania. We calculate it based on volumetric weight and rates provided by our shipping partners.
- **B_base_RAG:** Air cargo is calculated based on the actual weight of the package at a rate of USD 13 per kilogram for normal packages. Special or oversized packages may require a separate quotation.
- **C_finetuned_noRAG:** The information I have doesn't explain how air cargo is calculated. Please ask the AB Store team for the current rate per kilogram.
- **D_finetuned_RAG:** The rate is USD 13 per kilogram for normal packages, using the actual weight of the shipment. Remember, special or oversized packages might need a separate quotation. Do you know the approximate weight of the items you're planning to ship?

### EN010 (benchmark, shipping)

**Customer:** What is the sea shipping rate per CBM?

- **A_base_noRAG:** The sea shipping rate per CBM is not confirmed. Our team will need to confirm this for you.
- **B_base_RAG:** The sea shipping rate is USD 490 per CBM. Please note that customs and clearance fees are included in this rate. Customers collect their goods from a designated AB Store collection point in Tanzania. Personal-address delivery is not included in the standard sea shipping rate.
- **C_finetuned_noRAG:** The information I have on shipping rates isn't specific for sea shipping. Please ask the AB Store team for a current sea shipping quote for your volume.
- **D_finetuned_RAG:** The sea shipping rate is USD 490 per CBM, and customs and clearance are included in the rate.

### EN011 (benchmark, shipping)

**Customer:** How long does sea shipping take?

- **A_base_noRAG:** The sea shipping timeframe is not confirmed. The AB Store team will need to confirm this for you.
- **B_base_RAG:** The estimated delivery time for sea shipping is 35–40 days. Please note that this is an estimate and not a guarantee.



To confirm the final shipping cost, the team will need to assess the volume of your goods in cubic meters (CBM). The rate is USD 490 per CBM.
- **C_finetuned_noRAG:** Sea shipping from China to Tanzania usually takes around 30-45 days. Please note, this is an estimate and not a guarantee. The AB Store team will confirm the current estimated transit time for your order.
- **D_finetuned_RAG:** Estimated delivery time for sea shipping is 35–40 days. Please note that this is an estimate, not a guarantee.

### EN012 (benchmark, shipping)

**Customer:** Are customs and clearance included in sea shipping?

- **A_base_noRAG:** This information is not confirmed. The AB Store team will need to confirm whether customs and clearance are included in sea shipping.
- **B_base_RAG:** Yes, customs and clearance are included in the sea shipping rate. The rate is USD 490 per CBM, and the estimated delivery time is 35–40 days. Customers collect their products from a designated AB Store collection point in Tanzania.

Please note that home delivery is not included in the standard sea shipping rate.
- **C_finetuned_noRAG:** Customs and clearance aren't automatically included in sea shipping. The agency fees schedule mentions that clearance charges are paid by the importer in Tanzania, so I don't have a confirmed rate. Please ask the AB Store team to clarify the costs before you buy.
- **D_finetuned_RAG:** Yes, customs and clearance are included in the sea shipping rate of USD 490 per CBM. Please note that this is an estimate of 35–40 days, and collection is at a designated AB Store collection point in Tanzania. For other shipping arrangements, please confirm with the AB Store team.

