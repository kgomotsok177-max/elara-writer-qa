# Feature Specification: See the changed fact

**Feature Branch**: `feat/see-the-changed-fact`

**Created**: 2 January 2027

**Status**: In progress

**Input**: Five independent reviewers, acting as demanding GitHub users with alternatives, looked at the published repository on 2 January 2027. None would star it. All five said that nothing shows the product catching a mistake, and that the README does not say where text goes. All five found prompts that the hook handles wrongly.

## User Scenarios & Testing

### User Story 1 - See what an edit changed, without an account (Priority: P1)

A grant writer lets an assistant tighten a budget paragraph. The edit reads well, and R48 500 has become R45 800. She is told at once, on her own computer.

**Why this priority**: it is the promise of the product, and a visitor must be able to see it kept before signing in.

**Independent Test**: run the check on the two example files and read the output.

**Acceptance Scenarios**:

1. **Given** two versions of a text, **When** a figure, date, time, percentage, condition or degree of certainty differs, **Then** each difference is listed with its line and the words around it.
2. **Given** an edit that only rewords, moves or reformats, such as R48,500 for R48 500 or 5 Jan for 5 January, **When** it is checked, **Then** nothing is reported.
3. **Given** a file under version control, **When** the writer asks what changed since a commit, **Then** the same list is given for that file.

### User Story 2 - Be told without asking (Priority: P1)

The assistant edits a prose file. The check runs by itself, and the writer and the assistant both see what changed.

**Independent Test**: feed the check the record of a file edit and read what it returns.

**Acceptance Scenarios**:

1. **Given** the assistant edits a prose file, **When** a figure changes, **Then** the writer sees the change and the assistant is asked to restore it unless it was wanted.
2. **Given** the assistant edits code, or a prose edit changes no fact, **Then** nothing is shown.
3. **Given** the writer has switched the checks off, **Then** nothing runs.

### User Story 3 - Trust the page (Priority: P2)

A visitor learns in under a minute what the product catches, how often, what it misses, what it costs and where text goes.

**Independent Test**: twenty fresh reviewers read the repository.

### Edge Cases

- A figure that is moved, or written in another format, is the same figure.
- A changed fact that was asked for is still listed. The wording says "check that these are meant".
- A new file has no earlier version, so nothing is compared.
- The computer has no suitable runtime: the check stays silent and the page says so.

## Requirements

- **FR-001**: The local check MUST send nothing over the network and need no account.
- **FR-002**: It MUST list changed figures, amounts, percentages, dates, times, conditions and degrees of certainty, with line and context.
- **FR-003**: It MUST read plain text, Markdown and Word files, and compare a file with an earlier commit.
- **FR-004**: It MUST signal by its exit status whether anything changed, so that it can stop an automated build.
- **FR-005**: It MUST run after the assistant edits a prose file and stay silent for code.
- **FR-006**: The prompt hook MUST fire for the prose requests, and stay silent for the code requests, that the reviewers listed.
- **FR-007**: The results on a test set written by someone who has not seen the check MUST be published with misses and false alarms, and a reader MUST be able to repeat them.
- **FR-008**: The README MUST show a real catch, state what leaves the computer, and link prices, privacy and terms.
- **FR-009**: The version in every manifest MUST match.
- **FR-010**: Nothing about the hosted engine's method may be published.

## Success Criteria

- **SC-001**: A visitor sees a changed figure caught within ten seconds of running one command.
- **SC-002**: On the unseen test set at least 90% of changed facts are caught, and at most 10% of faithful edits raise a false alarm. The true numbers are published, whatever they are.
- **SC-003**: Every prompt in the reviewers' lists is handled correctly.
- **SC-004**: Twenty fresh reviewers would star the repository. The count is reported as it falls.

## Assumptions

- The local check reads words and figures, not meaning. A swapped name or a reversed comparison is left to the hosted check, and the page says so.
- The licence is the owner's decision and is not changed here.
- Continuous integration is the owner's budget decision and is proposed, not added.
