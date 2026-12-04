/-!
第 13 週作業：使用 AI 與 minilib 學習 Lean 數學證明

一、學習目標
本作業透過 Lean 4 的定理宣告、邏輯連接詞、自然數運算及證明策略，
練習將數學敘述轉換成可由系統檢查的形式化證明。

二、學習方式
1. 先以自然語言理解欲證明的數學性質。
2. 將命題寫成 Lean 的 theorem 或 example。
3. 使用 intro、constructor、exact、apply、simp 等證明策略完成證明。
4. 透過 Lean 核心型別檢查器確認證明項是否符合定理型別。

本檔案採用 Lean 4 核心語法，內容可獨立檢查；學習時可搭配 minilib
中的範例與說明閱讀。此檔案不假設特定 minilib 套件版本或未確認的模組名稱。

三、形式化證明實作
-/

-- 1. 命題邏輯：合取交換律
-- 數學意義：若 P 且 Q 成立，則 Q 且 P 也成立，反向亦同。
theorem and_commutative (P Q : Prop) : P ∧ Q ↔ Q ∧ P := by
  constructor
  · intro h
    exact And.intro h.right h.left
  · intro h
    exact And.intro h.right h.left

-- 2. 命題邏輯：析取交換律
theorem or_commutative (P Q : Prop) : P ∨ Q ↔ Q ∨ P := by
  constructor
  · intro h
    cases h with
    | inl hp => exact Or.inr hp
    | inr hq => exact Or.inl hq
  · intro h
    cases h with
    | inl hq => exact Or.inr hq
    | inr hp => exact Or.inl hp

-- 3. 命題邏輯：雙重否定（由命題可推出其雙重否定）
theorem imply_double_negation (P : Prop) : P → ¬¬P := by
  intro hp
  intro hnot
  exact hnot hp

-- 4. 自然數加法：零是右單位元
theorem add_zero_example (n : Nat) : n + 0 = n := by
  exact Nat.add_zero n

-- 5. 自然數加法：零是左單位元
theorem zero_add_example (n : Nat) : 0 + n = n := by
  exact Nat.zero_add n

-- 6. 自然數加法：交換律
theorem add_comm_example (m n : Nat) : m + n = n + m := by
  exact Nat.add_comm m n

-- 7. 自然數加法：結合律
theorem add_assoc_example (a b c : Nat) : (a + b) + c = a + (b + c) := by
  exact Nat.add_assoc a b c

-- 8. 自然數乘法對加法的分配律
theorem mul_add_example (a b c : Nat) : a * (b + c) = a * b + a * c := by
  exact Nat.mul_add a b c

-- 9. 使用 simp 簡化含有零的算式
example (n : Nat) : n + 0 + 0 = n := by
  simp

-- 10. 使用 constructor 與 intro 證明雙向蘊含
theorem implication_transitivity (P Q R : Prop)
    (hpq : P → Q) (hqr : Q → R) : P → R := by
  intro hp
  apply hqr
  apply hpq
  exact hp

/-!
四、使用到的 Lean 證明策略

• intro：將前提或全稱量化變數引入目前的證明目標。
• constructor：將「且」或「若且唯若」等結構拆成子目標。
• exact：提供一個型別完全符合目前目標的證明。
• apply：利用已知定理或函數，將目前目標轉換成需要證明的前提。
• cases：依照析取命題的不同情況分別進行證明。
• simp：使用 Lean 的簡化規則化簡表達式。

五、學習心得與反思
透過本次練習，我理解 Lean 並不是單純將數學答案寫成程式，而是必須
提供符合命題型別的證明。自然語言中的「交換律」、「結合律」與邏輯
推論，都能轉換成 Lean 可檢查的定理。

AI 在學習過程中可以協助解釋語法、提供證明方向，以及指出證明策略
的用途；但 AI 產生的程式仍需要交由 Lean 檢查，不能只因為文字看起來
合理就認定證明正確。這次練習也讓我熟悉由目標拆解子目標、逐步完成
形式化證明的方式。

六、結論
本作業完成命題邏輯與自然數運算共十項 Lean 證明練習，涵蓋合取、析取、
否定、蘊含、加法與乘法性質。透過 Lean 的型別檢查，可以確認每個證明
是否符合所宣告的定理，進一步體會形式化數學證明的嚴謹性。
-/
