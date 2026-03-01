# 🏛️ The Silent Scriptorium — Automated Ink-Stalker

> *An AI pathfinding agent navigating a logic-defying archive to retrieve the Codex of Non-Euclidean Python.*

This project implements three classic AI search algorithms — **Uniform Cost Search (UCS)**, **A\* Search**, and **Beam Search** — to navigate a 10×10 grid with special movement constraints, as part of an AI course assignment.

---

## 📋 Assignment Overview

The Scriptorium is a 10×10 coordinate grid. An **Automated Ink-Stalker** (Python agent) must find a path from the **Entry Portal `S(0,0)`** to the **Alchemist's Lectern `G(9,9)`** while respecting special movement rules.

---

## 🗺️ The Scriptorium Map

```
R/C  0  1  2  3  4  5  6  7  8  9
 0   S  .  .  .  #  .  .  .  .  .
 1   .  ~  ~  .  #  .  &  &  .  .
 2   .  ~  .  .  .  .  #  &  .  .
 3   .  .  .  #  #  .  .  .  .  .
 4   #  #  .  .  .  .  .  .  #  #
 5   .  .  .  .  ~  ~  .  .  .  .
 6   .  &  &  .  ~  .  .  #  #  .
 7   .  &  .  .  .  .  .  .  ~  .
 8   .  .  .  #  #  .  ~  ~  ~  .
 9   .  .  .  .  #  .  .  .  .  G
```

### Cell Types & Movement Costs

| Symbol | Type | Movement Cost |
|--------|------|--------------|
| `.` | Polished Stone | 1 |
| `~` | Ink Spill | 4 |
| `&` | Ancient Desk | 2 |
| `#` | Void Pillar | ❌ Impassable |
| `S` | Entry Portal (Start) | 1 |
| `G` | Alchemist's Lectern (Goal) | 1 |

---

## ⚙️ Special Constraints

### 1. The Claustrophobia Paradox
A cell `(r, c)` **cannot be entered** if it has **more than 2 adjacent Void Pillars (`#`)** in the 4 orthogonal directions (up, down, left, right).

```
Adjacent voids ≤ 2  →  Cell is enterable
Adjacent voids > 2  →  Cell is BLOCKED (even if passable)
```

### 2. The Ink-Stained Path
Traversing **more than 2 consecutive** Ink Spill (`~`) cells triggers a **+2 cost penalty**:

- The penalty applies from the **3rd consecutive `~`** onward
- The penalty applies to **all subsequent moves** until removed
- The penalty is **only removed** when landing on a **Polished Stone (`.`)** cell
- Landing on `&` keeps the penalty active but resets the ink streak

```
~ ~ ~        → 3rd ink triggers penalty: cost = 4+2 = 6
~ ~ ~ ~ &    → penalty persists through &: cost = 2+2 = 4
~ ~ ~ ~ & .  → penalty cleared on stone: cost = 1
```

---

## 🔍 Algorithms Implemented

### 1. Uniform Cost Search (UCS)
- Expands the node with the **lowest cumulative cost** first
- Uses a **priority queue (min-heap)**
- **Guaranteed optimal** — always finds the cheapest path
- Explores all directions without guidance → higher node count

### 2. A\* Search
- Expands nodes by **f = g + h** where:
  - `g` = cumulative cost so far
  - `h` = Manhattan Distance heuristic to goal: `|r−9| + |c−9|`
- **Guaranteed optimal** — heuristic is admissible (never overestimates)
- More efficient than UCS — the heuristic guides search toward the goal

### 3. Beam Search (W = 3)
- Keeps only the **W = 3 best candidates** at each level
- Ranks candidates by `f = g + h`
- **NOT guaranteed optimal** — prunes paths aggressively
- Fastest in terms of nodes expanded, but may miss the optimal path

---

## 📊 Results

| Algorithm | Total Cost | Steps | Nodes Expanded | Optimal? |
|-----------|-----------|-------|---------------|----------|
| UCS | 18 | 18 | 93 | ✅ Yes |
| A\* | 18 | 18 | 45 | ✅ Yes |
| Beam (W=3) | 18 | 18 | 51 | ⚠️ Not Guaranteed |

### Key Insight
- UCS and A\* find the **same optimal cost (18)** — this is expected. Both are optimal algorithms and must agree on the answer.
- A\* expanded **48 fewer nodes** than UCS (51.6% more efficient) thanks to the heuristic.
- Beam Search found cost=18 on this map but took a **completely different route** — it got lucky because this map has many equal-cost paths.

### UCS / A\* Path (right-side corridor)
```
S → (0,1) → (0,2) → (0,3) → (1,3) → (2,3) → (2,4) → (2,5)
  → (3,5) → (3,6) → (3,7) → (4,7) → (5,7) → (5,8) → (5,9)
  → (6,9) → (7,9) → (8,9) → G
```

### Beam Search Path (left-side corridor)
```
S → (1,0) → (2,0) → (3,0) → (3,1) → (3,2) → (4,2) → (5,2)
  → (5,3) → (6,3) → (7,3) → (7,4) → (7,5) → (8,5) → (9,5)
  → (9,6) → (9,7) → (9,8) → G
```

---

## 🛠️ State Space Design

The state is represented as a **4-tuple** to correctly track the ink penalty across moves:

```python
state = (row, col, consecutive_ink_capped_at_3, penalty_active)
```

This is necessary because the cost of a move depends not just on position, but on **how many consecutive ink cells** have been traversed and **whether the penalty is currently active**.

---

## 🚀 How to Run

### Prerequisites
- Python 3.8 or higher
- No external packages required (uses standard library only: `heapq`, `collections`)

### Setup & Run (VSCode Terminal)

```bash
# Step 1 — Create virtual environment
python -m venv scriptorium_env

# Step 2 — Activate it
# Windows:
scriptorium_env\Scripts\activate
# Mac/Linux:
source scriptorium_env/bin/activate

# Step 3 — Run the script
python s_search.py

# Step 4 — Deactivate when done
deactivate
```

---

## 📁 Project Structure

```
📦 Ai_Assignment_1/
 ┣ 📜 s_search.py   ← Main solution file
 ┣ 📜 README.md               ← This file
 ┗ 📁 scriptorium_env/        ← Virtual environment (not committed to git)
```

---


## 🧠 Concepts Covered

- Informed vs Uninformed Search
- Priority Queue / Min-Heap
- Admissible Heuristics
- State Space Design with dynamic cost constraints
- Algorithm efficiency comparison (nodes expanded)

---

## 👤 Author

**M.Talha Arshad**
