# Construct A sentence: max(e1, e2) is an atom, so * applies to its result
# expect ast: (* (max (+ 1 2) 3) 2)
# expect check: OK
# expect static: 6
# expect dynamic: 6
max(1 + 2, 3) * 2
