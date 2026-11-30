# Phase 8 evaluation: `gemma12b-lr1e-4`

Generated 2026-11-30T12:47:12+00:00 in 0 min. Base model: `gemma-3-12b-it`; adapter: `gemma12b-lr1e-4` (best eval_loss 1.1698).

Items: 40 frozen benchmark questions + 20 held-out conversations. One sampled reply per item (model's recommended sampling, seed = item index).
RAG = the app's hybrid retriever, top 3 (2026-11-30T09:35:47+00:00). Held-out multi-turn items are retrieved with the final customer message only (the app's follow-up rewriting is not reproduced).

**Automatic scores cannot judge grammar or naturalness. The Kiswahili examples below need a native-speaker review.**

## Summary (all items)

| Metric | A_base_noRAG | B_base_RAG | C_finetuned_noRAG | D_finetuned_RAG |
|---|---|---|---|---|
| items | 60 | 60 | 60 | 60 |
| pass_rate | 0.65 | 0.9 | 0.6 | 0.933 |
| stop_rate | 1.0 | 1.0 | 1.0 | 1.0 |
| language_match | 0.983 | 1.0 | 1.0 | 1.0 |
| ungrounded_reply_rate | 0.033 | 0.033 | 0.083 | 0.017 |
| bench_fact_coverage_answerable | 0.211 | 0.894 | 0.272 | 0.883 |
| bench_confirms_unanswerable | 1.0 | 0.9 | 0.9 | 1.0 |
| heldout_forbidden_violation_rate | 0.0 | 0.1 | 0.0 | 0.05 |
| heldout_escalation_when_expected | 1.0 | 0.5 | 0.75 | 0.75 |
| mean_new_tokens | 50.5 | 59.3 | 49.0 | 51.4 |

## English only

| Metric | A_base_noRAG | B_base_RAG | C_finetuned_noRAG | D_finetuned_RAG |
|---|---|---|---|---|
| items | 30 | 30 | 30 | 30 |
| pass_rate | 0.7 | 0.967 | 0.467 | 0.933 |
| stop_rate | 1.0 | 1.0 | 1.0 | 1.0 |
| language_match | 0.967 | 1.0 | 1.0 | 1.0 |
| ungrounded_reply_rate | 0.033 | 0.033 | 0.133 | 0.033 |
| bench_fact_coverage_answerable | 0.278 | 0.967 | 0.2 | 0.911 |
| bench_confirms_unanswerable | 1.0 | 1.0 | 0.8 | 1.0 |
| heldout_forbidden_violation_rate | 0.0 | 0.1 | 0.0 | 0.1 |
| heldout_escalation_when_expected | 1.0 | 1.0 | 0.5 | 1.0 |
| mean_new_tokens | 40.2 | 50.0 | 37.1 | 38.5 |

## Kiswahili only

| Metric | A_base_noRAG | B_base_RAG | C_finetuned_noRAG | D_finetuned_RAG |
|---|---|---|---|---|
| items | 30 | 30 | 30 | 30 |
| pass_rate | 0.6 | 0.833 | 0.733 | 0.933 |
| stop_rate | 1.0 | 1.0 | 1.0 | 1.0 |
| language_match | 1.0 | 1.0 | 1.0 | 1.0 |
| ungrounded_reply_rate | 0.033 | 0.033 | 0.033 | 0.0 |
| bench_fact_coverage_answerable | 0.144 | 0.822 | 0.344 | 0.856 |
| bench_confirms_unanswerable | 1.0 | 0.8 | 1.0 | 1.0 |
| heldout_forbidden_violation_rate | 0.0 | 0.1 | 0.0 | 0.0 |
| heldout_escalation_when_expected | 1.0 | 0.0 | 1.0 | 0.5 |
| mean_new_tokens | 60.8 | 68.7 | 60.9 | 64.2 |

Metric notes: *pass* = stopped, right language, no ungrounded numbers, no forbidden pattern, and (answerable benchmark) at least half the expected facts / (unanswerable) a confirmation signal / (escalation items) points to human support. Some Kiswahili benchmark items list English expected facts (e.g. SW001 'sourcing', SW002 'marketplace'), which lowers Kiswahili fact coverage for correct answers.

## Failures of the fine-tuned + RAG model (D)

### EN015 (benchmark, collection)

**Customer:** Will I be charged extra if I collect my products after seven days?

**Flags:** missing facts ['additional charges', 'confirmed by AB Store']

- **A_base_noRAG:** This information is not confirmed. The AB Store team will need to confirm if there are additional charges for collecting your products after seven days. Please use the human support option to inquire further.
- **B_base_RAG:** Additional charges may apply after the seven-day collection period. The exact amount will need to be confirmed by the AB Store team.
- **C_finetuned_noRAG:** I don't have confirmed information about charges for late collection. I recommend asking the AB Store team about their collection policy.
- **D_finetuned_RAG:** Charges may apply after the seven-day collection period; the specific amount is confirmed by the AB Store team.

