# bool passed to a function that takes an int
# expect ast: (fun f x (+ x 1) (call f true))
# expect check: TYPE ERROR: function 'f' expects an int argument, got bool
let fun f(x) = x + 1 in f(true)
