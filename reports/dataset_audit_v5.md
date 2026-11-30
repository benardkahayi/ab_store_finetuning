# Dataset audit: dataset/raw/ab_store_conversations_v5.jsonl

## Summary

```
{
  "examples": 118,
  "language": {
    "en": 59,
    "sw": 59
  },
  "category": {
    "business": 6,
    "sourcing": 8,
    "ordering": 7,
    "shipping": 30,
    "collection": 9,
    "unknown_information": 12,
    "pricing": 16,
    "conversation": 6,
    "escalation": 20,
    "clarification": 4
  },
  "assistant_turns": {
    "1": 102,
    "2": 14,
    "3": 2
  },
  "with_context": 108
}
```

## Issues by check

| Severity | Check | Count |
|---|---|---|
| WARNING | benchmark_leak | 2 |
| WARNING | memorized_fact | 1 |
| WARNING | policy_term | 3 |

## All issues

| Severity | Example | Check | Detail |
|---|---|---|---|
| WARNING | b03-sw | policy_term | turn 1 mentions 'discount', which the KB does not cover: confirm it is a refusal, not a claim |
| WARNING | b04-en | policy_term | turn 1 mentions 'insurance', which the KB does not cover: confirm it is a refusal, not a claim |
| WARNING | b04-sw | policy_term | turn 1 mentions 'insurance', which the KB does not cover: confirm it is a refusal, not a claim |
| WARNING | f03-en | memorized_fact | turn 1: 1 is a KB fact stated without context (model would memorize it) |
| WARNING | a13-sw | benchmark_leak | 0.68 similar to benchmark question 'Nina siku ngapi za kuchukua mzigo wangu?' (user: 'Kaka yangu anaweza kunichukulia mzigo wangu?') |
| WARNING | l02 | benchmark_leak | 0.70 similar to benchmark question 'Je, AB Store inanisaidia kununua bidhaa kutoka China?' (user: 'Habari, nataka kuagiza bidhaa kutoka China.') |
