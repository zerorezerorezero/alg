/-!
# Week 14：用 Lean 4 直接做 Lambda Calculus

這個檔案「不是」λ-calculus 直譯器：
沒有 AST、沒有 parser、沒有 substitution 函式。

Lean 本身就是一個以 lambda calculus 為基礎的語言：

* `fun x => body` 就是 λ abstraction
* `f a` 就是 application
* β-reduction 由 Lean 的 kernel / evaluator 直接完成
* `rfl` 可以證明 β/α/δ/η 造成的 definitional equality
* `#reduce` 會把項正規化（normalize）
* `#eval` 會把項編譯後執行

所以我們直接用 Lean 的函數來「重做」Church encoding。
-/

namespace Week14

/-! ## 1. Lean 內建的 λ：abstraction、application、β-reduction -/

-- `fun x => x` 就是 λx.x
#check (fun (x : Nat) => x)

-- 直接套用：β-reduction 由 Lean 自己做
#check (fun x : Nat => x) 42

-- `rfl` 的意思是「兩邊在定義上相等」。
-- 這裡不是用某個 `eval` 函式算出來的，而是 Lean 內建的 β/δ/α 規則直接判定。
example : (fun x : Nat => x) 42 = 42 := rfl
example : (fun x : Nat => x + 1) 41 = 42 := rfl
example : (fun x : Nat => fun y : Nat => x + y) 3 4 = 7 := rfl

-- α-equivalence：改參數名字不影響結果
example : (fun x : Nat => x + 1) = (fun y : Nat => y + 1) := rfl

-- η-equivalence：`fun x => f x` 和 `f` 在定義上相同
example : (fun x : Nat => Nat.succ x) = Nat.succ := rfl

-- `#reduce` 會把項正規化成最簡形式
#reduce (fun x : Nat => x + 1) 41
-- 預期輸出：42

/-! ## 2. Church Booleans

`true` 和 `false` 都只是「從兩個東西裡選一個」的函數：

* `true  = λx y. x`
* `false = λx y. y`
-/

def CBool := (α : Type) → α → α → α

def ctrue : CBool := fun _α x _ => x
def cfalse : CBool := fun _α _ y => y

-- NOT：把兩個分支反過來
def cnot (b : CBool) : CBool :=
  fun α x y => b α y x

-- AND：如果 p 為真，答案就是 q；否則就是 false
def cand (p q : CBool) : CBool :=
  fun α x y => p α (q α x y) y

-- OR：如果 p 為真就是 true；否則答案就是 q
def cor (p q : CBool) : CBool :=
  fun α x y => p α x (q α x y)

-- if 就只是把布林值套用到兩個分支上
def cif (b : CBool) (α : Type) (x y : α) : α :=
  b α x y

-- 把 Church Boolean 轉成 Lean 的 Bool，方便用 `#eval` 觀察
def toBool (b : CBool) : Bool :=
  b Bool true false

#eval toBool ctrue                 -- true
#eval toBool cfalse                -- false
#eval toBool (cnot ctrue)          -- false
#eval toBool (cand ctrue cfalse)   -- false
#eval toBool (cor cfalse ctrue)    -- true

#eval cif ctrue Nat 10 20          -- 10
#eval cif cfalse Nat 10 20         -- 20

example : toBool (cnot ctrue) = false := rfl
example : toBool (cand ctrue cfalse) = false := rfl
example : toBool (cor cfalse ctrue) = true := rfl

/-! ## 3. Church Numerals

Church numeral `n` 是「把 f 套用 n 次」的函數：

* `0 = λf x. x`
* `1 = λf x. f x`
* `2 = λf x. f (f x)`
* `n = λf x. f (f (... (f x)))`

Lean 有型別，所以 `n` 必須明確知道要在哪個型別 `α` 上套用。
-/

def CNat := (α : Type) → (α → α) → α → α

