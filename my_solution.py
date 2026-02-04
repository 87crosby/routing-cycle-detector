#!/usr/bin/env python3
"""
Routing Cycle Detector

Finds the longest routing cycle in a large routing log file.
A cycle is a sequence of hops where all hops share the same claim_id,
status_code, and form a closed loop returning to the original system.
"""

import sys
from collections import defaultdict


def find_longest_cycle(edges):
    """
    Find the longest simple cycle in a directed graph using DFS.
    
    A simple cycle visits each node at most once (except start/end).
    Returns the length of the longest cycle found, or 0 if none.
    """
    if not edges:
        return 0
    
    # Build adjacency list
    graph = defaultdict(list)
    all_nodes = set()
    for src, dst in edges:
        graph[src].append(dst)
        all_nodes.add(src)
        all_nodes.add(dst)
    
    longest = 0
    
    # Try to find cycles starting from each node
    for start in all_nodes:
        if start not in graph:
            continue
        
        # DFS with backtracking using iterative approach
        # Stack entries: (current_node, visited_set_as_frozenset, path_length)
        # We use frozenset for the visited tracking to enable proper backtracking
        stack = [(start, frozenset([start]), 1)]
        
        while stack:
            node, visited, length = stack.pop()
            
            for neighbor in graph.get(node, []):
                if neighbor == start:
                    # Found a cycle back to start
                    longest = max(longest, length)
                elif neighbor not in visited:
                    # Continue exploring
                    new_visited = visited | {neighbor}
                    stack.append((neighbor, new_visited, length + 1))
    
    return longest


def main(filepath):
    """
    Main function to process the routing file and find the longest cycle.
    
    Streams the file line by line to handle large files efficiently.
    Groups edges by (claim_id, status_code) and finds cycles in each group.
    """
    # Group edges by (claim_id, status_code)
    # Each group contains edges that could potentially form a cycle
    groups = defaultdict(list)
    
    # Stream the file line by line
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            
            parts = line.split('|')
            if len(parts) != 4:
                continue
            
            src, dst, claim_id, status_code = parts
            groups[(claim_id, status_code)].append((src, dst))
    
    # Find longest cycle across all groups
    best_claim_id = None
    best_status_code = None
    best_length = 0
    
    # Process each group
    for (claim_id, status_code), edges in groups.items():
        cycle_length = find_longest_cycle(edges)
        if cycle_length > best_length:
            best_length = cycle_length
            best_claim_id = claim_id
            best_status_code = status_code
    
    # Output result
    if best_length > 0:
        print(f"{best_claim_id},{best_status_code},{best_length}")
    else:
        print("No cycles found")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python my_solution.py <filepath>")
        sys.exit(1)
    
    main(sys.argv[1])
