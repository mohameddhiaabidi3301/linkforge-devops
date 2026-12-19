# Peer Review Guide (Issue #17)

This guide covers the peer-review exchange required by the DevOps course rubric.

## 1. Asking a Classmate to Review Your PR

Pick a meaningful Pull Request (for example, the backend API PR, Dockerfile PR, or CI pipeline PR) and share it with a classmate using a short message:

> Hi `<name>`, could you review my PR for `linkforge-devops`?
> PR link: `<PR_URL>`
> Focus areas: code readability, edge-case validation, security defaults, and whether the tests cover the changes.
> Let me know when you have a PR ready and I'll gladly review yours too!

### Before requesting review
- Confirm CI checks are green.
- Make sure the PR description explains *what*, *why*, and *how it was tested*.
- Keep the diff focused on a single issue.

## 2. Constructive Code Review Checklist

When reviewing your classmate's PR (and responding to feedback on yours):
- **Be specific:** reference exact files and line numbers instead of vague remarks.
- **Suggest a fix:** explain *why* something matters and offer a concrete improvement.
- **Praise what works well:** highlight clean patterns, good tests, or thoughtful defaults.
- **Stay respectful and objective:** critique the code, never the person; no sarcasm.
- **Ask clarifying questions** when intent is unclear before assuming a bug.
- **Check key DevOps items:**
  - Secrets / `.env` files accidentally committed?
  - Pinned dependency and container image versions?
  - Error handling and input validation?
  - Tests covering happy path and failure cases?
  - Clear naming, docs, and non-root container user?

## 3. Template for Reviewing a Classmate's PR

```markdown
### Summary
Thanks for the PR! Overall, the implementation is clean and well-scoped.

### What I liked
- `<specific file/line or design choice that works well>`

### Suggestions / Questions
1. **`<path/to/file>:<line>` (nit / suggestion / issue):** `<clear observation>`
   - *Why:* `<impact on correctness, security, or maintainability>`
   - *Suggested fix:* `<short snippet or concrete change>`

### Testing
- Reviewed the diff and CI checks (`<pass/fail>`).
- Verified `<what you checked>`.

**Decision:** Approve / Comment / Request changes
```

## 4. Responding to Feedback on Your Own PR
- Thank the reviewer for their time.
- Address each comment in a follow-up commit (or explain politely why you kept the current approach).
- Reply to each thread linking the commit SHA that resolves it.

## 5. Evidence to Save

Save screenshots of **both** exchanges (your PR being reviewed + your review of a classmate's PR) in:

```
docs/evidence/peer-review/
├── my-pr-review.png
└── classmate-pr-review.png
```
