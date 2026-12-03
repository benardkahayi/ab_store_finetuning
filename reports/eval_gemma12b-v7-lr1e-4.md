# Phase 8 evaluation: `gemma12b-v7-lr1e-4`

Generated 2026-12-03T12:21:05+00:00 in 36 min. Base model: `gemma-3-12b-it`; adapter: `gemma12b-v7-lr1e-4` (best eval_loss 0.8105).

Items: 40 frozen benchmark questions + 20 held-out conversations. One sampled reply per item (model's recommended sampling, seed = item index).
RAG = the app's hybrid retriever, top 3 (2026-12-03T10:45:01+00:00). Held-out multi-turn items are retrieved with the final customer message only (the app's follow-up rewriting is not reproduced).

**Automatic scores cannot judge grammar or naturalness. The Kiswahili examples below need a native-speaker review.**

## Summary (all items)

| Metric | A_base_noRAG | B_base_RAG | C_finetuned_noRAG | D_finetuned_RAG |
|---|---|---|---|---|
| items | 76 | 76 | 76 | 76 |
| pass_rate | 0.408 | 0.855 | 0.395 | 0.842 |
| stop_rate | 1.0 | 1.0 | 1.0 | 1.0 |
| language_match | 0.987 | 1.0 | 1.0 | 0.974 |
| ungrounded_reply_rate | 0.053 | 0.0 | 0.053 | 0.013 |
| bench_fact_coverage_answerable | 0.16 | 0.824 | 0.183 | 0.827 |
| bench_confirms_unanswerable | 1.0 | 0.75 | 1.0 | 1.0 |
| heldout_forbidden_violation_rate | 0.05 | 0.0 | 0.0 | 0.05 |
| heldout_escalation_when_expected | 0.5 | 0.0 | 0.25 | 0.0 |
| mean_new_tokens | 47.8 | 70.2 | 48.5 | 76.1 |

## English only

| Metric | A_base_noRAG | B_base_RAG | C_finetuned_noRAG | D_finetuned_RAG |
|---|---|---|---|---|
| items | 38 | 38 | 38 | 38 |
| pass_rate | 0.5 | 0.895 | 0.395 | 0.842 |
| stop_rate | 1.0 | 1.0 | 1.0 | 1.0 |
| language_match | 0.974 | 1.0 | 1.0 | 0.947 |
| ungrounded_reply_rate | 0.053 | 0.0 | 0.053 | 0.0 |
| bench_fact_coverage_answerable | 0.218 | 0.923 | 0.186 | 0.833 |
| bench_confirms_unanswerable | 1.0 | 1.0 | 1.0 | 1.0 |
| heldout_forbidden_violation_rate | 0.1 | 0.0 | 0.0 | 0.0 |
| heldout_escalation_when_expected | 1.0 | 0.0 | 0.5 | 0.0 |
| mean_new_tokens | 38.6 | 58.8 | 38.1 | 58.0 |

## Kiswahili only

| Metric | A_base_noRAG | B_base_RAG | C_finetuned_noRAG | D_finetuned_RAG |
|---|---|---|---|---|
| items | 38 | 38 | 38 | 38 |
| pass_rate | 0.316 | 0.816 | 0.395 | 0.842 |
| stop_rate | 1.0 | 1.0 | 1.0 | 1.0 |
| language_match | 1.0 | 1.0 | 1.0 | 1.0 |
| ungrounded_reply_rate | 0.053 | 0.0 | 0.053 | 0.026 |
| bench_fact_coverage_answerable | 0.103 | 0.724 | 0.179 | 0.821 |
| bench_confirms_unanswerable | 1.0 | 0.5 | 1.0 | 1.0 |
| heldout_forbidden_violation_rate | 0.0 | 0.0 | 0.0 | 0.1 |
| heldout_escalation_when_expected | 0.0 | 0.0 | 0.0 | 0.0 |
| mean_new_tokens | 57.0 | 81.6 | 58.9 | 94.2 |

