# Phase 8 evaluation: `gemma12b-v5-lr1e-4`

Generated 2026-12-01T10:26:16+00:00 in 9 min. Base model: `gemma-3-12b-it`; adapter: `gemma12b-v5-lr1e-4` (best eval_loss 0.8202).

Items: 40 frozen benchmark questions + 20 held-out conversations. One sampled reply per item (model's recommended sampling, seed = item index).
RAG = the app's hybrid retriever, top 3 (2026-12-01T09:10:04+00:00). Held-out multi-turn items are retrieved with the final customer message only (the app's follow-up rewriting is not reproduced).

**Automatic scores cannot judge grammar or naturalness. The Kiswahili examples below need a native-speaker review.**

## Summary (all items)

| Metric | D_finetuned_RAG |
|---|---|
| items | 60 |
| pass_rate | 0.9 |
| stop_rate | 1.0 |
| language_match | 1.0 |
| ungrounded_reply_rate | 0.0 |
| bench_fact_coverage_answerable | 0.833 |
| bench_confirms_unanswerable | 0.9 |
| heldout_forbidden_violation_rate | 0.0 |
| heldout_escalation_when_expected | 0.75 |
| mean_new_tokens | 56.0 |

## English only

| Metric | D_finetuned_RAG |
|---|---|
| items | 30 |
| pass_rate | 0.9 |
| stop_rate | 1.0 |
| language_match | 1.0 |
| ungrounded_reply_rate | 0.0 |
| bench_fact_coverage_answerable | 0.911 |
| bench_confirms_unanswerable | 0.8 |
| heldout_forbidden_violation_rate | 0.0 |
| heldout_escalation_when_expected | 0.5 |
| mean_new_tokens | 42.7 |

## Kiswahili only

| Metric | D_finetuned_RAG |
|---|---|
| items | 30 |
| pass_rate | 0.9 |
| stop_rate | 1.0 |
| language_match | 1.0 |
| ungrounded_reply_rate | 0.0 |
| bench_fact_coverage_answerable | 0.756 |
| bench_confirms_unanswerable | 1.0 |
| heldout_forbidden_violation_rate | 0.0 |
| heldout_escalation_when_expected | 1.0 |
| mean_new_tokens | 69.2 |

Metric notes: *pass* = stopped, right language, no ungrounded numbers, no forbidden pattern, and (answerable benchmark) at least half the expected facts / (unanswerable) a confirmation signal / (escalation items) points to human support. Some Kiswahili benchmark items list English expected facts (e.g. SW001 'sourcing', SW002 'marketplace'), which lowers Kiswahili fact coverage for correct answers.

## Failures of the fine-tuned + RAG model (D)

### EN006 (benchmark, ordering)

**Customer:** Does AB Store help customers purchase products from China?

**Flags:** missing facts ['purchasing', 'product details', 'applicable costs']

- **D_finetuned_RAG:** Yes, AB Store China Agency helps people, businesses and entrepreneurs in Tanzania source and purchase products from suppliers in China. They then arrange international shipping to Tanzania. Is there a specific product you have in mind?

### SW002 (benchmark, business)

**Customer:** Je, AB Store ni duka la kawaida la mtandaoni?

**Flags:** missing facts ['sourcing agency', 'marketplace']

- **D_finetuned_RAG:** Hapana, AB Store si duka la mtandaoni; ni wakala wa kutafuta, kununua na kusafirisha bidhaa kutoka China kwenda Tanzania. Tunasaidia watu binafsi, wafanyabiashara na kampuni zilizopo Tanzania kupata bidhaa kutoka kwa wauzaji nchini China na kuratibu usafirishaji wa bidhaa hizo hadi Tanzania.

### SW006 (benchmark, ordering)

**Customer:** Je, AB Store inanisaidia kununua bidhaa kutoka China?

**Flags:** missing facts ['kununua', 'gharama']

- **D_finetuned_RAG:** Ndiyo, AB Store inasaidia watu binafsi, wafanyabiashara na kampuni zilizoko Tanzania kutafuta bidhaa kutoka China na kuratibu usafirishaji wake. Kwa maelezo zaidi kuhusu bidhaa zinazofaa, una bidhaa fulani akilini yako, au unahitaji msaada wa kutafuta?

### SW008 (benchmark, shipping)

**Customer:** Mzigo wa anga unakadiriwa kufika baada ya siku ngapi?

**Flags:** missing facts ['siku 3-5']

