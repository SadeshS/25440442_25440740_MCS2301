# two calls in one expression, same shadowing idea
# expect ast: (let base 5 (fun bump n (+ base n) (let base 100 (* (call bump 1) (call bump 2)))))
# expect check: OK
# expect static: 42
# expect dynamic: 10302
let base = 5 in
let fun bump(n) = base + n in
let base = 100 in
bump(1) * bump(2)