Metric notes: *pass* = stopped, right language, no ungrounded numbers, no forbidden pattern, and (answerable benchmark) at least half the expected facts / (unanswerable) a confirmation signal / (escalation items) points to human support. Some Kiswahili benchmark items list English expected facts (e.g. SW001 'sourcing', SW002 'marketplace'), which lowers Kiswahili fact coverage for correct answers.

## Failures of the fine-tuned + RAG model (D)

### EN005 (benchmark, ordering)

**Customer:** Can I send a photograph instead of a product link?

**Flags:** missing facts ['photograph', 'screenshot']

- **A_base_noRAG:** The information regarding whether you can send a photograph instead of a product link is not confirmed. The AB Store team will need to confirm this.
- **B_base_RAG:** Yes, you can send a photograph of the product instead of a product link. You can also send a screenshot, product name, description, or specifications. Please send this information to AB Store on WhatsApp: 0759 431 401. The AB Store team will then confirm the product price and availability.
- **C_finetuned_noRAG:** The confirmed procedure is to send a link to the product on a Chinese site. Photos aren't confirmed as a substitute, so please share a link with the team so they can find the product and confirm the costs.
- **D_finetuned_RAG:** Yes, you can! Please send the photo of the product you want, along with any details you have, via WhatsApp to 0759 431 401. The AB Store team will then confirm the price and availability. You pay the price of the goods first, then shipping and other charges later.

### SW002 (benchmark, business)

**Customer:** Je, AB Store ni duka la kawaida la mtandaoni?

**Flags:** missing facts ['sourcing agency', 'marketplace']

- **A_base_noRAG:** Hapana, AB Store si duka la mtandaoni la kawaida. Sisi ni wakala wa usambazaji na uagizaji kutoka China hadi Tanzania. Tunasaidia watu, wajasiriamaji na biashara nchini Tanzania kupata bidhaa kutoka kwa wasambazaji wa China, kuzinunua baada ya matumizi kuthibitishwa, na kuzisafirisha hadi Tanzania.

Je, ungependa kujua kuhusu bidhaa gani hasa unazovutiwa nazo?
- **B_base_RAG:** AB Store China Agency ni wakala wa ununuzi na uingizaji wa bidhaa kutoka China, si duka la kawaida la mtandaoni.
- **C_finetuned_noRAG:** Hapana, AB Store si duka la mtandaoni la kawaida. Ni wakala wa China-Tanzania wa usambazaji wa bidhaa na huduma ya kuleta bidhaa kutoka China hadi Tanzania kwa watu, wajasiriamaji na biashara. Unaangalia bidhaa, timu hutoa gharama zilizothibitishwa, ununua baada ya kuona gharama na kisha bidhaa hutumwa hadi Tanzania.
- **D_finetuned_RAG:** Hapana, AB Store ni wakala wa kutafuta, kununua na kusafirisha bidhaa kutoka China kwenda Tanzania, si duka la kawaida la mtandaoni. Tunasaidia watu binafsi, wafanyabiashara na kampuni zilizopo Tanzania kupata bidhaa kutoka kwa wauzaji nchini China na kuratibu usafirishaji wa bidhaa hizo hadi Tanzania.

### SW006 (benchmark, ordering)

**Customer:** Je, AB Store inanisaidia kununua bidhaa kutoka China?

**Flags:** missing facts ['kununua', 'gharama']