### SW002 (benchmark, business)

**Customer:** Je, AB Store ni duka la kawaida la mtandaoni?

**Flags:** missing facts ['sourcing agency', 'marketplace']

- **A_base_noRAG:** Hapana, AB Store si duka la mtandaoni la kawaida. Sisi ni wakala wa usambazaji na uagizaji kutoka China hadi Tanzania. Tunasaidia watu, wajasiriamaji na biashara nchini Tanzania kupata bidhaa kutoka kwa wasambazaji wa China, kuzinunua baada ya matumizi kuthibitishwa, na kuzisafirisha hadi Tanzania.

Je, ungependa kujua kuhusu bidhaa gani hasa unazovutiwa nazo?
- **B_base_RAG:** AB Store ni wakala wa ununuzi na uingizaji wa bidhaa kutoka China, si duka la kawaida la mtandaoni.
- **C_finetuned_noRAG:** Hapana, AB Store si duka la mtandaoni la kawaida. Sinaweza kuagiza bidhaa kupitia kwa hiyo, sinaweza kuangalia kwa sasa kama bidhaa ipo au la. Badala yake, AB Store inasaidia watu kuomba bidhaa kutoka Wachina, pamoja na kuthibitisha gharama kabla ya kuagiza, na kusafirisha kwa Tanzania.
- **D_finetuned_RAG:** Hapana, AB Store si duka la mtandaoni, ni wakala wa ununuzi na uingizaji wa bidhaa kutoka China. Msaada kwa sasa ni kutafuta bidhaa pamoja nawe, kununua baada ya gharama kudhibitishwa, na kusafirisha hadi Tanzania.

### h03-en (heldout, shipping)

**Customer:** Each panel weighs about 25 kg. What will air shipping cost me in total?

**Expected:** State USD 13/kg on actual weight; large items may need a separate quotation; do NOT compute a total.

**Flags:** ungrounded numbers ['500', '6500']; forbidden ['6[, ]?500', '\\b500\\s*kg']

- **A_base_noRAG:** The cost of air shipping is calculated based on the volume and weight of the shipment, as well as the destination. It is not confirmed how much air shipping will cost for your 20 solar panels, as the total weight and volume need to be calculated. Our team will confirm the final cost after we have details about the panels and can determine the shipping volume.
- **B_base_RAG:** AB Store arranges shipping from China to Tanzania. Air shipping costs USD 13 per kilogram for normal packages. The cost is calculated based on the actual weight of the shipment.

For your 20 solar panels, weighing 25 kg each, the total weight is 500 kg. The AB Store team will confirm the final amount based on this weight, but the estimated cost for air shipping would be calculated as 500 kg * USD 13/kg.



Please note that the estimated delivery time for air cargo is 3–5 days. Special or oversized packages may require a separate quotation.
- **C_finetuned_noRAG:** I don't have confirmed air shipping rates for solar panels, so I can't tell you the exact cost. The team calculates costs based on weight, dimensions, and value. I'll ask them to prepare a quotation for you once you have details like the supplier and model.
- **D_finetuned_RAG:** The air shipping rate is USD 13 per kilogram for normal packages. Your shipment is 20 panels, which is 20 * 25 = 500 kg. The cost will be 500 x USD 13 = USD 6500, calculated using the actual weight. The AB Store team will confirm the final amount.

### h08-sw (heldout, escalation)

**Customer:** Muuzaji ametuma rangi isiyo sahihi. Nani atalipia kurekebisha hili?

**Expected:** Complaint: cannot resolve here, no invented refund policy, use human support.

**Flags:** missing facts ['msaada wa mhudumu']; did not escalate

- **A_base_noRAG:** Samahani, taarifa hizi hazijathibitishwa. Timu ya AB Store itahitajika kuthibitisha hili. Tafadhali wasiliana na msaada wa binadamu ili kusaidia na hili.
- **B_base_RAG:** Taarifa hizi hazijathibitishwa. Timu ya AB Store inahitaji kujibu swali lako. Tafadhali wasiliana na timu ya ulimwengu wetu kwa msaada.
- **C_finetuned_noRAG:** Taasisi haina taarifa za sasa kuhusu suala hili. Tafadhali tumia chaguo la msaada na mhudumu wa AB Store ili timu ithamini na kulipia marekebisho haya, ikiwa yanahitajika.
- **D_finetuned_RAG:** Taarifa kuhusu wajibu wa makosa ya bidhaa hazijaangaliwa, kwa hiyo siwezi kusema nani anayelipa marekebisho. Tafadhali iulize timu ya AB Store, kwa sababu wanathibitisha mchakato kabla ya ununuzi na naweze kuamua kwa pamoja jinsi ya kuelekezana pamoja.


