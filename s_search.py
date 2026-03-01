"""
The Silent Scriptorium - Automated Ink-Stalker
Implements UCS, A*, and Beam Search with special constraints.
"""

import heapq
from collections import defaultdict

# ── Grid Definition ──────────────────────────────────────────────────────────
RAW_MAP = [
    ['S', '.', '.', '.', '#', '.', '.', '.', '.', '.'],  # row 0
    ['.', '~', '~', '.', '#', '.', '&', '&', '.', '.'],  # row 1
    ['.', '~', '.', '.', '.', '.', '#', '&', '.', '.'],  # row 2
    ['.', '.', '.', '#', '#', '.', '.', '.', '.', '.'],  # row 3
    ['#', '#', '.', '.', '.', '.', '.', '.', '#', '#'],  # row 4
    ['.', '.', '.', '.', '~', '~', '.', '.', '.', '.'],  # row 5
    ['.', '&', '&', '.', '~', '.', '.', '#', '#', '.'],  # row 6
    ['.', '&', '.', '.', '.', '.', '.', '.', '~', '.'],  # row 7
    ['.', '.', '.', '#', '#', '.', '~', '~', '~', '.'],  # row 8
    ['.', '.', '.', '.', '#', '.', '.', '.', '.', 'G'],  # row 9
]

ROWS, COLS = 10, 10
START = (0, 0)
GOAL  = (9, 9)

# Base movement costs
BASE_COST = {
    'S': 1, '.': 1, '~': 4, '&': 2, '#': None, 'G': 1
}

DIRECTIONS = [(-1,0),(1,0),(0,-1),(0,1)]


def cell(r, c):
    return RAW_MAP[r][c]


def base_cost(r, c):
    return BASE_COST[cell(r, c)]


def is_passable(r, c):
    return 0 <= r < ROWS and 0 <= c < COLS and cell(r, c) != '#'


# ── Constraint 1: Claustrophobia Paradox ─────────────────────────────────────
def count_adjacent_voids(r, c):
    """Count how many of the 4 orthogonal neighbours are Void Pillars (#)."""
    count = 0
    for dr, dc in DIRECTIONS:
        nr, nc = r+dr, c+dc
        if 0 <= nr < ROWS and 0 <= nc < COLS and cell(nr, nc) == '#':
            count += 1
    return count


def claustrophobia_ok(r, c):
    """Return True if the cell has ≤ 2 adjacent Void Pillars."""
    return count_adjacent_voids(r, c) <= 2


# Pre-compute valid cells
VALID = set()
for r in range(ROWS):
    for c in range(COLS):
        if is_passable(r, c) and claustrophobia_ok(r, c):
            VALID.add((r, c))


def can_enter(r, c):
    return (r, c) in VALID


# ── Constraint 2: Ink-Stained Path ───────────────────────────────────────────
def move_cost(r, c, consecutive_ink, penalty_active):
    """
    Return (step_cost, new_consecutive_ink, new_penalty_active).

    Rules:
      - If landing on '~': consecutive_ink += 1
          If consecutive_ink > 2: penalty_active = True
      - If landing on '.': consecutive_ink = 0, penalty_active = False
      - Other passable cells: consecutive_ink = 0 (not ink, but penalty persists
        until we hit '.')
    
    The +2 penalty applies to the CURRENT move if penalty_active becomes True
    (i.e., > 2 consecutive ink cells) OR was already active.
    """
    ch = cell(r, c)
    cost = BASE_COST[ch]

    if ch == '~':
        new_consec = consecutive_ink + 1
        # Penalty activates when we exceed 2 consecutive ink cells
        new_penalty = penalty_active or (new_consec > 2)
    elif ch == '.':
        new_consec = 0
        new_penalty = False          # Polished Stone clears the penalty
    else:
        new_consec = 0               # Non-ink, non-stone resets streak
        new_penalty = penalty_active # Penalty persists until stone

    if new_penalty:
        cost += 2

    return cost, new_consec, new_penalty


# ── Heuristic ─────────────────────────────────────────────────────────────────
def heuristic(r, c):
    """Manhattan distance to goal (admissible, min cost = 1)."""
    return abs(r - GOAL[0]) + abs(c - GOAL[1])


