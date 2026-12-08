# Rules

Machine-checkable rules for this specification, such as linter configuration or repository settings.
Each rule cites the requirement ID it enforces.

The structural checks of the examples live in `examples/check-examples.py`, which cites the rule behind each failure.
Examples are CAS-033 for a move to decided without a decision record, CAS-062 for a clock that stops with no suspension on record, CAS-064 for a clock that runs during a suspension, CAS-065 for a decision at the expiry of a clock, CAS-074 for a redaction that replaces its original, CAS-075 for evidence that a party never saw, CAS-037 for an open case with no owner, CAS-038 for a stalled case without its flag, and CAS-012 for a value of a law in the core profile.