def c0 : CNat := fun _α _ x => x
def c1 : CNat := fun _α f x => f x
def c2 : CNat := fun _α f x => f (f x)
def c3 : CNat := fun _α f x => f (f (f x))

-- SUCC n = λf x. f (n f x)
def csucc (n : CNat) : CNat :=
  fun α f x => f (n α f x)

-- ADD m n = λf x. m f (n f x)
def cadd (m n : CNat) : CNat :=
  fun α f x => m α f (n α f x)

-- MUL m n = λf x. m (n f) x
def cmul (m n : CNat) : CNat :=
  fun α f x => m α (n α f) x

-- POW b e = b^e
--
-- 在無型別 λ-calculus 裡可以寫成 `e b`：
-- e 把「套用 b 次」這個動作再重複 e 次。
-- Lean 需要在型別 `α → α` 上實例化 e。
def cpow (b e : CNat) : CNat :=
  fun α f x => e (α → α) (b α) f x

-- Church numeral -> Nat
def toNat (n : CNat) : Nat :=
  n Nat (fun k => k + 1) 0

#eval toNat c0                 -- 0
#eval toNat (csucc c2)         -- 3
#eval toNat (cadd c2 c3)       -- 5
#eval toNat (cmul c2 c3)       -- 6
#eval toNat (cpow c2 c3)       -- 8

example : toNat (cadd c2 c3) = 5 := rfl
example : toNat (cmul c2 c3) = 6 := rfl
example : toNat (cpow c2 c3) = 8 := rfl

-- predecessor 是 Church encoding 的經典難題。
--
-- 無型別 λ-calculus 常寫成：
--   pred n = λf x. n (λg h. h (g f)) (λu. x) (λu. u)
--
-- 但這個寫法直接搬進 Lean 會卡在型別：`g f` 的型別對不上。
-- 比較容易型別化的版本是用「pair」往前平移：
--
--   pred n = λf x. fst (n (λp. pair (snd p) (f (snd p))) (pair x x))
--
-- 從 (x, x) 開始，每走一步就變成 (上一個第二項, f(上一個第二項))。
-- 走 n 步之後，第一個分量正好是 f 套用 n-1 次的結果。
--
-- 注意：下面第 4 節的一般 Church pair 是 Type 1，
-- 不能拿來實例化 CNat；所以這裡先用 α 專用、住在 Type 0 的 pair。
def CPairα (α : Type) :=
  (α → α → α) → α

def cpairα {α : Type} (x y : α) : CPairα α :=
  fun f => f x y

def cfstα {α : Type} (p : CPairα α) : α :=
  p (fun x _ => x)

def csndα {α : Type} (p : CPairα α) : α :=
  p (fun _ y => y)

def cpred (n : CNat) : CNat :=
  fun α f x =>
    cfstα
      (n (CPairα α)
        (fun p => cpairα (csndα p) (f (csndα p)))
        (cpairα x x))

#eval toNat (cpred c0)          -- 0
#eval toNat (cpred (csucc c0))  -- 0
#eval toNat (cpred c3)          -- 2

example : toNat (cpred c3) = 2 := rfl

/-! ## 4. Church Pairs

Pair 就是把「兩個值」交給一個消費者函數：

* `pair x y = λf. f x y`
* `fst p = p (λx y. x)`
* `snd p = p (λx y. y)`
-/

def CPair (a b : Type) :=
  (α : Type) → (a → b → α) → α

def cpair {a b : Type} (x : a) (y : b) : CPair a b :=
  fun _ f => f x y

def cfst {a b : Type} (p : CPair a b) : a :=
  p a (fun x _ => x)

def csnd {a b : Type} (p : CPair a b) : b :=
  p b (fun _ y => y)

#eval cfst (cpair 3 4)  -- 3
#eval csnd (cpair 3 4)  -- 4

example : cfst (cpair 3 4) = 3 := rfl
example : csnd (cpair 3 4) = 4 := rfl

/-! ## 5. Church Lists

