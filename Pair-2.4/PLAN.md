# VMV 2.4 experimental plan

Train a small, randomly initialized transformer on VMV only. Keep the old action set and the existing L, R, 7, 8 and 9 questions. Framing supplies a word focus for each operand, then a grammar focus. It never supplies a next question. The learner must choose a request or stop, including when only one question would suffice. Each request and reply cost two payload tokens. Invalid or duplicate requests fail. Decoding the masked answers into a routing table in the agent is prohibited. The speaker, independent checks and the programmed comparison can use the true protocol.

During acquisition, sample outputs and return only six correctness bits. Train the neural question heads using the executor's exact six-position terminal reward, exploration of partial conversations and a penalty for each request. No optimal action demonstrations, pretrained embeddings or English text. Test deterministic actions with frozen weights. Compare a no-cost and a higher-cost condition. Use independent initialization seeds. Disclose any changes during development. Keep failures and learning curves.

Hold out the entire set of routes in the VMV 2.3 Qwen pairs and the saved generational policies. Exclude a further set of fresh routes and a subset of word meanings from training. Keep an independent development split. Do not optimize on the Qwen or historical test outcomes. Use a fixed training budget, report all seeds and fix the first seed for the public demo. Label primary and exploratory results separately.

1. Compare direct execution given complete evidence against VMV 2.3 Qwen3 0.6B Q4 and Q8 and the programmed receiver on the same 144 paired tasks. Run autonomous dialogues on those tasks as a separate measure. A pair passes only if both commanding contexts are correct.
2. Measure the full word and grammar pipeline on the original eight lineages with the 2.2 random starts. Replay seven generations of real 2.1 free policies on common programs. No weight update or retained translation list during testing. Compare raw exact execution, questions, unnecessary requests and invalid actions.
3. Test unseen routes and word meanings in fresh commands. Include a no-questions control, evidence corruption and cases where no grammar question is necessary. Save reproduction code, raw results, checkpoints and the private archive.

## Fixed runs after development

A pilot using seed 101 checked training on the development split. The three evaluation seeds will be 2401, 2402 and 2403. For each, train 1,200 batches of 192 per focus and stage. Share the same acquired executor across three separate question policies priced at 0, 0.04 and 0.35 per exchange. The primary price is 0.04, or 0.02 per payload token. Report the final step for all models. Use seed 2401 for the example interface. The held-out sets, historical outcomes and paired scores play no role in these decisions.