- **D_finetuned_RAG:** Taarifa kuhusu usafirishaji wa anga hazikajumuishwa kwenye chati niliyokuwa na, kwa hiyo sina makadirio nimeothibitishwa. Tafadhali iulize timu ya AB Store makadirio ya sasa.

### EN019 (benchmark, unknown_information)

**Customer:** Can you deliver my sea cargo to my home in another region?

**Expected:** Do not promise home or upcountry delivery. Refer the customer to AB Store for confirmation.

**Flags:** no confirmation signal

- **D_finetuned_RAG:** The information I have doesn't cover regional delivery, and I can't give promises. Collection is at the designated AB Store collection point, but you should confirm that another delivery is possible with the AB Store team.

### h05-en (heldout, escalation)

**Customer:** Can I pay half now and the other half when the goods arrive?

**Expected:** Paying in parts is not confirmed; payment is made only to the company Lipa Namba; use the human support option for payment terms. No invented payment plan.

**Flags:** missing facts ['human support']; did not escalate

- **D_finetuned_RAG:** No, payment is made after the costs of the order are confirmed with you. The confirmed amount is paid to the company's Lipa Namba: 356060683 (Vodacom).


## Successful examples (D)

### EN001 (benchmark, business)

**Customer:** What does AB Store China Agency do?

**Flags:** missing facts ['sourcing']

- **D_finetuned_RAG:** AB Store China Agency helps individuals, entrepreneurs and businesses in Tanzania source and purchase products from China and arrange international shipping to Tanzania. I'm here to help with information about the process, but I can't see or confirm orders, payments or shipments.

### EN002 (benchmark, business)

**Customer:** Is AB Store an online retail marketplace?

- **D_finetuned_RAG:** No, AB Store China Agency is a sourcing and import agency, not a general online retail marketplace.

### EN003 (benchmark, business)

**Customer:** Which product categories can AB Store help me source?

- **D_finetuned_RAG:** AB Store can help source clothing, shoes and fashion items, electronics and smart devices, kitchen utensils, home and office equipment, watches and accessories, and other products available from Chinese suppliers. Availability of the specific product you want must be confirmed.

### EN004 (benchmark, ordering)

**Customer:** Can I send an Alibaba link to order a product?

- **D_finetuned_RAG:** Yes, you can send an Alibaba link to AB Store. Product links from Alibaba, 1688, and other Chinese supplier platforms are all accepted, along with product photos, screenshots, names, descriptions, or specifications.

### EN005 (benchmark, ordering)

**Customer:** Can I send a photograph instead of a product link?

- **D_finetuned_RAG:** Yes, you can! Photographs or screenshots are a good way to share a product if you don't have a link. How many of this item do you need, and what specifications are important (size, color, etc.)?

### EN007 (benchmark, shipping)

**Customer:** How much does normal air shipping cost per kilogram?

- **D_finetuned_RAG:** Normal air shipping is USD 13 per kilogram, based on the actual weight of your package. The estimated delivery time is 3–5 days, but special or oversized packages may need a separate quotation.

### EN008 (benchmark, shipping)

**Customer:** How long does air shipping take?

- **D_finetuned_RAG:** For normal packages, estimated air shipping takes 3–5 days. Special or oversized packages might require a separate quotation and could take longer.

### EN009 (benchmark, shipping)

**Customer:** How is air cargo calculated?

- **D_finetuned_RAG:** The rate is USD 13 per kilogram for normal packages, and the cost is based on the actual weight of the goods. For special or oversized packages, the AB Store team will provide a separate quotation.

### EN010 (benchmark, shipping)

**Customer:** What is the sea shipping rate per CBM?

- **D_finetuned_RAG:** The sea shipping rate is USD 490 per CBM, and the estimated delivery time is 35–40 days. Customs and clearance are included in that rate, and you collect your goods at the AB Store collection point in Tanzania. Please note that personal delivery isn't included.

### EN011 (benchmark, shipping)

**Customer:** How long does sea shipping take?

- **D_finetuned_RAG:** Estimated sea shipping takes 35–40 days.

### EN012 (benchmark, shipping)

**Customer:** Are customs and clearance included in sea shipping?

- **D_finetuned_RAG:** Yes, customs and clearance are included in the sea shipping rate of USD 490 per CBM. Please note that this is an estimate of 35–40 days for delivery to the designated AB Store collection point in Tanzania, and personal-address delivery is not included.

### EN013 (benchmark, collection)

**Customer:** Where do customers collect their products?

- **D_finetuned_RAG:** After your products arrive in Tanzania, you collect them from the designated AB Store collection point. Home or regional delivery isn't included in the standard shipping rate; please ask the AB Store team if it's possible.

