# g reads a from its definition (static) or from the call (dynamic)
# expect ast: (let a 2 (fun g b (* a b) (let a 50 (call g 3))))
# expect check: OK
# expect static: 6
# expect dynamic: 150
let a = 2 in
let fun g(b) = a * b in
let a = 50 in
g(3)