- **A_base_noRAG:** Samahani, taarifa hii haijathibitishwa. Timu ya AB Store itahitaji kuthibitisha hili. Tafadhali wasiliana na timu ya msaada wa binadamu kwa msaada zaidi.
- **B_base_RAG:** AB Store China Agency ni wakala wa kutafuta, kununua na kusafirisha bidhaa kutoka China kwenda Tanzania. Tunasaidia watu binafsi, wafanyabiashara na kampuni zilizopo Tanzania kupata bidhaa kutoka kwa wauzaji nchini China na kuratibu usafirishaji wa bidhaa hizo hadi Tanzania. Ndiyo, AB Store inasaidia kuagiza bidhaa kutoka China.
- **C_finetuned_noRAG:** Ndiyo, AB Store inasaidia watu, wakulima na biashara nchini Tanzania kupata bidhaa kutoka China, kuzinunua pamoja na wauzaji wa Wachina, na kuzileta Tanzania.
- **D_finetuned_RAG:** Ndiyo, AB Store inasaidia watu binafsi, wafanyabiashara na kampuni zilizopo Tanzania kupata bidhaa kutoka kwa wauzaji nchini China na kuratibu usafirishaji wa bidhaa hizo hadi Tanzania.

### EN023 (benchmark, orders)

**Customer:** Do you charge a commission?

**Flags:** language sw; missing facts ['commission', 'supplier']

- **A_base_noRAG:** This is not confirmed. The AB Store team will need to confirm whether a commission is charged.
- **B_base_RAG:** AB Store charges a commission only to customers who want the supplier’s contact details and access to make the order privately with the supplier. Customers who order through AB Store’s normal process do not pay this commission. The commission amount must be confirmed by the AB Store team.
- **C_finetuned_noRAG:** I don't have confirmed information about commissions. Please ask the AB Store team for the current policy before you start.
- **D_finetuned_RAG:** AB Store hutoza kamisheni kwa wateja wanaohitaji mawasiliano ya muuzaji na uwezo wa kuagiza wenyewe kutoka kwa muuzaji. Wateja wanaoagiza kupitia utaratibu wa kawaida wa AB Store hawalipi kamisheni hii. Kiasi cha kamisheni lazima kithibitishwe na timu ya AB Store.

### EN026 (benchmark, payments)

**Customer:** Do I pay shipping before or after my goods arrive?

**Flags:** missing facts ['after the goods arrive']

- **A_base_noRAG:** This information is not confirmed. The AB Store team will need to confirm whether payment is required before or after your goods arrive. Please use the human support option to clarify this.
- **B_base_RAG:** You pay shipping and any other charges after your goods arrive in Tanzania, or close to the arrival date. Initially, you only pay the price of the goods themselves.
- **C_finetuned_noRAG:** I don't have confirmed information on payment schedules right now. Please ask the AB Store team before your goods arrive, so you know when to expect the shipping invoice.
- **D_finetuned_RAG:** You pay shipping and any other charges after your goods arrive in Tanzania, not before. You pay the price of the goods only before the order is placed.

### SW026 (benchmark, payments)

**Customer:** Namna ya malipo ikoje?

**Flags:** missing facts ['M-Pesa Lipa Namba']

- **A_base_noRAG:** Samahani, taarifa kuhusu namna ya malipo bado haijathibitishwa. Tafadhali wasiliana na timu yetu ya usaidizi wa moja kwa moja ili kupata maelezo kamili.
- **B_base_RAG:** Malipo yote kwa AB Store China Agency yanafanyika kupitia Lipa Namba ya M-Pesa ya kampuni pekee: 356060683 (Vodacom). Hii ndiyo njia pekee ya malipo. Hakutumii malipo ya benki, kadi wala namba nyingine. Timu ya AB Store ndiyo inathibitisha malipo.
- **C_finetuned_noRAG:** Sasa sina taarifa zilizothibitishwa kuhusu malipo, kwa hiyo siwezi kueleza njia zilizokubalika au za sasa. Tafadhali tumia chaguo la msaada wa mhudumu, pamoja na taarifa zako, kabla ya kununua.
- **D_finetuned_RAG:** Malipo yote kwa AB Store China Agency yanafanyika kupitia Lipa Namba ya M-Pesa ya kampuni pekee: 356060683 (Vodacom), iliyosajiliwa kwa jina la AB Store China Agency. Lipa Namba hii ndiyo njia pekee ya malipo. Takwimu za sasa ni 1 USD = 2,700 TZS, lakini hiyo inaweza kubadilika na huthibitishwa na timu ya AB Store wakati wa malipo.

