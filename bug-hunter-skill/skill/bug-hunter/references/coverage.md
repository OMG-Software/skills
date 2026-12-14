# Coverage ledger

Store in scratch, outside the target checkout by default. Use a stable inventory and unique IDs. Every in-scope inventory path gets exactly one terminal status: `inspected` (relevant local passes actually completed), `partial`, `uninspected`, `excluded` (reason), `unavailable` (reason). Distinguish unavailable from deliberate exclusions. Do not equate search hits, opening a file, metadata or subagent assignment with inspection. An inventory item not directly readable (symlink, submodule, missing) cannot be marked inspected without separately documenting resolved evidence and updating inventory. Never exclude relevant first-party files merely because low risk.

The machine-readable ledger format is:

```json
{
  "snapshot": {"kind":"git-commit","root":"/example/repo","commit":"<sha>","inventory_sha256":"<hash>"},
  "files": [{"path":"src/example.py","status":"inspected","component":"api","reason":"Read all functions; traced validation and failure paths."}],
  "obligations": [
    {"id":"api:COR","kind":"category","status":"complete","evidence":"Concrete paths and contract references"},
    {"id":"api-db:write-read","kind":"boundary","status":"partial","evidence":"Reader checked; writer unavailable"},
    {"id":"api:windows","kind":"variant","status":"not-applicable","evidence":"Linux-only documented build target"},
    {"id":"api:integration","kind":"test","status":"blocked","evidence":"Execution not authorized"}
  ]
}
```

`snapshot` is the full inventory object value at that key, not a string unless inventory uses one. List all inventory files including excluded/unavailable. Obligations use kinds `category`, `boundary`, `variant`, `test`, `pass`; status `complete`, `partial`, `pending`, `blocked`, `not-applicable`. Every row requires meaningful evidence or reason, including N/A. Plan obligations before execution; record all core categories per component, relevant passes, cross-component boundary pairs, supported variants and planned tests. The checker validates shape, counts and mechanical closure only: it cannot infer missing obligations, assess evidence or guarantee a bug hunt completed. For static-only plans, optional dynamic tests may be reported separately as not run; required-but-blocked obligations make the plan partial. If any relevant file is partial, uninspected, or unavailable, mark plan partial. Exclusions must be declared and justified, not silently removed. Document inventory errors, drift and incomplete enumeration outside the checker as well.

## v2 extensions

Full runs use the schema and closure checks in [run-state.md](run-state.md); this original ledger shape remains readable by `check_coverage.py`. Add stable invariant/lifecycle/sweep/chain rows, owner and actual paths, category/component keys, and finding IDs. The new checker requires all twelve core categories per nonexcluded component, mandatory sweeps and stable critique rounds. Inventory path coverage is necessary but not sufficient; model and critique identify obligations the checker cannot infer. Track previous evidence when reopening a row. Do not use line numbers in stable keys. Each checked invariant aspect names actual evidence or blocker, including successful controls and negative searches.
