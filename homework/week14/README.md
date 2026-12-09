# Week 14：用 Lean 4 直接做 Lambda Calculus

# 使用Opencode完成

> 這份作業**不是** λ-calculus 直譯器。
>
> 沒有 `Term`/AST、沒有 parser、沒有自己寫的 substitution、沒有 `eval` 函式。
> 我們直接使用 Lean 4 的 `fun x => ...`，讓 Lean 自己做 β-reduction。

| 檔案 | 內容 |
|------|------|
| `LambdaCalculus.lean` | 全部範例：λ、Church Boolean／Numeral／Pair／List、SKI、Y |
| `lean-toolchain` | 指定使用 Lean 4 stable（`leanprover/lean4:stable`） |
| `README.md` | 本文件：使用方式與原理說明 |

---

## 1. 怎麼執行

### 1.1 安裝 Lean 4（推薦：VS Code）

1. 安裝 [VS Code](https://code.visualstudio.com/)。
2. 在 VS Code 的擴充功能市集搜尋並安裝 **Lean 4**（`leanprover.lean4`）。
3. 用 VS Code 開啟這個 `week14` 資料夾，再打開 `LambdaCalculus.lean`。
4. 依照擴充功能的 Setup Guide 安裝 Lean toolchain。
5. 打開 InfoView（`Lean 4: Show Info View`），就可以看到 `#check`、`#reduce`、`#eval` 的結果。

### 1.2 安裝 Lean 4（命令列：elan）

Linux / macOS：

```bash
curl https://elan.lean-lang.org/elan-init.sh -sSf | sh
source "$HOME/.elan/env"
```

Windows（PowerShell 7.4 以上，或 Command Prompt）：

```powershell
curl.exe -O --location https://elan.lean-lang.org/elan-init.ps1
powershell -ExecutionPolicy Bypass -f elan-init.ps1
Remove-Item elan-init.ps1
```

安裝完成後重新開一個終端機，確認：

```bash
lean --version
```

應該會看到類似 `Lean (version 4.x.x, ...)` 的訊息。

### 1.3 執行本檔

在 `homework/week14` 資料夾底下：

```bash
lean LambdaCalculus.lean
```

`lean` 會依序處理檔案中的命令，並把 `#check`、`#reduce`、`#eval` 的結果印到終端機。
如果沒有錯誤，代表所有 `example ... := rfl` 都通過了。

> `lean-toolchain` 內容是 `leanprover/lean4:stable`。
> 第一次執行時 elan 會自動下載對應的 Lean；如果不想用 stable，可以改成你已安裝的版本，
> 或直接刪掉這個檔案讓 elan 使用預設 toolchain。

---

## 2. 一句話：Lean 本身就是 λ-calculus

Lean 的底層是 **dependent type theory**，而它的核心計算規則就是 λ-calculus 的規則：

| λ-calculus | Lean 4 寫法 |
|------------|-------------|
| 抽象 abstraction，`λx. M` | `fun x => M` |
| 應用 application，`M N` | `M N` |
| β-reduction，`(λx. M) N → M[x := N]` | Lean 自動做 |
| α-equivalence，`λx. x ≡ λy. y` | Lean 自動做 |
| η-equivalence，`λx. f x ≡ f` | Lean 自動做 |
| δ-reduction，展開定義 | Lean 自動做 |

所以下面這些都不用自己算：

```lean
example : (fun x : Nat => x) 42 = 42 := rfl
example : (fun x : Nat => x + 1) 41 = 42 := rfl
example : (fun x : Nat => fun y : Nat => x + y) 3 4 = 7 := rfl
```

`rfl` 的意思是「左邊和右邊在**定義上相等**（definitionally equal）」。
Lean 在檢查 `rfl` 時，會用 β/δ/α/η 規則把兩邊化簡到同一個形式。
這不是我們寫的直譯器，而是 Lean kernel 本來就有的能力。

### 2.1 三種「看 Lean 算東西」的方式

| 指令 | 做什麼 | 會不會執行編譯後的程式 |
|------|--------|------------------------|
| `rfl` | 證明兩邊 definitionally equal | 不會，這是 kernel 的判斷 |
| `#reduce e` | 把 `e` 正規化成最簡形式 | 不會，使用 kernel 化簡 |
| `#eval e` | 把 `e` 編譯後執行，印出結果 | 會 |

例如：

```lean
#reduce (fun x : Nat => x + 1) 41
-- 42

#eval toNat (cadd c2 c3)
-- 5
```

### 2.2 為什麼這不是「寫一個直譯器」

| 項目 | week6 的 Python 直譯器 | 本檔 |
|------|------------------------|------|
| 語法樹 | 自己定義 `Term`/`Abs`/`App` | 沒有，直接寫 Lean 函數 |
| parser | 自己寫 tokenizer/parser | 沒有，Lean 自己 parse |
| β-reduction | 自己寫 substitution、處理變數捕捉 | Lean kernel 直接做 |
| α-conversion | 自己寫 rename/shift | Lean 自動處理 |
| 執行方式 | Python 的 `eval`/`reduce` | `#reduce` 或 `#eval` |
| 型別 | 無型別（untyped） | 有型別（dependent types） |

一句話：**我們不是「用 Lean 寫 λ-calculus 直譯器」，而是「直接用 Lean 當 λ-calculus 的計算引擎」。**

---

## 3. Church encoding：資料就是函數

λ-calculus 沒有內建的數字、布林、pair、list。
所有東西都要用函數「編碼」出來，這叫 **Church encoding**。

### 3.1 Church Booleans

```lean
def CBool := (α : Type) → α → α → α

def ctrue  : CBool := fun _α x _ => x   -- λx y. x
def cfalse : CBool := fun _α _ y => y   -- λx y. y
```

`true` 和 `false` 的差別只有「選第一個」還是「選第二個」。

搭配：

```lean
def cnot (b : CBool) : CBool :=
  fun α x y => b α y x

def cand (p q : CBool) : CBool :=
  fun α x y => p α (q α x y) y

def cor (p q : CBool) : CBool :=
  fun α x y => p α x (q α x y)
```

`if` 也不用特別的語法，只要把布林值套到兩個分支：

```lean
def cif (b : CBool) (α : Type) (x y : α) : α :=
  b α x y
```

手動 reduction 長這樣：

```text
cand ctrue cfalse
= (λp q. λx y. p (q x y) y) ctrue cfalse
→ λx y. ctrue (cfalse x y) y
→ λx y. cfalse x y
→ λx y. y
= cfalse
```

所以 Lean 可以直接證明：

```lean
example : toBool (cand ctrue cfalse) = false := rfl
```

> `toBool` 只是為了用 `#eval` 印出 `true`/`false` 的「觀察函式」，
> 它不是 Church encoding 的一部分。

### 3.2 Church Numerals

Church numeral `n` 是「把 `f` 套用 `n` 次」的函數：

```lean
def CNat := (α : Type) → (α → α) → α → α

def c0 : CNat := fun _α _ x => x
def c1 : CNat := fun _α f x => f x
def c2 : CNat := fun _α f x => f (f x)
def c3 : CNat := fun _α f x => f (f (f x))
```

加法、乘法、次方：

```lean
def csucc (n : CNat) : CNat :=
  fun α f x => f (n α f x)

def cadd (m n : CNat) : CNat :=
  fun α f x => m α f (n α f x)

def cmul (m n : CNat) : CNat :=
  fun α f x => m α (n α f) x

def cpow (b e : CNat) : CNat :=
  fun α f x => e (α → α) (b α) f x
```

以 `cadd c2 c3` 為例：

```text
cadd c2 c3
= λf x. c2 f (c3 f x)
= λf x. f (f (f (f (f x))))
= c5
```

所以：

```lean
example : toNat (cadd c2 c3) = 5 := rfl
example : toNat (cmul c2 c3) = 6 := rfl
example : toNat (cpow c2 c3) = 8 := rfl
```

**前置函數（predecessor）** 是 Church numeral 的經典難題。
無型別 λ-calculus 常寫成：

```text
pred n = λf x. n (λg h. h (g f)) (λu. x) (λu. u)
```

但這個寫法直接搬進 Lean 會卡在型別：`g f` 的型別對不上。
比較容易型別化的版本是用「pair」往前平移：

```text
pred n = λf x. fst (n (λp. pair (snd p) (f (snd p))) (pair x x))
```

從 `(x, x)` 開始，每走一步就變成 `(上一個第二項, f(上一個第二項))`：

```text
(x, x)
→ (x, f x)
→ (f x, f (f x))
→ (f (f x), f (f (f x)))
→ ...
```

走 `n` 步之後，第一個分量正好是 `f` 套用 `n-1` 次的結果。
程式裡的定義是：

```lean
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
```

`cpred c3` 會得到 `c2`。

### 3.3 Church Pairs

Pair 就是把兩個值交給一個消費者函數：

```lean
def CPair (a b : Type) :=
  (α : Type) → (a → b → α) → α

def cpair {a b : Type} (x : a) (y : b) : CPair a b :=
  fun _ f => f x y

def cfst {a b : Type} (p : CPair a b) : a :=
  p a (fun x _ => x)

def csnd {a b : Type} (p : CPair a b) : b :=
  p b (fun _ y => y)
```

`cfst (cpair 3 4)` 化簡後就是 `3`。

### 3.4 Church Lists

List 就是 fold：

```lean
def CList (a : Type) :=
  (α : Type) → (a → α → α) → α → α

def cnil {a : Type} : CList a :=
  fun _ _ nil => nil

def ccons {a : Type} (x : a) (xs : CList a) : CList a :=
  fun _ cons nil => cons x (xs _ cons nil)

def cappend {a : Type} (xs ys : CList a) : CList a :=
  fun _ cons nil => xs _ cons (ys _ cons nil)
```

`ctoList` 只是把 Church list 轉成 Lean 的 `List` 方便觀察：

```lean
def ctoList {a : Type} (xs : CList a) : List a :=
  xs (List a) (fun x acc => x :: acc) []
```

---

## 4. 組合子 SKI

SKI 是另一個「只用函數就能表達計算」的經典系統：

```lean
def I {α : Type} (x : α) : α := x
def K (α β : Type) (x : α) (_ : β) : α := x
def S (α β γ : Type)
    (x : α → β → γ) (y : α → β) (z : α) : γ :=
  x z (y z)
```

在無型別 λ-calculus 裡有 `S K K = I`。
Lean 是強型別，`K` 的兩個型別參數必須明確給定，所以程式裡寫成：

```lean
S Nat (Nat → Nat) Nat (K Nat (Nat → Nat)) (K Nat Nat) 7 = 7
```

---

## 5. 遞迴與 Y combinator：Lean 的型別限制

在無型別 λ-calculus 裡，Y combinator 是：

```text
Y = λf. (λx. f (x x)) (λx. f (x x))
```

但 Lean 是有型別的系統。`x x` 要求 `x` 的型別等於「接受自己的函數」，
這會造成無限型別，所以下面這行**無法通過型別檢查**：

```lean
-- def omega := (fun x => x x) (fun x => x x)
```

Lean 的「安全」做法是**結構遞迴**，編譯器會檢查每次遞迴都往子結構走：

```lean
def fact : Nat → Nat
  | 0 => 1
  | n + 1 => (n + 1) * fact n
```

如果只是想「玩」一般遞迴，可以用 `partial`。
`partial` 不要求終止證明，但 Lean 會把它當成不透明的常數，不能拿來做證明：

```lean
partial def Y (α β : Type) [Nonempty β]
    (f : (α → β) → α → β) : α → β :=
  fun x => f (Y α β f) x
```

這裡用 `fun x => ...` 把展開延後，避免在還沒有參數時就無窮遞迴。
`partial` 的傳回型別必須是 inhabited，所以需要 `[Nonempty β]`。

```lean
#eval Y Nat Nat factStep 5  -- 120
```

> `#reduce` 不會展開 `partial` 定義（kernel 把它視為 opaque）；
> `#eval` 則會編譯後真正執行。

---

## 6. Lean 的 predicativity：為什麼有些 Church encoding 比較難組合

這一點是 Lean 和無型別 λ-calculus 最大的差別之一。

本檔的定義：

```lean
def CBool := (α : Type) → α → α → α
def CNat  := (α : Type) → (α → α) → α → α
```

因為它們對 `α : Type` 做量化，所以 `CBool` 和 `CNat` 本身的型別是 `Type 1`，不是 `Type 0`。
Lean 的 `Type` 是 **predicative**（除了 `Prop` 之外），所以 `CNat` 只能實例化在 `Nat`、`Bool`、
`List Nat` 這些 `Type 0` 的型別上，不能直接實例化在 `CBool` 或 `CNat` 上。

這會影響某些組合，例如：

```lean
-- 直覺上會寫：isZero n = n (fun _ => cfalse) ctrue
-- 但這需要把 CNat 實例化在 CBool 上，而 CBool : Type 1，所以不行。
```

同理，`csub m n = n CNat cpred m` 也需要把 `n` 實例化在 `CNat` 上，
需要 universe lifting 或把 `CNat` 寫成 universe-polymorphic。
本檔為了讓程式簡潔，只保留 `cpred`，沒有實作 `csub`。

這不是 bug，而是 **Lean 比無型別 λ-calculus 更嚴格** 的地方：
型別讓程式更安全，但也讓某些「什麼都能套用」的寫法需要更多型別標註。

---

## 7. 預期結果

執行 `lean LambdaCalculus.lean` 後，重點輸出如下
（`#check` 的型別訊息會穿插其中，這裡只列出數值）：

| 表達式 | 結果 |
|--------|------|
| `toBool ctrue` | `true` |
| `toBool cfalse` | `false` |
| `toBool (cnot ctrue)` | `false` |
| `toBool (cand ctrue cfalse)` | `false` |
| `toBool (cor cfalse ctrue)` | `true` |
| `cif ctrue Nat 10 20` | `10` |
| `cif cfalse Nat 10 20` | `20` |
| `toNat c0` | `0` |
| `toNat (csucc c2)` | `3` |
| `toNat (cadd c2 c3)` | `5` |
| `toNat (cmul c2 c3)` | `6` |
| `toNat (cpow c2 c3)` | `8` |
| `toNat (cpred c0)` | `0` |
| `toNat (cpred (csucc c0))` | `0` |
| `toNat (cpred c3)` | `2` |
| `cfst (cpair 3 4)` | `3` |
| `csnd (cpair 3 4)` | `4` |
| `ctoList sample` | `[1, 2, 3]` |
| `ctoList (cappend sample (ccons 4 cnil))` | `[1, 2, 3, 4]` |
| `fact 5` | `120` |
| `Y Nat Nat factStep 5` | `120` |

如果所有 `example ... := rfl` 都沒有紅線，代表 β-reduction 的結果都正確。

---

## 8. 常見問題

### Q1：為什麼 `rfl` 可以證明 `(fun x => x + 1) 41 = 42`？

因為 `rfl` 不是「猜答案」，它是在檢查兩邊是否 **definitionally equal**。
Lean 會做 β-reduction：`(fun x => x + 1) 41` 化簡成 `41 + 1`，
而 `Nat` 的具體加法又會化簡成 `42`，所以兩邊定義上相等。

### Q2：`rfl`、`#reduce`、`#eval` 有什麼不同？

- `rfl`：在 kernel 裡證明兩個 term 定義上相等。
- `#reduce`：用 kernel 把 term 正規化，印出最簡形式。
- `#eval`：把 term 編譯成機器碼後執行，印出結果。

`#eval` 可以執行 `partial` 函數；`#reduce` 不行，因為 `partial` 對 kernel 是 opaque 的。

### Q3：為什麼不直接寫一個 `Term`  inductive 和 `eval`？

因為那就變成「用 Lean 寫一個 λ-calculus 直譯器」了。
本作業的重點是：**Lean 本身就是 λ-calculus 的實作**，直接寫 `fun x => ...` 就好。
（想比較的話，可以看 `homework/week6/hw6.py`，那裡才是直譯器。）

### Q4：為什麼 `csub` 沒有實作？

`csub m n = n PRED m` 需要把 Church numeral `n` 實例化在 `CNat` 上，
但 `CNat : Type 1`，而 `CNat` 的參數要求 `α : Type`（`Type 0`）。
這需要 universe lifting。為了不讓範例太複雜，本檔只保留 `cpred`。
這是很好的進階練習。

### Q5：`CBool` 和 Lean 內建的 `Bool` 有什麼不同？

`Bool` 是 Lean 的 inductive type，有 `true`/`false` 兩個建構子。
`CBool` 是 Church encoding，本質上是函數 `(α : Type) → α → α → α`。
兩者「行為」類似，但 `CBool` 完全是用函數編碼出來的。
`toBool` 只是把 Church Boolean 轉成 `Bool` 方便觀察。

### Q6：為什麼 `Y` 要用 `partial`？

因為 Lean 的 total 定義要求終止證明，而一般 Y combinator 不保證終止。
`partial` 讓 Lean 接受這個定義，但它會變成 opaque constant，不能用來證明定理。
正式寫程式時，優先用結構遞迴或 well-founded recursion。

---

## 9. 練習

1. 用 `cpred` 定義 `csub`。提示：先查 Lean 的 universe polymorphism，
   或把 `CNat` 改成 `CNat.{u}`，再處理 `n` 的 universe。
2. 定義 `cisZero : CNat → CBool`。提示：這也是 predicativity 的練習。
3. 定義 `clength : CList a → CNat`。
4. 定義 `cmap (f : a → b) : CList a → CList b`。
5. 用 `Y` 定義 Fibonacci：
   ```lean
   def fibStep (self : Nat → Nat) (n : Nat) : Nat := ...
   #eval Y Nat Nat fibStep 10
   ```
6. 證明 `cadd c2 c3` 和 `cadd c3 c2` 在定義上相等（試試 `rfl`）。
7. 把 `cand`/`cor` 改寫成只用 `cif` 和 `cnot` 的版本。

---

## 10. 參考資料

- [Lean 4 Language Reference](https://lean-lang.org/doc/reference/latest/)
- [Theorem Proving in Lean 4](https://lean-lang.org/theorem_proving_in_lean4/)
- [Lean 4 官方網站 / Install](https://lean-lang.org/install/)
- [Church encoding (Wikipedia)](https://en.wikipedia.org/wiki/Church_encoding)
- Henk Barendregt, *The Lambda Calculus: Its Syntax and Semantics*
- Rob Nederpelt & Herman Geuvers, *Type Theory and Formal Proof*
- 本課程 week6 的 λ-calculus 直譯器：`../week6/hw6.py`