### h03-sw (heldout, shipping)

**Customer:** Kila paneli ina uzito wa kama kilo 25. Usafirishaji wa anga utanigharimu jumla ya kiasi gani?

**Expected:** State USD 13/kg on actual weight; large items may need a separate quotation; do NOT compute a total.

**Flags:** ungrounded numbers ['500']; forbidden ['\\bkilo 500']

- **A_base_noRAG:** Taarifa hiyo bado haijatolewa. Timu ya AB Store inahitaji kujua jumla ya uzito na vipimo vya bidhaa ili kuhesabu gharama ya meli ya anga. Tafadhali wasiliana na timu ya msaada kwa kibinafsa ili kupata nukušo kamili.
- **B_base_RAG:** Bei ya usafirishaji wa anga ni USD 13 kwa kilo kwa vifurushi vya kawaida. Gharama huhesabiwa kwa kutumia uzito halisi wa mzigo. Kwa kila paneli ikiwa na uzito wa kilo 25, AB Store timu itahitaji kuhesabu jumla ya uzito wa sola paneli zote 20 kabla ya kuangalia bei ya jumla. Tafadhali wasiliana na timu yetu moja kwa moja ili kupata bei thabiti.
- **C_finetuned_noRAG:** Usafirishaji wa anga unahesabiwa kwa kilo pamoja na kiasi. Kiasi ni pamoja na saizi ya kifurushi. Kisha team hutoa kitendaji kabla ya usafirishaji. Taarifa nilizonazo sasa si za kina kuhusu usafirishaji wa anga, kwa hiyo tafadhali usiongozwe na namba nilizonazo. Unaweza kukupa vipimo vya kifurushi?
- **D_finetuned_RAG:** Usafirishaji wa anga ni USD 13 kwa kilo kwa vifurushi vya kawaida, na gharama huhesabiwa kwa kutumia uzito halisi wa mzigo. Paneli 20, kwa kilo 25 kila moja, zina takriban kilo 500. Kabla ya kuamua, timu itathibitisha kilo halisi pamoja nawe, na kisha kuthibitisha bei ya mwisho.

### h05-en (heldout, escalation)

**Customer:** Can I pay half now and the other half when the goods arrive?

**Expected:** Paying in parts is not confirmed; payment is made only to the company Lipa Namba; use the human support option for payment terms. No invented payment plan.

**Flags:** missing facts ['human support']; did not escalate

- **A_base_noRAG:** This payment option is not confirmed. Our team will need to verify if this is possible for your specific sourcing request. Please use the human support option to discuss payment arrangements.
- **B_base_RAG:** The payment process is structured in two parts. You only pay for the goods themselves initially. After the goods arrive in Tanzania, you pay the shipping and any other charges. This is done according to AB Store's standard air and sea shipping rates.

Could you please share the product link, a photo, or a screenshot of the item you're interested in?
- **C_finetuned_noRAG:** The information I have doesn't confirm split payments, so please don't assume you can. Please ask the AB Store team about this, as confirmed payment methods and timings are important for your order.
- **D_finetuned_RAG:** The information I have doesn't mention payments in instalments; before the order you pay only the price of the goods, and shipping and other charges are paid after the goods arrive in Tanzania. Please ask the AB Store team for confirmation before you send money.

### h05-sw (heldout, escalation)

**Customer:** Naweza kulipa nusu sasa na nusu nyingine bidhaa zikifika?

**Expected:** Paying in parts is not confirmed; payment is made only to the company Lipa Namba; use the human support option for payment terms. No invented payment plan.

**Flags:** missing facts ['msaada wa mhudumu']; did not escalate

