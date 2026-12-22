# max and unary minus inside a function body and after a binary minus
# expect ast: (let x 3 (fun f n (max (* n 2) (+ (neg (^ n 2)) 20)) (- (call f x) (* (neg (^ 2 2)) 3))))
# expect check: OK
# expect static: 23
# expect dynamic: 23
let x = 3 in
let fun f(n) = max(n * 2, - n ^ 2 + 20) in
f(x) - - 2 ^ 2 * 3
