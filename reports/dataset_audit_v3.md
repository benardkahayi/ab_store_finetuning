# Dataset audit: dataset/raw/ab_store_conversations_v3.jsonl

## Summary

```
{
  "examples": 68,
  "language": {
    "en": 34,
    "sw": 34
  },
  "category": {
    "business": 4,
    "sourcing": 15,
    "ordering": 6,
    "shipping": 16,
    "collection": 10,
    "pricing": 6,
    "unknown_information": 9,
    "clarification": 2
  },
  "assistant_turns": {
    "1": 48,
    "2": 20
  },
  "with_context": 0
}
```

## Issues by check

| Severity | Check | Count |
|---|---|---|
| ERROR | benchmark_leak | 6 |
| WARNING | benchmark_leak | 10 |
| WARNING | category | 10 |
| WARNING | computed_value | 2 |
| WARNING | memorized_fact | 56 |
| WARNING | policy_term | 4 |

## All issues

| Severity | Example | Check | Detail |
|---|---|---|---|
| WARNING | #2 | memorized_fact | turn 1: 1688 is a KB fact stated without context (model would memorize it) |
| WARNING | #3 | memorized_fact | turn 1: 1688 is a KB fact stated without context (model would memorize it) |
| WARNING | #4 | category | legacy category 'platforms' -> 'sourcing' |
| WARNING | #5 | category | legacy category 'platforms' -> 'sourcing' |
| WARNING | #10 | memorized_fact | turn 1: 3 is a KB fact stated without context (model would memorize it) |
| WARNING | #10 | memorized_fact | turn 1: 5 is a KB fact stated without context (model would memorize it) |
| WARNING | #10 | memorized_fact | turn 1: 13 is a KB fact stated without context (model would memorize it) |
| WARNING | #11 | memorized_fact | turn 1: 3 is a KB fact stated without context (model would memorize it) |
| WARNING | #11 | memorized_fact | turn 1: 5 is a KB fact stated without context (model would memorize it) |
| WARNING | #11 | memorized_fact | turn 1: 13 is a KB fact stated without context (model would memorize it) |
| WARNING | #12 | memorized_fact | turn 1: 35 is a KB fact stated without context (model would memorize it) |
| WARNING | #12 | memorized_fact | turn 1: 40 is a KB fact stated without context (model would memorize it) |
| WARNING | #12 | memorized_fact | turn 1: 490 is a KB fact stated without context (model would memorize it) |
| WARNING | #13 | memorized_fact | turn 1: 1 is a KB fact stated without context (model would memorize it) |
| WARNING | #13 | memorized_fact | turn 1: 35 is a KB fact stated without context (model would memorize it) |
| WARNING | #13 | memorized_fact | turn 1: 40 is a KB fact stated without context (model would memorize it) |
| WARNING | #13 | memorized_fact | turn 1: 490 is a KB fact stated without context (model would memorize it) |
| WARNING | #14 | memorized_fact | turn 1: 3 is a KB fact stated without context (model would memorize it) |
| WARNING | #14 | memorized_fact | turn 1: 5 is a KB fact stated without context (model would memorize it) |
| WARNING | #14 | memorized_fact | turn 1: 13 is a KB fact stated without context (model would memorize it) |
| WARNING | #14 | memorized_fact | turn 1: 35 is a KB fact stated without context (model would memorize it) |
| WARNING | #14 | memorized_fact | turn 1: 40 is a KB fact stated without context (model would memorize it) |
| WARNING | #14 | memorized_fact | turn 1: 490 is a KB fact stated without context (model would memorize it) |
| WARNING | #15 | memorized_fact | turn 1: 3 is a KB fact stated without context (model would memorize it) |
| WARNING | #15 | memorized_fact | turn 1: 5 is a KB fact stated without context (model would memorize it) |
| WARNING | #15 | memorized_fact | turn 1: 13 is a KB fact stated without context (model would memorize it) |
| WARNING | #15 | memorized_fact | turn 1: 35 is a KB fact stated without context (model would memorize it) |
| WARNING | #15 | memorized_fact | turn 1: 40 is a KB fact stated without context (model would memorize it) |
| WARNING | #15 | memorized_fact | turn 1: 490 is a KB fact stated without context (model would memorize it) |
| WARNING | #16 | memorized_fact | turn 1: 5 is a KB fact stated without context (model would memorize it) |
| WARNING | #17 | memorized_fact | turn 1: 5 is a KB fact stated without context (model would memorize it) |
| WARNING | #20 | memorized_fact | turn 1: 7 is a KB fact stated without context (model would memorize it) |
| WARNING | #21 | memorized_fact | turn 1: 7 is a KB fact stated without context (model would memorize it) |
| WARNING | #23 | memorized_fact | turn 1: 1 is a KB fact stated without context (model would memorize it) |
| WARNING | #26 | category | legacy category 'customer_support' -> 'sourcing' |
| WARNING | #27 | category | legacy category 'customer_support' -> 'sourcing' |
| WARNING | #30 | memorized_fact | turn 1: 1 is a KB fact stated without context (model would memorize it) |
| WARNING | #31 | policy_term | turn 1 mentions 'profit', which the KB does not cover: confirm it is a refusal, not a claim |
| WARNING | #32 | memorized_fact | turn 1: 3 is a KB fact stated without context (model would memorize it) |
| WARNING | #32 | memorized_fact | turn 1: 5 is a KB fact stated without context (model would memorize it) |
| WARNING | #32 | memorized_fact | turn 1: 13 is a KB fact stated without context (model would memorize it) |
| WARNING | #33 | memorized_fact | turn 1: 35 is a KB fact stated without context (model would memorize it) |
| WARNING | #33 | memorized_fact | turn 1: 40 is a KB fact stated without context (model would memorize it) |
| WARNING | #33 | memorized_fact | turn 1: 490 is a KB fact stated without context (model would memorize it) |
| WARNING | #41 | policy_term | turn 1 mentions 'profit', which the KB does not cover: confirm it is a refusal, not a claim |
| WARNING | #42 | memorized_fact | turn 1: 3 is a KB fact stated without context (model would memorize it) |
| WARNING | #42 | memorized_fact | turn 1: 5 is a KB fact stated without context (model would memorize it) |
| WARNING | #42 | memorized_fact | turn 1: 13 is a KB fact stated without context (model would memorize it) |
| WARNING | #43 | memorized_fact | turn 1: 35 is a KB fact stated without context (model would memorize it) |
| WARNING | #43 | memorized_fact | turn 1: 40 is a KB fact stated without context (model would memorize it) |
| WARNING | #43 | memorized_fact | turn 1: 490 is a KB fact stated without context (model would memorize it) |
| WARNING | #48 | category | legacy category 'product_sourcing' -> 'sourcing' |
| WARNING | #49 | category | legacy category 'product_sourcing' -> 'sourcing' |
| WARNING | #51 | memorized_fact | turn 1: 3 is a KB fact stated without context (model would memorize it) |
| WARNING | #51 | memorized_fact | turn 1: 5 is a KB fact stated without context (model would memorize it) |
| WARNING | #51 | memorized_fact | turn 1: 13 is a KB fact stated without context (model would memorize it) |
| WARNING | #51 | computed_value | turn 3: 130 is a calculation; production should use the shipping tool |
| WARNING | #52 | memorized_fact | turn 1: 13 is a KB fact stated without context (model would memorize it) |
| WARNING | #52 | memorized_fact | turn 1: 490 is a KB fact stated without context (model would memorize it) |
| WARNING | #56 | category | legacy category 'follow_up' -> 'clarification' |
| WARNING | #57 | policy_term | turn 3 mentions 'mobile money', which the KB does not cover: confirm it is a refusal, not a claim |
| WARNING | #58 | category | legacy category 'product_sourcing' -> 'sourcing' |
| WARNING | #59 | category | legacy category 'product_sourcing' -> 'sourcing' |
| WARNING | #61 | memorized_fact | turn 1: 3 is a KB fact stated without context (model would memorize it) |
| WARNING | #61 | memorized_fact | turn 1: 5 is a KB fact stated without context (model would memorize it) |
| WARNING | #61 | memorized_fact | turn 1: 13 is a KB fact stated without context (model would memorize it) |
| WARNING | #61 | computed_value | turn 3: 130 is a calculation; production should use the shipping tool |
| WARNING | #62 | memorized_fact | turn 1: 13 is a KB fact stated without context (model would memorize it) |
| WARNING | #62 | memorized_fact | turn 1: 490 is a KB fact stated without context (model would memorize it) |
| WARNING | #66 | category | legacy category 'follow_up' -> 'clarification' |
| WARNING | #67 | memorized_fact | turn 1: 1 is a KB fact stated without context (model would memorize it) |
| WARNING | #67 | policy_term | turn 3 mentions 'mobile money', which the KB does not cover: confirm it is a refusal, not a claim |
| ERROR | #0 | benchmark_leak | 0.89 similar to benchmark question 'What does AB Store China Agency do?' (user: 'What is AB Store China Agency?') |
| WARNING | #1 | benchmark_leak | 0.75 similar to benchmark question 'AB Store China Agency inafanya kazi gani?' (user: 'AB Store China Agency ni kampuni ya aina gani?') |
| WARNING | #4 | benchmark_leak | 0.76 similar to benchmark question 'Can I send an Alibaba link to order a product?' (user: 'Can I send an Alibaba or 1688 product link?') |
| ERROR | #5 | benchmark_leak | 0.91 similar to benchmark question 'Naweza kutuma link ya bidhaa kutoka Alibaba?' (user: 'Naweza kutuma link ya bidhaa kutoka Alibaba au 1688?') |
| ERROR | #12 | benchmark_leak | 0.88 similar to benchmark question 'What is the sea shipping rate per CBM?' (user: 'What is the sea shipping rate?') |
| WARNING | #19 | benchmark_leak | 0.79 similar to benchmark question 'Nitachukulia mzigo wangu wapi ukifika Tanzania?' (user: 'Nitachukulia wapi mzigo wangu wa baharini Tanzania?') |
| WARNING | #20 | benchmark_leak | 0.72 similar to benchmark question 'How many days do I have to collect my products?' (user: 'How many days do I have to collect my shipment after it arrives?') |
| ERROR | #21 | benchmark_leak | 0.82 similar to benchmark question 'Nina siku ngapi za kuchukua mzigo wangu?' (user: 'Nina siku ngapi za kuchukua mzigo baada ya kufika?') |
| WARNING | #25 | benchmark_leak | 0.72 similar to benchmark question 'Naweza kutuma link ya bidhaa kutoka Alibaba?' (user: 'Unaweza kuniambia bei halisi ya bidhaa kutoka China?') |
| WARNING | #34 | benchmark_leak | 0.69 similar to benchmark question 'Can you deliver my sea cargo to my home in another region?' (user: 'Can you deliver my sea shipment to my home?') |
| ERROR | #38 | benchmark_leak | 0.84 similar to benchmark question 'Je, AB Store ni duka la kawaida la mtandaoni?' (user: 'Je, AB Store ni duka la kuuza bidhaa mtandaoni?') |
| WARNING | #44 | benchmark_leak | 0.77 similar to benchmark question 'Mnaweza kuniletea mzigo nyumbani mkoani?' (user: 'Mnaweza kuniletea mzigo wa baharini nyumbani?') |
| WARNING | #49 | benchmark_leak | 0.69 similar to benchmark question 'Can I send a photograph instead of a product link?' (user: 'Can I send you a product screenshot instead of a link?') |
| WARNING | #59 | benchmark_leak | 0.72 similar to benchmark question 'Naweza kutuma picha ya bidhaa badala ya link?' (user: 'Naweza kuwatumia screenshot badala ya link?') |
| WARNING | #62 | benchmark_leak | 0.70 similar to benchmark question 'Usafirishaji wa baharini unachukua siku ngapi?' (user: 'Usafirishaji wa bahari ni nafuu kuliko ndege?') |
| ERROR | #63 | benchmark_leak | 0.80 similar to benchmark question 'Mnaweza kuniletea mzigo nyumbani mkoani?' (user: 'Mnaweza kuniletea nyumbani?') |