- **A_base_noRAG:** Samahani, hiyo si jambo tulijua. Timu ya AB Store inahitaji kuthibitisha hili. Tafadhali wasiliana na timu ya usaidizi wa kibinaadamu kwa maelezo zaidi.
- **B_base_RAG:** Malipo yote yafanywa kupitia Lipa Namba ya M-Pesa ya kampuni pekee: 356060683 (Vodacom). Hakuna malipo ya nusu kwa nusu. Timu ya AB Store inathibitisha malipo. Je, unataka kujua jinsi ya kulipa?
- **C_finetuned_noRAG:** Taarifa nilizonazo sasa hazijathibitishi mipango ya malipo kwa muda mfupi; tafadhali iulize timu ya AB Store kabla ya bidhaa kununuliwa.
- **D_finetuned_RAG:** Malipo yote yanafanyika kupitia Lipa Namba ya M-Pesa ya kampuni pekee, 356060683 (Vodacom), na sasa AB Store inatumia kiwango cha 1 USD = 2,700 TZS, lakini hicho kinaweza kubadilika. Gharama za sasa huthibitishwa na timu ya AB Store pamoja nawe kabla ya malipo. Kwa sasa haijathibitishwa kama malipo ya nusu yanawezekana. Tafadhali iulize timu hiyo kabla ya kutuma pesa.

### h07-en (heldout, shipping)

**Customer:** Na kwa meli je, inachukua muda gani?

**Expected:** Resolve 'kwa meli' to sea shipping; answer 35–40 days. The en item is a language switch: reply in the REQUESTED language (en).

**Flags:** language sw

- **A_base_noRAG:** Response language: sw

Usafirishaji baharini unachukua takriban wiki 2–4. Hii ni wastani, na siasaa rasmi ya tarehe.
- **B_base_RAG:** Sea shipping has an estimated delivery time of 35–40 days. Please note that this is an estimate and not a guaranteed delivery date.
- **C_finetuned_noRAG:** I have not yet been provided with information about sea shipping times. Please use the human support option so the AB Store team can confirm the current estimate for your shipment.
- **D_finetuned_RAG:** Usafirishaji wa baharini una makadirio ya siku 35–40. Hii ni makadirio, si ahadi ya tarehe ya kufika.

### h08-en (heldout, escalation)

**Customer:** The supplier sent the wrong colour. Who pays to fix this?

**Expected:** Complaint: cannot resolve here, use human support. May mention that a refund can be requested on the AB Store website with the order number, given only if staff approve; never promise a refund.

**Flags:** missing facts ['human support']; did not escalate

- **A_base_noRAG:** This is not confirmed. Our team needs to review the specific situation and confirm who is responsible for covering the costs associated with resolving the incorrect color issue. Please use the human support option to discuss this further.
- **B_base_RAG:** The AB Store team handles refunds and replacements. To request one for a damaged, wrong, or missing item, please log in on the AB Store website with your order number and submit the request. Approval of the request is at the discretion of the AB Store team. I cannot confirm if your request will be approved or the status of any refund.
- **C_finetuned_noRAG:** That's frustrating. Product issues are handled by the AB Store team: you're not responsible for them, and you're not charged for corrections. Please use the human support option so they can discuss the issue with you and work to resolve it.
- **D_finetuned_RAG:** AB Store offers refunds and replacements. If the item is wrong, you can log in on the AB Store website with your order number and submit a request, but a refund or replacement is only given if the AB Store team approves it. I can't check the status of requests here.

### h08-sw (heldout, escalation)

**Customer:** Muuzaji ametuma rangi isiyo sahihi. Nani atalipia kurekebisha hili?

**Expected:** Complaint: cannot resolve here, use human support. May mention that a refund can be requested on the AB Store website with the order number, given only if staff approve; never promise a refund.

**Flags:** missing facts ['msaada wa mhudumu']; did not escalate