List 就是 fold：

* `nil = λcons nil. nil`
* `cons x xs = λcons nil. cons x (xs cons nil)`
* `append xs ys = λcons nil. xs cons (ys cons nil)`
-/

def CList (a : Type) :=
  (α : Type) → (a → α → α) → α → α

def cnil {a : Type} : CList a :=
  fun _ _ nil => nil

def ccons {a : Type} (x : a) (xs : CList a) : CList a :=
  fun _ cons nil => cons x (xs _ cons nil)

def cappend {a : Type} (xs ys : CList a) : CList a :=
  fun _ cons nil => xs _ cons (ys _ cons nil)

def ctoList {a : Type} (xs : CList a) : List a :=
  xs (List a) (fun x acc => x :: acc) []

def sample : CList Nat :=
  ccons 1 (ccons 2 (ccons 3 cnil))

#eval ctoList sample
#eval ctoList (cappend sample (ccons 4 cnil))

example : ctoList sample = [1, 2, 3] := rfl
example : ctoList (cappend sample (ccons 4 cnil)) = [1, 2, 3, 4] := rfl

/-! ## 6. 組合子 SKI

* `I x = x`
* `K x y = x`
* `S x y z = x z (y z)`

在無型別 λ-calculus 裡有 `S K K = I`。
Lean 是強型別，所以下面要明確標出型別參數。
-/

def I {α : Type} (x : α) : α := x

def K (α β : Type) (x : α) (_ : β) : α := x

def S (α β γ : Type)
    (x : α → β → γ) (y : α → β) (z : α) : γ :=
  x z (y z)

#check I 5
#check K Nat Nat 5 99

-- 這裡把 S 的 β 設成 `Nat → Nat`，兩個 K 才能接得起來
#check S Nat (Nat → Nat) Nat (K Nat (Nat → Nat)) (K Nat Nat)

example :
    S Nat (Nat → Nat) Nat (K Nat (Nat → Nat)) (K Nat Nat) 7 = 7 := rfl

/-! ## 7. 遞迴：Y combinator vs. Lean 的終止檢查

在無型別 λ-calculus 裡，Y 可以寫成：

`Y = λf. (λx. f (x x)) (λx. f (x x))`

但 Lean 是有型別的系統。`x x` 需要 x 的型別等於「作用在自己身上的函數」，
這會造成無限型別，所以 Lean 不接受：

```
def omega := (fun x => x x) (fun x => x x)   -- 無法通過型別檢查
```

Lean 的「安全」版本是結構遞迴（structural recursion）：
-/

def fact : Nat → Nat
  | 0 => 1
  | n + 1 => (n + 1) * fact n

#eval fact 5  -- 120

-- 如果只是想「玩」一般遞迴，可以用 partial（Lean 不保證它會終止）。
-- partial 的傳回型別必須是 inhabited，所以這裡要求 `[Nonempty β]`。
--
-- 這個版本是「給函數用的 fixpoint」：
-- Y f = f (Y f)，但用 `fun x => ...` 延後展開，避免呼叫前就無窮遞迴。
partial def Y (α β : Type) [Nonempty β]
    (f : (α → β) → α → β) : α → β :=
  fun x => f (Y α β f) x

def factStep (self : Nat → Nat) (n : Nat) : Nat :=
  if n = 0 then 1 else n * self (n - 1)

#eval Y Nat Nat factStep 5  -- 120

/-! ## 8. 小結

* `fun x => ...` 是 Lean 的 λ abstraction。
* `f a` 是 application；β-reduction 是 Lean 定義相等的一部分。
* `rfl` 可以直接證明 `(fun x => x + 1) 41 = 42`。
* Church encoding 全部都可以用 Lean 函數直接寫，不需要直譯器。
* 代價是 Lean 有型別、要求終止；無型別的 `x x` 與 Y 需要 `partial`
  或改用結構遞迴。
-/

end Week14