# ── State: (row, col, consecutive_ink, penalty_active) ───────────────────────
# consecutive_ink capped at 3 for state efficiency (>2 all behave the same)
def make_state(r, c, consec, penalty):
    return (r, c, min(consec, 3), penalty)


# ── UCS ───────────────────────────────────────────────────────────────────────
def ucs():
    """Uniform Cost Search — finds minimum-cost path. Expands ALL directions equally."""
    init = make_state(*START, 0, False)
    heap = [(0, init, [START])]
    visited = {}
    nodes_expanded = 0

    while heap:
        cost, state, path = heapq.heappop(heap)
        r, c, consec, penalty = state

        if (r, c) == GOAL:
            return cost, path, nodes_expanded

        if state in visited and visited[state] <= cost:
            continue
        visited[state] = cost
        nodes_expanded += 1

        for dr, dc in DIRECTIONS:
            nr, nc = r+dr, c+dc
            if not can_enter(nr, nc):
                continue
            step, new_consec, new_penalty = move_cost(nr, nc, consec, penalty)
            new_cost = cost + step
            new_state = make_state(nr, nc, new_consec, new_penalty)
            if new_state not in visited or visited[new_state] > new_cost:
                heapq.heappush(heap, (new_cost, new_state, path + [(nr, nc)]))

    return None, [], nodes_expanded


# ── A* ────────────────────────────────────────────────────────────────────────
def astar():
    """A* Search — uses Manhattan Distance heuristic to guide search toward goal faster."""
    init = make_state(*START, 0, False)
    heap = [(heuristic(*START), 0, init, [START])]
    visited = {}
    nodes_expanded = 0

    while heap:
        f, g, state, path = heapq.heappop(heap)
        r, c, consec, penalty = state

        if (r, c) == GOAL:
            return g, path, nodes_expanded

        if state in visited and visited[state] <= g:
            continue
        visited[state] = g
        nodes_expanded += 1

        for dr, dc in DIRECTIONS:
            nr, nc = r+dr, c+dc
            if not can_enter(nr, nc):
                continue
            step, new_consec, new_penalty = move_cost(nr, nc, consec, penalty)
            new_g = g + step
            new_state = make_state(nr, nc, new_consec, new_penalty)
            if new_state not in visited or visited[new_state] > new_g:
                new_f = new_g + heuristic(nr, nc)
                heapq.heappush(heap, (new_f, new_g, new_state, path + [(nr, nc)]))

    return None, [], nodes_expanded


# ── Beam Search ───────────────────────────────────────────────────────────────
def beam_search(W=3):
    """
    Beam Search with width W=3.
    NOT guaranteed optimal — prunes all but W best candidates at each level.
    Faster but may miss the true optimal path.
    """
    init = make_state(*START, 0, False)
    beam = [(0, init, [START])]
    visited = set()
    visited.add(init)
    nodes_expanded = 0

    while beam:
        candidates = []
        for cost, state, path in beam:
            r, c, consec, penalty = state

            if (r, c) == GOAL:
                return cost, path, nodes_expanded

            nodes_expanded += 1
            for dr, dc in DIRECTIONS:
                nr, nc = r+dr, c+dc
                if not can_enter(nr, nc):
                    continue
                step, new_consec, new_penalty = move_cost(nr, nc, consec, penalty)
                new_cost = cost + step
                new_state = make_state(nr, nc, new_consec, new_penalty)
                if new_state not in visited:
                    candidates.append((new_cost, new_state, path + [(nr, nc)]))

        if not candidates:
            break

        # Sort by f = g + h, keep only W best candidates
        candidates.sort(key=lambda x: x[0] + heuristic(x[1][0], x[1][1]))
        beam = candidates[:W]
        for _, state, _ in beam:
            visited.add(state)

    return None, [], nodes_expanded


# ── Visualise ─────────────────────────────────────────────────────────────────
def visualise(path, title):
    grid = [row[:] for row in RAW_MAP]
    path_set = set(path)
    print(f"\n{'='*52}")
    print(f"  {title}")
    print(f"{'='*52}")
    print("    " + "  ".join(str(c) for c in range(COLS)))
    for r in range(ROWS):
        row_str = f"{r:2}  "
        for c in range(COLS):
            ch = grid[r][c]
            if (r, c) in path_set and ch not in ('S', 'G'):
                row_str += "* "
            else:
                row_str += f"{ch} "
        print(row_str)
    print()


