# Mandatory sweep: obvious defects

Check normal workflows before exotic ones. Wrong variable/argument, swapped units, inverted condition, last item omitted, empty result mistaken for success, wrong default, ignored return, forgotten await, stale flag, branch missing return, off-by-one, typo in config key, incorrect status, misleading logs, wrong error message. Compare repeated nearby code with intended contract, not mere style. Test ordinary input plus zero/one/max. Trace validation and cleanup before reporting; a simple bug deserves the same evidence as a complex one.
