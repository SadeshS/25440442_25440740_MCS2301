# if condition is an int
# expect ast: (if 1 2 3)
# expect check: TYPE ERROR: if condition must be bool, got int
if 1 then 2 else 3