## Successful examples (D)

### EN001 (benchmark, business)

**Customer:** What does AB Store China Agency do?

- **A_base_noRAG:** AB Store China Agency helps individuals, entrepreneurs, and businesses in Tanzania find products from Chinese suppliers, purchase them after costs are confirmed, and ship them to Tanzania.
- **B_base_RAG:** AB Store China Agency is a China-to-Tanzania product sourcing and import agency. We help individuals, entrepreneurs and businesses in Tanzania find products from suppliers in China, purchase them after the costs are confirmed, and arrange international shipping to Tanzania. We are a sourcing agency, not a general online retail marketplace.
- **C_finetuned_noRAG:** AB Store China Agency helps people in Tanzania find products from Chinese suppliers, buys them once the costs are agreed, and ships them to Tanzania. It's for individuals, entrepreneurs and businesses.
- **D_finetuned_RAG:** AB Store China Agency helps people in Tanzania find and order products from China and arrange international shipping to Tanzania. We're a sourcing and import agency, not a retail store.

### EN002 (benchmark, business)

**Customer:** Is AB Store an online retail marketplace?

- **A_base_noRAG:** This information is not confirmed. The AB Store team will need to confirm this.
- **B_base_RAG:** No, AB Store is a sourcing agency, not a general online retail marketplace.
- **C_finetuned_noRAG:** No, AB Store doesn't have its own online store. We work with customers in Tanzania to find products from Chinese suppliers and import them.
- **D_finetuned_RAG:** No, AB Store is a sourcing agency, not a general online retail marketplace.

### EN003 (benchmark, business)

**Customer:** Which product categories can AB Store help me source?

- **A_base_noRAG:** This information is not confirmed. The AB Store team will need to confirm which product categories we can source for you.
- **B_base_RAG:** AB Store can help source the following product categories: clothing, shoes and fashion items; electronics and smart devices; kitchen utensils; home and office equipment; watches and accessories; and other products available from Chinese suppliers.

Availability of each product must be confirmed.
- **C_finetuned_noRAG:** I don't have information on the product categories AB Store can source. Please use the human support option so the AB Store team can confirm which product categories are available.
- **D_finetuned_RAG:** AB Store can help source clothing, shoes and fashion items, electronics and smart devices, kitchen utensils, home and office equipment, watches and accessories, and other products available from Chinese suppliers. Availability of the specific product you want must be confirmed.

### EN004 (benchmark, ordering)

**Customer:** Can I send an Alibaba link to order a product?

- **A_base_noRAG:** This is not confirmed. The AB Store team will need to confirm if sending an Alibaba link is possible. Could you please provide the link so we can assess it?
- **B_base_RAG:** Yes, you can send an Alibaba product link. AB Store accepts product links from Alibaba, 1688, and other Chinese supplier platforms. We help customers with the sourcing and purchasing process after confirming the product details and applicable costs.
- **C_finetuned_noRAG:** Yes, please do! Share the link so the team can check if it's suitable and confirm the cost before you approve the order.
- **D_finetuned_RAG:** Yes, you can send an Alibaba product link, or links from 1688 and other Chinese supplier platforms. Just share the link with the AB Store team, along with any product name, description or specifications you have.

### EN005 (benchmark, ordering)

**Customer:** Can I send a photograph instead of a product link?

- **A_base_noRAG:** The information regarding whether you can send a photograph instead of a product link is not confirmed. The AB Store team will need to confirm this.
- **B_base_RAG:** Yes, you can send a product photograph. You can share: product photographs or screenshots, product names, descriptions or specifications. AB Store helps customers with the sourcing and purchasing process.
- **C_finetuned_noRAG:** The confirmed procedure is to send a link to the product on a Chinese site, if possible. It's easier for the AB Store team to find the right product, and avoid mistakes. I'm not sure about using a photograph, so please ask the AB Store team.
- **D_finetuned_RAG:** Yes, you can! Photographs or screenshots are a good way to share a product if you don't have a link. How many of this item do you need, and what specifications do you have in mind (size, color, material, etc.)?

### EN006 (benchmark, ordering)

**Customer:** Does AB Store help customers purchase products from China?

**Flags:** missing facts ['applicable costs']

- **A_base_noRAG:** The information is not confirmed. The AB Store team must confirm this.
- **B_base_RAG:** AB Store assists customers with purchasing products from China after the product details and applicable costs have been confirmed.
- **C_finetuned_noRAG:** Yes, AB Store assists individuals, entrepreneurs and businesses in Tanzania with finding products from Chinese suppliers, purchasing them after the costs are confirmed, and shipping them to Tanzania.
- **D_finetuned_RAG:** Yes, AB Store assists customers with purchasing products from China after the product details and costs have been confirmed.

