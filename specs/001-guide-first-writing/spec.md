# Feature Specification: Guide-first writing

**Feature Branch**: `feat/guide-first-writing`

**Created**: 2026-12-31

**Status**: Draft

**Input**: User description: "Guide-first Shakespeare: the main agent drafts, Shakespeare supplies compact guidance and one fast check; hosted refine_writing only on explicit request"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A short message comes back quickly and warm (Priority: P1)

An author asks for a short message. The assistant writes it with Shakespeare's guidance and hands it over without waiting for a hosted rewrite.

**Why this priority**: A short greeting should not wait for a hosted run or lose its warmth to one.

**Independent Test**: Ask for a Christmas message to friends. The assistant drafts it itself and starts no hosted work.

**Acceptance Scenarios**:

1. **Given** a request for a new short message, **When** the assistant handles it, **Then** it drafts the text itself and starts no hosted rewrite.
2. **Given** a new message with no original, **When** it is checked, **Then** the instructions are not treated as evidence the message must match.

### User Story 2 - An edit keeps its facts (Priority: P1)

An author supplies text to polish. The assistant edits it, then compares the edit once with the original.

**Why this priority**: Protecting dates, amounts, names and certainty is the product's main promise.

**Independent Test**: Polish a paragraph containing a date and an amount. One comparison runs and real changes are fixed or reported.

**Acceptance Scenarios**:

1. **Given** an original and an edit, **When** the edit is ready, **Then** the assistant compares them once before delivery.
2. **Given** a finding that is plainly a false alarm, **When** the assistant reviews it, **Then** the prose is not degraded to silence it.

### User Story 3 - High-stakes documents keep the full process (Priority: P2)

An author asks for formal approval or a hosted rewrite, or is preparing a consequential document. The complete method remains available.

**Why this priority**: Speed for messages must not weaken legal or evidential work.

**Independent Test**: Ask for a finalised legal letter. The assistant loads the full method.

**Acceptance Scenarios**:

1. **Given** a request for formal approval, **When** work starts, **Then** the full method is followed and its approval rules apply.

### Edge Cases

- The service is unavailable: the assistant still delivers the draft and says it was not checked.
- A check is slow or fails: it is not repeated in a loop.
- The author names a tool or asks for Shakespeare's own rewrite: that request wins.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The assistant MUST write the draft or edit itself by default.
- **FR-002**: A hosted rewrite MUST start only when the author asks for one.
- **FR-003**: Everyday work MUST use at most one check: none is required for a new short message, and one comparison is required for an edit that carries facts.
- **FR-004**: Writing instructions MUST NOT be compared with the finished text as though they were source evidence.
- **FR-005**: Findings MUST be treated as prompts for judgement, and false alarms MUST NOT force a change.
- **FR-006**: The full method MUST remain available for consequential documents and formal approval.
- **FR-007**: The assistant MUST state plainly when text was not checked, and never call unapproved text approved.
- **FR-008**: The prompt hook, Gemini guidance, setup skill and README MUST describe the same default.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Everyday requests start zero hosted jobs unless the author asks.
- **SC-002**: The instructions loaded for everyday writing are at least 80% smaller than before.
- **SC-003**: No shipped default instruction tells the assistant to return a hosted rewrite instead of its own.

## Assumptions

- The hosted engine is not in this repository. Its own instructions, false alarms and response size need a separate server change.
- The version tracks the server release. It was 10.1.22 when this was written and moved to 10.6.1 on 2 January 2027.
