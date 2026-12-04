<<<<<<< HEAD
# Week 13 Assignment: Learning Lean Mathematical Proofs with AI and minilib
=======
第 13 週作業：使用 AI 與 minilib 學習 Lean 數學證明
>>>>>>> cc7b49dc4d934ad711bc15dc9d0131ee398d2367

## 1. Learning Objectives

This assignment uses **Lean 4** to study formal mathematical proofs through theorem declarations, logical connectives, natural number arithmetic, and proof tactics.

The main learning objectives are:

<<<<<<< HEAD
- Understand how to declare theorems in Lean 4.
- Convert mathematical statements into formal propositions.
- Practice logical connectives and mathematical operations.
- Apply different proof tactics to construct formal proofs.
- Understand how Lean's type checker verifies mathematical proofs.
=======
三、形式化證明實作
>>>>>>> cc7b49dc4d934ad711bc15dc9d0131ee398d2367

## 2. Learning Method

The learning process follows four main steps:

1. **Understand the mathematical property:** First, understand the mathematical statement in natural language.
2. **Formalize the proposition:** Express the mathematical statement using Lean's `theorem` or `example`.
3. **Construct the proof:** Use tactics such as `intro`, `constructor`, `exact`, `apply`, and `simp` to complete the proof.
4. **Verify the proof:** Use Lean 4's core type checker to confirm that the proof satisfies the declared theorem.

This assignment uses standard **Lean 4 core syntax**. The code can be checked independently, while minilib examples and explanations can be used as supplementary learning materials. No specific minilib package version or unverified module name is assumed.

## 3. Formal Proof Implementation

This section presents **10 formal proof exercises** covering propositional logic and natural number arithmetic.

### 3.1 Propositional Logic: Conjunction Commutativity

**Mathematical concept:**

If P and Q are both true, then Q and P are also true, and vice versa.

```lean
theorem and_commutative (P Q : Prop) : P ∧ Q ↔ Q ∧ P := by
  constructor
  · intro h
    exact And.intro h.right h.left
  · intro h
    exact And.intro h.right h.left
```

**Explanation:**

- `constructor` separates the equivalence into two directions.
- `intro` introduces the assumption.
- `And.intro` constructs a conjunction using the two available proofs.

### 3.2 Propositional Logic: Disjunction Commutativity

**Mathematical concept:**

If P or Q is true, then Q or P is also true, and vice versa.

```lean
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
```

**Explanation:**

- `cases` handles the two possible cases of a disjunction.
- `Or.inl` and `Or.inr` construct the corresponding logical alternatives.

### 3.3 Double Negation

**Mathematical concept:**

A proposition implies its double negation.

```lean
theorem imply_double_negation (P : Prop) : P → ¬¬P := by
  intro hp
  intro hnot
  exact hnot hp
```

**Explanation:**

The proof assumes P and then assumes that P is false. These assumptions produce a contradiction, establishing the double negation.

### 3.4 Natural Number Addition: Right Identity

**Mathematical concept:**

Adding zero to the right of a natural number does not change its value.

```lean
theorem add_zero_example (n : Nat) : n + 0 = n := by
  exact Nat.add_zero n
```

### 3.5 Natural Number Addition: Left Identity

**Mathematical concept:**

Adding zero to the left of a natural number does not change its value.

```lean
theorem zero_add_example (n : Nat) : 0 + n = n := by
  exact Nat.zero_add n
```

### 3.6 Natural Number Addition: Commutativity

**Mathematical concept:**

Changing the order of two natural numbers does not change their sum.

```lean
theorem add_comm_example (m n : Nat) : m + n = n + m := by
  exact Nat.add_comm m n
```

### 3.7 Natural Number Addition: Associativity

**Mathematical concept:**

Changing the grouping of natural number addition does not change the result.

```lean
theorem add_assoc_example (a b c : Nat) :
    (a + b) + c = a + (b + c) := by
  exact Nat.add_assoc a b c
```

### 3.8 Multiplication Distributivity over Addition

**Mathematical concept:**

Multiplication distributes over addition.

```lean
theorem mul_add_example (a b c : Nat) :
    a * (b + c) = a * b + a * c := by
  exact Nat.mul_add a b c
```

### 3.9 Simplification Using simp

**Mathematical concept:**

Simplify an arithmetic expression containing zero.

```lean
example (n : Nat) : n + 0 + 0 = n := by
  simp
```

**Explanation:**

The `simp` tactic automatically applies known simplification rules to reduce the expression.

### 3.10 Implication Transitivity

**Mathematical concept:**

If P implies Q, and Q implies R, then P implies R.

```lean
theorem implication_transitivity (P Q R : Prop)
    (hpq : P → Q) (hqr : Q → R) : P → R := by
  intro hp
  apply hqr
  apply hpq
  exact hp
```

<<<<<<< HEAD
**Explanation:**
=======

四、使用到的 Lean 證明策略
>>>>>>> cc7b49dc4d934ad711bc15dc9d0131ee398d2367

This proof combines `intro`, `apply`, and `exact` to construct a logical argument step by step.

## 4. Lean Proof Tactics

The following table summarizes the Lean proof tactics used in this assignment.

<<<<<<< HEAD
| Tactic | Description |
|---|---|
| `intro` | Introduces assumptions or universally quantified variables into the proof context. |
| `constructor` | Splits a structured goal into smaller subgoals. |
| `exact` | Provides a proof that exactly matches the current goal. |
| `apply` | Applies a theorem or function to transform the current goal into its required conditions. |
| `cases` | Handles different possible cases of an inductive proposition. |
| `simp` | Simplifies expressions using known simplification rules. |

### Understanding the Proof Tactics

Each tactic has a specific purpose in the proof process. By combining these tactics, a complicated mathematical statement can be divided into smaller and more manageable proof goals.

This approach makes formal proof construction more systematic and easier to understand.

## 5. Learning Reflection

Through this assignment, I gained a better understanding of how Lean transforms mathematical statements into formally verifiable proofs.

I learned that Lean is not simply a programming language for writing mathematical answers. Instead, every theorem requires a proof term that satisfies the expected proposition type.

The exercises helped me understand important mathematical properties such as **commutativity, associativity, distributivity, and logical implication**.

I also became more familiar with proof tactics including `intro`, `constructor`, `exact`, `apply`, `cases`, and `simp`.

AI played an important role in the learning process by helping explain unfamiliar syntax, suggesting proof strategies, and clarifying the purpose of different tactics. However, AI-generated code must still be checked by Lean. A proof that looks reasonable is not necessarily a valid formal proof.

This assignment helped me understand how to break down mathematical goals and complete formal proofs step by step.

## 6. Conclusion

This assignment completed **10 Lean 4 proof exercises** covering propositional logic and natural number arithmetic.

The exercises demonstrated how mathematical properties can be expressed as formal theorems and verified through Lean's type checking system.

By combining AI-assisted learning with Lean's formal verification capabilities, I developed a clearer understanding of mathematical logic, proof construction, and the importance of correctness in formal mathematical proofs.
=======
六、結論
本作業完成命題邏輯與自然數運算共十項 Lean 證明練習，涵蓋合取、析取、
否定、蘊含、加法與乘法性質。透過 Lean 的型別檢查，可以確認每個證明
是否符合所宣告的定理，進一步體會形式化數學證明的嚴謹性。

>>>>>>> cc7b49dc4d934ad711bc15dc9d0131ee398d2367
