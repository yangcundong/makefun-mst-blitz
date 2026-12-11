"""Minimum spanning tree weight by Kruskal's algorithm.

Reads the single graph file in the input directory and writes the
total weight of a minimum spanning tree (or -1 when the graph is
disconnected) to the matching file in the output directory.
"""

import os


def solve(data):
    # Read just the header first so trivial graphs skip the full parse.
    newline = data.find(b"\n")
    header = data[:newline].split() if newline >= 0 else data.split()
    if len(header) < 2:
        return 0 if header and int(header[0]) == 1 else -1
    n = int(header[0])
    m = int(header[1])
    if n == 1:
        return 0
    if m < n - 1:
        return -1

    # Parse every integer, then build (weight, u, v) edges with
    # C-level slicing and zipping and sort them by weight.
    numbers = list(map(int, data.split()))
    edges = sorted(zip(numbers[4::3], numbers[2::3], numbers[3::3]))
    needed = n - 1
    total = 0
    taken = 0

    if m > 6 * n:
        # Dense graph: few vertices but many edges to scan past.
        # A component label per vertex makes each rejected edge a
        # single comparison, and relabelling the smaller component
        # costs little because there are so few vertices.
        label = list(range(n))
        members = [[vertex] for vertex in range(n)]
        for weight, u, v in edges:
            label_u = label[u]
            label_v = label[v]
            if label_u == label_v:
                continue
            if len(members[label_u]) < len(members[label_v]):
                label_u, label_v = label_v, label_u
            for vertex in members[label_v]:
                label[vertex] = label_u
            members[label_u].extend(members[label_v])
            total += weight
            taken += 1
            if taken == needed:
                return total
        return -1

    # Sparse graph: union-find with union by size.  Starting each
    # find at the parent pointer lets one equality check reject
    # loops and edges whose ends already share a parent.
    parent = list(range(n))
    size = [1] * n
    for weight, u, v in edges:
        root_u = parent[u]
        root_v = parent[v]
        if root_u == root_v:
            continue
        while parent[root_u] != root_u:
            parent[root_u] = parent[parent[root_u]]
            root_u = parent[root_u]
        while parent[root_v] != root_v:
            parent[root_v] = parent[parent[root_v]]
            root_v = parent[root_v]
        if root_u == root_v:
            continue
        if size[root_u] < size[root_v]:
            root_u, root_v = root_v, root_u
        parent[root_v] = root_u
        size[root_u] += size[root_v]
        total += weight
        taken += 1
        if taken == needed:
            return total
    return -1


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    for entry in os.listdir(input_dir):
        if entry.endswith(".in"):
            name = entry
            break
    if name is None:
        return
    with open(os.path.join(input_dir, name), "rb") as handle:
        data = handle.read()
    answer = solve(data)
    os.makedirs(output_dir, exist_ok=True)
    out_name = name[:-3] + ".out"
    with open(os.path.join(output_dir, out_name), "w") as handle:
        handle.write(str(answer) + "\n")


if __name__ == "__main__":
    main()