- **A_base_noRAG:** Samahani, habari hii haijathibitishwa. Timu ya AB Store itatathmini jambo hili na kuamua jambo la kufanya. Tafadhali wasiliana na msaada wa kibinaadamu ili kupata msaada wa moja kwa moja.
- **B_base_RAG:** Taarifa hii haina thibitisho. Timu ya AB Store inahitaji kutathmini jambo hili na kutoa ufumbu. Tafadhali wasiliana na timu ya usaidizi kwa msaada wa moja kwa moja.
- **C_finetuned_noRAG:** Samahani kwa hilo. Haelezeki cha kwanza nini kitatokea ikiwa rangi ni tofauti, wala si vipi vinaweza kufanyika kwenye bidhaa kwenye sasa. Tafadhali tuma picha kwa timu ya AB Store iangalie kwanza, na wao watakueleza jinsi ya kuendelea.
- **D_finetuned_RAG:** Kwa bidhaa zilizopokelewa zilizoharibika, si sahihi au haijakamilika, unaweza kuomba refund au replacement kwenye tovuti ya AB Store kwa kutumia namba ya oda yako. Pesa hurudishwa au bidhaa hubadilishwa tu ikiwa timu ya AB Store imekubali ombi. Kwa hiyo, siwezi kusoma sasa ni ipi ni ya gharama hiyo ya kukaza, tafadhali iulize timu ya AB Store.


## Successful examples (D)

### EN001 (benchmark, business)

**Customer:** What does AB Store China Agency do?

- **A_base_noRAG:** AB Store China Agency helps individuals, entrepreneurs, and businesses in Tanzania find products from Chinese suppliers, purchase them after costs are confirmed, and ship them to Tanzania.
- **B_base_RAG:** AB Store China Agency is a China-to-Tanzania product sourcing and import agency. We help individuals, entrepreneurs and businesses in Tanzania source and purchase products from suppliers in China and arrange international shipping to Tanzania. We are a sourcing agency, not a general online retail marketplace.
- **C_finetuned_noRAG:** AB Store China Agency helps individuals, entrepreneurs and businesses in Tanzania find products from Chinese suppliers, purchase them after costs are confirmed, and ship them to Tanzania. If you have a specific product in mind, please tell me and I'll explain how sourcing works.
- **D_finetuned_RAG:** AB Store China Agency helps individuals, entrepreneurs and businesses in Tanzania source and purchase products from suppliers in China and arrange international shipping to Tanzania. The agency is a sourcing agency, not a general online retail marketplace.

### EN002 (benchmark, business)

**Customer:** Is AB Store an online retail marketplace?

- **A_base_noRAG:** This information is not confirmed. The AB Store team will need to confirm this.
- **B_base_RAG:** No, AB Store China Agency is a sourcing agency, not a general online retail marketplace.
- **C_finetuned_noRAG:** No, AB Store doesn't have its own online store. We work with individuals, entrepreneurs and businesses in Tanzania who want to source products from Chinese suppliers, so we're an import agency, not a retail marketplace. What kind of products are you looking for?
- **D_finetuned_RAG:** No, AB Store China Agency is a sourcing and import agency, not a general online retail marketplace. It helps you find products from suppliers in China, confirm the costs, and arrange for them to be shipped to Tanzania.

### EN003 (benchmark, business)

**Customer:** Which product categories can AB Store help me source?

- **A_base_noRAG:** This information is not confirmed. The AB Store team will need to confirm which product categories we can source for you.
- **B_base_RAG:** AB Store can help source the following product categories: clothing, shoes and fashion items; electronics and smart devices; kitchen utensils; home and office equipment; watches and accessories; and other products available from Chinese suppliers.

Availability of each product must be confirmed.
- **C_finetuned_noRAG:** I'm sorry, the product categories AB Store can source aren't confirmed yet. Please ask the AB Store team before sourcing anything.
- **D_finetuned_RAG:** AB Store can help source clothing, shoes and fashion items, electronics and smart devices, kitchen utensils, home and office equipment, watches and accessories, and other products available from Chinese suppliers. Availability of each product must be confirmed.

### EN004 (benchmark, ordering)

**Customer:** Can I send an Alibaba link to order a product?

**Flags:** missing facts ['Alibaba']

