# Workshop requirements

## Audience and format

- Write all educational content in simple English for Quandela's business team. Assume no knowledge of quantum computing or the application domain. Explain new terms before using them.
- Help participants assess a business application and its limits. Learning to develop quantum software is outside the goal.
- Give each use case exactly two Jupyter notebooks. Each takes one hour, for a two-hour workshop.
- Make both notebooks highly visual, interactive, intuitive and scientifically accurate. Invite participants to predict an outcome, change an input and explain what they see in a chart.

## What every use case must teach

- Explain how to encode business data for a quantum computation and what that preparation costs.
- Show how compilation translates an algorithm into operations a device can perform. Explain what optimization changes and which costs remain.
- Compare with a classical approach. Account for classical computational costs before, during and after the quantum step.
- Explain fault-tolerant quantum computing (FTQC) and the overhead of correcting errors. Estimate the resources needed and state the assumptions behind each estimate.

## Evidence

- Clearly label measured results, simulations, theoretical complexity and hypothetical projections. Identify the system used for measurements and the assumptions used for projections.
- Never present a simulation or a theoretical scaling advantage as evidence of faster execution on real quantum hardware.
- Never invent hardware specifications, benchmarks or scientific references. Cite sources in the notebooks and record links and bibliographic details in references/README.md. Mark unknown values as unknown.

## Implementation and delivery

- Keep the architecture and dependencies simple. Move complex Python implementations into reusable files in src/ when needed. Keep notebook code focused on the activity.
- All notebooks must run locally without paid cloud access or API credentials.
- Before delivering a workshop, test the code and execute both notebooks locally from start to finish, each with a fresh kernel. Check the charts, interactive controls and results.
- Do not commit credentials, confidential information or copyrighted reference documents without authorization. Check saved notebook outputs as well as source files.