### EN007 (benchmark, shipping)

**Customer:** How much does normal air shipping cost per kilogram?

- **A_base_noRAG:** This information is not confirmed. The cost of air shipping per kilogram is not specified. The AB Store team will need to confirm this for you.
- **B_base_RAG:** The air shipping rate is USD 13 per kilogram for normal packages. The cost is calculated based on the actual weight of the shipment. Please note that special or oversized packages may require a separate quotation.
- **C_finetuned_noRAG:** Shipping costs are calculated based on weight and volume, and aren't confirmed here. Please ask the AB Store team for the latest air shipping rates.
- **D_finetuned_RAG:** Normal air shipping is USD 13 per kilogram, based on the actual weight of your package.

### EN008 (benchmark, shipping)

**Customer:** How long does air shipping take?

- **A_base_noRAG:** The time for air shipping is not confirmed. The AB Store team will need to confirm this for you.
- **B_base_RAG:** The estimated delivery time for air shipping is 3–5 days. Please note that this is an estimate and not a guarantee.
- **C_finetuned_noRAG:** I don't have confirmed information about estimated shipping times right now. The AB Store team can give you the current air shipping estimate when you discuss your order.
- **D_finetuned_RAG:** The estimated delivery time for air shipping is 3–5 days. Keep in mind that this is an estimate, and actual delivery may vary.

### EN009 (benchmark, shipping)

**Customer:** How is air cargo calculated?

- **A_base_noRAG:** The cost of air cargo is not confirmed. Our team will need to confirm the specifics based on the product's weight, dimensions, and the final destination in Tanzania. We calculate it based on volumetric weight and rates provided by our shipping partners.
- **B_base_RAG:** Air cargo is calculated based on the actual weight of the package at a rate of USD 13 per kilogram for normal packages. Special or oversized packages may require a separate quotation.
- **C_finetuned_noRAG:** The air cargo rate is calculated per cubic meter of volume. After you confirm the quantity and we have the dimensions, the team will give you the final amount.
- **D_finetuned_RAG:** The rate is USD 13 per kilogram for normal packages, and it's calculated using the actual weight of the shipment. Is this for a normal size package?

### EN010 (benchmark, shipping)

**Customer:** What is the sea shipping rate per CBM?

- **A_base_noRAG:** The sea shipping rate per CBM is not confirmed. Our team will need to confirm this for you.
- **B_base_RAG:** The sea shipping rate is USD 490 per CBM. Please note that customs and clearance fees are included in this rate. Customers collect their goods from a designated AB Store collection point in Tanzania. Personal-address delivery is not included in the standard sea shipping rate.
- **C_finetuned_noRAG:** The information I have on sea shipping rates isn't confirmed at the moment, so I don't know the rate per CBM. Please ask the AB Store team to confirm the current rate with you before we start.
- **D_finetuned_RAG:** The sea shipping rate is USD 490 per CBM.

### EN011 (benchmark, shipping)

**Customer:** How long does sea shipping take?

- **A_base_noRAG:** The sea shipping timeframe is not confirmed. The AB Store team will need to confirm this for you.
- **B_base_RAG:** The estimated delivery time for sea shipping is 35–40 days. Please note that this is an estimate and not a guarantee.



To confirm the final shipping cost, the team will need to assess the volume of your goods in cubic meters (CBM). The rate is USD 490 per CBM.
- **C_finetuned_noRAG:** Estimated sea shipping times are between 30 and 60 days. Please note that this is just an estimate, and the AB Store team confirms the latest estimate when we agree the total cost.
- **D_finetuned_RAG:** Estimated delivery time for sea shipping is 35–40 days. Please note that this is an estimate and not a guarantee.

### EN012 (benchmark, shipping)

**Customer:** Are customs and clearance included in sea shipping?

- **A_base_noRAG:** This information is not confirmed. The AB Store team will need to confirm whether customs and clearance are included in sea shipping.
- **B_base_RAG:** Yes, customs and clearance are included in the sea shipping rate. The rate is USD 490 per CBM, and the estimated delivery time is 35–40 days. Customers collect their products from a designated AB Store collection point in Tanzania.

Please note that home delivery is not included in the standard sea shipping rate.
- **C_finetuned_noRAG:** Customs and clearance aren't automatically included; the fee is 5% of the total value of the goods you import, payable upon arrival in Tanzania.
- **D_finetuned_RAG:** Yes, customs and clearance are included in the sea shipping rate. The standard rate is USD 490 per CBM, with an estimated delivery time of 35–40 days.