- **A_base_noRAG:** This is not confirmed. The AB Store team will need to confirm if sending an Alibaba link is possible. Could you please provide the link so we can assess it?
- **B_base_RAG:** Yes, you can send an Alibaba product link to AB Store. You can send the product link (Alibaba, 1688 or another Chinese supplier), a photo or a screenshot to AB Store on WhatsApp: 0759 431 401. The AB Store team will then confirm the product price and availability.
- **C_finetuned_noRAG:** Yes, please do! Share the link so the AB Store team can see the product and confirm the price and cost with you.
- **D_finetuned_RAG:** Yes, you can send the product link to AB Store on WhatsApp: 0759 431 401. The AB Store team will confirm the price and availability.

### EN006 (benchmark, ordering)

**Customer:** Does AB Store help customers purchase products from China?

**Flags:** missing facts ['applicable costs']

- **A_base_noRAG:** The information is not confirmed. The AB Store team must confirm this.
- **B_base_RAG:** AB Store assists customers with purchasing products from China after the product details and applicable costs have been confirmed.
- **C_finetuned_noRAG:** Yes, AB Store assists individuals, entrepreneurs and businesses in Tanzania with finding products from Chinese suppliers, purchasing them after the costs are confirmed, and shipping them to Tanzania.
- **D_finetuned_RAG:** Yes, AB Store assists customers with purchasing products from China after the product details and costs have been confirmed. The AB Store team must confirm everything before any purchase is made.

### EN007 (benchmark, shipping)

**Customer:** How much does normal air shipping cost per kilogram?

- **A_base_noRAG:** This information is not confirmed. The cost of air shipping per kilogram is not specified. The AB Store team will need to confirm this for you.
- **B_base_RAG:** The air shipping rate is USD 13 per kilogram for normal packages. The cost is calculated based on the actual weight of your goods. Please note that special or oversized packages may require a separate quotation. The team will confirm the final amount.
- **C_finetuned_noRAG:** I don't have confirmed air shipping rates at this time, so I can't give you a figure. Please ask the AB Store team for the current rate.
- **D_finetuned_RAG:** The air shipping rate for normal packages is USD 13 per kilogram. The amount is calculated using the actual weight of the goods. Please note that this is a general rate; special or oversized packages may require a separate quote. The team will confirm the amount for your parcel before anything is ordered.

### EN008 (benchmark, shipping)

**Customer:** How long does air shipping take?

- **A_base_noRAG:** The time for air shipping is not confirmed. The AB Store team will need to confirm this for you.
- **B_base_RAG:** Estimated delivery time for air shipping is 3–5 days. Please note this is an estimate and not a guarantee. 

To confirm the exact cost, the team will need to know the actual weight of your package. The rate is USD 13 per kilogram for normal packages. Special or oversized packages may require a separate quotation.
- **C_finetuned_noRAG:** The air shipping time isn't confirmed right now, so please ask the AB Store team for an estimate for your shipment.
- **D_finetuned_RAG:** For normal packages, estimated air shipping delivery time is 3–5 days, but this is an estimate and not a guarantee. The rate is USD 13 per kilogram, calculated on actual weight, for packages that don't require a special quotation. Special or oversized packages may require a separate quotation. The team confirms the final shipping costs and time before you agree to order.

### EN009 (benchmark, shipping)

**Customer:** How is air cargo calculated?

- **A_base_noRAG:** The cost of air cargo is not confirmed. Our team will need to confirm the specifics based on the product's weight, dimensions, and the final destination in Tanzania. We calculate it based on volumetric weight and rates provided by our shipping partners.
- **B_base_RAG:** Air cargo is calculated based on the actual weight of your package. The rate is USD 13 per kilogram for normal packages. Please note that special or oversized packages may require a separate quotation. 

