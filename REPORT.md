# LLM-Based Support Ticket Triage System

## TL;DR

This project implements a lightweight LLM-based support ticket triage system. The goal is to convert unstructured customer messages into structured JSON suitable for support workflows, and to evaluate the quality of the model’s outputs.
The system processes 10 customer messages, enforces a strict JSON schema, and performs an evaluation on a subset of “golden” examples.

## Prompt Iterations and Improvements

Two main prompt iterations were used during development:

### Iteration 1: Basic Instruction Prompt

Initial prompt asked the model to classify messages and return JSON.

Result: occasional invalid JSON (extra text, formatting issues).

### Iteration 2: Strict Schema Enforcement

Added explicit instructions to:

Output ONLY raw JSON
Include ALL required keys
Use null or "unknown" where appropriate

Result: 100% parseable JSON outputs with consistent schema compliance across all 10 messages.

This iteration significantly improved reliability and eliminated JSON parsing failures.

## Development Issues and Fixes

The most significant issue early on was invalid or non-parseable model output. In initial runs, the LLM occasionally returned extra text or formatting around the JSON, which caused JSON parsing failures in the pipeline. This was addressed by tightening the system prompt to explicitly require only raw JSON output and by adding basic defensive parsing logic.

Another challenge was overly rigid evaluation design. Early evaluation attempts tried to score entity-level correctness and internal actions, which added unnecessary complexity and made the evaluation brittle. This was simplified to align strictly with the task requirements: intent accuracy, schema validity, and suggested reply quality.

## Evaluation Summary

Evaluation was conducted on 5 manually labeled golden examples using the following metrics:

- Intent exact match (0/1)
- Priority exact match (0/1)
- Schema validity (0/1)
- Suggested reply quality (1–5, rubric-based)

Overall Scores: 

- Schema validity: 5 / 5
- Priority accuracy: 2 / 5
- Intent accuracy: 5 / 5
- Average reply quality: 4.2 / 5
- Average total score: 6.6 / 8

Overall, the system performs strongly on structured extraction and response generation, with priority assignment being the primary area for improvement.

## Conclusion

The project demonstrates that a relatively small LLM, when paired with a strict prompt and simple validation logic, can reliably produce structured support ticket data. While subjective fields like priority remain challenging, the system is robust, transparent, and suitable as a foundation for further refinement or human-in-the-loop workflows.