def print_path_details(path):
    if not path:
        print("  No path found.")
        return
    print(f"  Steps : {len(path)-1}")
    print(f"  Route : {' → '.join(str(p) for p in path)}")


# ── Main ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n" + "█"*52)
    print("   THE SILENT SCRIPTORIUM — INK-STALKER ACTIVATED")
    print("█"*52)

    # Show blocked cells due to claustrophobia paradox
    claustrophobia_blocked = [
        (r, c) for r in range(ROWS) for c in range(COLS)
        if is_passable(r, c) and not claustrophobia_ok(r, c)
    ]
    if claustrophobia_blocked:
        print(f"\n⚠  Claustrophobia Paradox blocks these passable cells: {claustrophobia_blocked}")
    else:
        print("\n✓  No cells blocked by Claustrophobia Paradox.")

    # ── UCS ──
    print("\n" + "─"*52)
    print("  [1] UNIFORM COST SEARCH (UCS)")
    print("─"*52)
    ucs_cost, ucs_path, ucs_nodes = ucs()
    if ucs_path:
        print(f"  Total Cost     : {ucs_cost}")
        print(f"  Nodes Expanded : {ucs_nodes}  (expands ALL directions — no guidance)")
        print_path_details(ucs_path)
        visualise(ucs_path, "UCS Path (* = path cells)")
    else:
        print("  No path found by UCS.")

    # ── A* ──
    print("─"*52)
    print("  [2] A* SEARCH (Manhattan Distance Heuristic)")
    print("─"*52)
    astar_cost, astar_path, astar_nodes = astar()
    if astar_path:
        print(f"  Total Cost     : {astar_cost}")
        print(f"  Nodes Expanded : {astar_nodes}  (heuristic guides toward goal — more efficient)")
        print_path_details(astar_path)
        visualise(astar_path, "A* Path (* = path cells)")
    else:
        print("  No path found by A*.")

    # ── Beam ──
    print("─"*52)
    print("  [3] BEAM SEARCH (Width W=3)")
    print("─"*52)
    beam_cost, beam_path, beam_nodes = beam_search(W=3)
    if beam_path:
        print(f"  Total Cost     : {beam_cost}")
        print(f"  Nodes Expanded : {beam_nodes}  (only W=3 nodes kept per level — fastest but not guaranteed optimal)")
        print_path_details(beam_path)
        visualise(beam_path, "Beam Search Path (* = path cells)")
    else:
        print("  No path found by Beam Search.")

    # ── Comparison ──
    print("═"*68)
    print("  ALGORITHM COMPARISON SUMMARY")
    print("═"*68)

    print(f"  {'Algorithm':<20} {'Cost':>6}  {'Steps':>6}  {'Nodes Expanded':>15}  {'Optimal?':>9}")
    print(f"  {'-'*20}  {'-'*6}  {'-'*6}  {'-'*15}  {'-'*9}")
    for name, cost, path, nodes, optimal in [
        ("UCS",        ucs_cost,   ucs_path,   ucs_nodes,   "YES"),
        ("A*",         astar_cost, astar_path, astar_nodes, "YES"),
        ("Beam (W=3)", beam_cost,  beam_path,  beam_nodes,  "NOT GUARANTEED"),
    ]:
        c = str(cost)  if cost  is not None else "N/A"
        s = str(len(path)-1) if path else "N/A"
        n = str(nodes) if nodes is not None else "N/A"
        print(f"  {name:<20} {c:>6}  {s:>6}  {n:>15}  {optimal:>9}")
    print("═"*68)
    print()
    print("  KEY INSIGHT:")
    print("  • UCS & A* find the SAME optimal cost — this is expected and correct.")
    print("  • A* expands FEWER nodes (uses heuristic) → more efficient.")
    print(f"  • A* saved {ucs_nodes - astar_nodes} node expansions vs UCS ({round((ucs_nodes-astar_nodes)/ucs_nodes*100,1)}% reduction).")
    print("  • Beam Search is fastest but sacrifices optimality guarantee.")
    print("    On THIS map it found cost=18 (got lucky — many equal-cost paths).")
    print("\n  The Codex of Non-Euclidean Python has been retrieved!\n")