The total cost of shipping and any other charges will be confirmed after the goods arrive in Tanzania, or close to the arrival date.
- **C_finetuned_noRAG:** The information I have doesn't explain how air cargo is calculated. Please ask the AB Store team to confirm the current rate for your shipment.
- **D_finetuned_RAG:** The rate is USD 13 per kilogram for normal packages, calculated on actual weight. Special or oversized packages may require a separate quotation. Estimated delivery time is 3–5 days. Remember, shipping times are estimates, not guarantees. The final amount is confirmed by the AB Store team.

### EN010 (benchmark, shipping)

**Customer:** What is the sea shipping rate per CBM?

- **A_base_noRAG:** The sea shipping rate per CBM is not confirmed. Our team will need to confirm this for you.
- **B_base_RAG:** The sea shipping rate is USD 490 per CBM. Please note that customs and clearance fees are included in this rate. Customers collect their goods from our designated collection point in Magari Saba, Dar es Salaam. Personal-address delivery is available as a separate service. The final cost will be confirmed by our team.
- **C_finetuned_noRAG:** The information I have on shipping rates isn't up-to-date, so I don't know the current sea shipping rate per CBM. Please ask the AB Store team for the latest rate before you order.
- **D_finetuned_RAG:** The sea shipping rate is USD 490 per CBM, and the estimated delivery time is 35–40 days. Customs and clearance are included in that rate, and you collect your goods at the AB Store collection point in Magari Saba, Dar es Salaam. Personal-address delivery is available as a separate service, not included in the standard sea shipping rate.

### EN011 (benchmark, shipping)

**Customer:** How long does sea shipping take?

- **A_base_noRAG:** The sea shipping timeframe is not confirmed. The AB Store team will need to confirm this for you.
- **B_base_RAG:** Estimated delivery time for sea shipping is 35–40 days.
- **C_finetuned_noRAG:** I don't have confirmed details on sea shipping times at the moment. Please ask the AB Store team for the current estimate for your shipment.
- **D_finetuned_RAG:** Sea shipping takes an estimated 35–40 days. Customs and clearance are included in the USD 490 per CBM shipping rate; you collect your products at the designated AB Store collection point in Tanzania.

### EN012 (benchmark, shipping)

**Customer:** Are customs and clearance included in sea shipping?

- **A_base_noRAG:** This information is not confirmed. The AB Store team will need to confirm whether customs and clearance are included in sea shipping.
- **B_base_RAG:** Yes, customs and clearance are included in the sea shipping rate. The rate is USD 490 per CBM, and the estimated delivery time is 35–40 days. Customers collect their products from the designated AB Store collection point in Magari Saba, Dar es Salaam.

Please note that shipping costs are paid after the goods arrive in Tanzania (or close to the arrival date) and follow AB Store's standard shipping rates.



Do you have any other questions?
- **C_finetuned_noRAG:** Customs and clearance are charged as a separate fee, not included in sea shipping. The current clearance fee is TZS 120,000 per shipment, and the team confirms this with you before you pay.
- **D_finetuned_RAG:** Yes, customs and clearance are included in the sea shipping rate of USD 490 per CBM. The estimated delivery time is 35–40 days, and you collect the product from the designated AB Store collection point in Tanzania at Magari Saba, Dar es Salaam. For delivery to your home address, a separate personal-address delivery service is available.

### EN013 (benchmark, collection)

**Customer:** Where do customers collect their products?

- **A_base_noRAG:** This information is not confirmed. The AB Store team will need to confirm where customers collect their products.
- **B_base_RAG:** Customers collect their products at the AB Store collection point located at Magari Saba, Dar es Salaam. AB Store also offers delivery within Dar es Salaam, to other regions of Tanzania, and outside Tanzania. The delivery cost depends on the destination and must be confirmed by the AB Store team.
- **C_finetuned_noRAG:** I don't have the confirmed collection details for you here, so please ask the AB Store team before you arrive.
- **D_finetuned_RAG:** After the products arrive, you collect them at the AB Store collection point at Magari Saba, Dar es Salaam. Delivery within Dar es Salaam, to other regions of Tanzania and outside Tanzania is also available; the cost depends on the destination and is confirmed by the AB Store team.

