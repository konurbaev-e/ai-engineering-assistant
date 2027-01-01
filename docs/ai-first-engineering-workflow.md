# AI-First Engineering Workflow

This document describes my practical approach to AI-first software engineering, based on how I worked with Claude and OpenAI Codex in professional engineering work.

It is a reusable description of the workflow, not a claim that the employer's codebase, prompts, internal specifications, or business context are published here. No confidential implementation details are included.

## What AI-first means in my practice

AI is not an autocomplete tool used only after a solution has already been designed. It is involved throughout the engineering workflow:

- I define the problem, constraints, architectural direction, and acceptance criteria.
- I use AI to challenge assumptions, explore alternatives, and review proposed designs.
- I turn the agreed direction into an explicit specification before implementation.
- I delegate bounded tasks to separate AI sessions in parallel when that reduces context switching and shortens feedback loops.
- I remain responsible for technical decisions, integration, verification, and the final result.

The approach is **human-directed and AI-leveraged**: AI contributes analysis and implementation capacity, while engineering ownership stays with me.

## Core principles

1. **Start with the problem, not with code.** Establish the desired outcome, current behavior, constraints, and non-goals.
2. **Set the architectural frame.** Provide relevant context and propose an initial direction; ask AI to critique it and identify alternatives, risks, and trade-offs.
3. **Specify before implementing.** Capture the agreed behavior and design in a specification that can guide implementation and review.
4. **Delegate bounded work.** Give each session a clear role, scope, inputs, and expected output.
5. **Keep workstreams independent where possible.** Run review, debugging, and solution exploration in parallel without allowing sessions to make conflicting changes to the same files.
6. **Verify, don't trust.** Treat AI output as a proposal. Inspect changes and run appropriate tests, checks, and builds.
7. **Preserve decision ownership.** The engineer resolves conflicting recommendations and owns the final architecture and code.

## Workflow

### 1. Frame the task

Before asking AI to implement anything, provide:

- Problem statement and expected outcome.
- Relevant system context and existing behavior.
- Constraints (compatibility, performance, security, operations, dependencies).
- Non-goals and areas that must not change.
- Acceptance criteria and available verification methods.

Ask AI to identify missing information and ambiguity rather than silently filling gaps with assumptions.

### 2. Explore and challenge the architecture

Use one or more sessions to:

- Review the proposed approach.
- Compare alternative designs.
- Identify edge cases, failure modes, and operational implications.
- Examine coupling, data flow, API boundaries, and migration impact.
- Surface assumptions that need confirmation.

The engineer makes the design decision and records the rationale.

### 3. Write the specification

Create or update a task specification before implementation. A useful specification normally includes:

- Context and problem.
- Goals and non-goals.
- Proposed behavior and relevant design decisions.
- Interfaces, data contracts, and affected components.
- Error handling and edge cases.
- Security and compatibility considerations.
- Acceptance criteria.
- Test and verification plan.

The specification becomes the shared reference for implementation and review. If the design changes, update the specification rather than letting code and intent drift apart.

### 4. Split work across parallel AI sessions

Use separate sessions for distinct workstreams. For example:

| Session | Responsibility | Expected output |
|---|---|---|
| Implementation | Implement the approved specification within a defined scope | Code changes and a concise change summary |
| Code review | Independently inspect a diff or proposed implementation | Findings ordered by severity, with file/line references where possible |
| Debugging | Investigate a specific bug or failing test | Reproduction hypothesis, root-cause analysis, and a minimal fix proposal |
| Design exploration | Prepare options for a separate engineering problem | Alternatives, trade-offs, risks, and recommendation |

These are separate task-focused conversations, not necessarily autonomous agents or a coordinated multi-agent platform. Parallelism is useful when tasks can be isolated and their outputs reconciled by the engineer.

### 5. Implement against the specification

For implementation sessions:

- Provide the relevant specification and only the code context needed for the task.
- State which files or boundaries are in scope.
- Ask for incremental, reviewable changes.
- Require an explanation of assumptions and notable design choices.
- Ask the session to report what it changed and what it could not verify.

Avoid vague requests such as "improve this module" when a bounded task can be stated.

### 6. Review independently

Use a separate review session where practical. The reviewer should receive the specification and diff, and should be asked to look for:

- Incorrect behavior or missed acceptance criteria.
- Regressions and compatibility issues.
- Concurrency, lifecycle, and failure-handling problems.
- Security and data-handling risks.
- Missing or weak tests.
- Unnecessary complexity and maintainability concerns.

A review session should inspect the actual change, not merely endorse the implementation session's explanation. Validate findings manually.

### 7. Verify and close the loop

Before considering the task complete:

- Run relevant unit and integration tests.
- Run formatting, static analysis, and build checks where available.
- Reproduce and verify bug fixes.
- Check the final diff against the specification and non-goals.
- Resolve or explicitly document review findings.
- Update the specification if the final implementation differs from the original design.

AI-generated code is not considered correct solely because an AI session says it is complete.

## Reusable task brief

Use this structure when starting a new AI-assisted engineering task:

```text
ROLE
Act as a [specific engineering role].

CONTEXT
[System context, current behavior, relevant components.]

PROBLEM
[What is wrong or what outcome is required?]

ARCHITECTURAL FRAME
[Initial direction, constraints, and decisions already made.]

GOALS
[Observable outcomes.]

NON-GOALS
[What must remain unchanged or out of scope.]

SPECIFICATION
[Link or paste the agreed specification.]

TASK
[One bounded responsibility for this session.]

CONSTRAINTS
[Files in scope, compatibility, security, performance, dependencies.]

DELIVERABLE
[Code / review findings / root-cause analysis / design options.]

VERIFICATION
[Tests and checks to run; clearly state anything not verified.]

Do not invent missing requirements. Surface ambiguity and assumptions.
Do not treat unverified output as correct.
```

## Practical safeguards

- Never provide credentials, secrets, customer data, or confidential employer material unless the environment and policy explicitly permit it.
- Follow the employer's approved AI tools, data classification rules, and retention policies.
- Keep proprietary source code, internal specifications, and company-specific architecture out of this public repository.
- Review generated changes before applying or merging them.
- Use isolated branches or worktrees and clear file ownership when parallel sessions may edit code.
- Do not let parallel sessions independently modify the same files without an explicit integration plan.
- Keep a human-readable record of important decisions and unresolved assumptions.

## How to describe this experience professionally

A concise, accurate description:

> Applied an AI-first, specification-driven engineering workflow, using Claude and OpenAI Codex across architecture exploration, implementation, debugging, and independent code review. Established the architectural direction and specifications, split work into parallel task-focused sessions, and retained ownership of technical decisions, integration, and verification.

This describes AI use within the software development lifecycle. It should not be confused with building or operating a production LLM product, RAG platform, or autonomous agent system.

## Continuous improvement

For each substantial task, reflect briefly on:

- Which activities benefited from AI and which did not.
- Whether the specification was sufficient.
- Whether parallel sessions reduced elapsed time or introduced coordination overhead.
- Which AI findings were useful, incorrect, or unverifiable.
- What checks caught issues before integration.
- What reusable prompts, specification patterns, or review checklists should be improved.

The goal is not to maximize AI-generated code. It is to improve engineering throughput and decision quality while keeping correctness, security, and maintainability under control.
