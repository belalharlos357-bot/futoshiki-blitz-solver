import os
import sys

def solve():
    input_dir = "/input"
    output_dir = "/output"
    
    if os.path.exists(input_dir):
        files = [f for f in os.listdir(input_dir) if f.endswith(".in")]
        if len(files) == 1:
            in_path = os.path.join(input_dir, files[0])
            out_path = os.path.join(output_dir, files[0][:-3] + ".out")
            os.makedirs(output_dir, exist_ok=True)
            with open(in_path, "r") as f:
                raw = f.read()
            out_data = process_all(raw)
            with open(out_path, "w") as f:
                f.write(out_data)
            return

    raw = sys.stdin.read()
    if raw:
        sys.stdout.write(process_all(raw))

def process_all(raw):
    tokens = raw.split()
    if not tokens:
        return ""
    it = iter(tokens)
    try:
        T_str = next(it)
    except StopIteration:
        return ""
    T = int(T_str)
    
    out_lines = []
    
    # Precompute caches for N in 4..8
    cache_rows = {}
    cache_cols = {}
    cache_peers = {}
    
    for n in range(4, 9):
        rows = [tuple(range(r * n, (r + 1) * n)) for r in range(n)]
        cols = [tuple(range(c, n * n, n)) for c in range(n)]
        peers = []
        for i in range(n * n):
            r = i // n
            c = i % n
            p = set(rows[r]) | set(cols[c])
            p.remove(i)
            peers.append(tuple(p))
        cache_rows[n] = rows
        cache_cols[n] = cols
        cache_peers[n] = peers

    for _ in range(T):
        N = int(next(it))
        K = int(next(it))
        
        grid = [int(next(it)) for _ in range(N * N)]
        
        ineqs_raw = []
        for _ in range(K):
            r1 = int(next(it))
            c1 = int(next(it))
            r2 = int(next(it))
            c2 = int(next(it))
            ineqs_raw.append((r1 * N + c1, r2 * N + c2))
            
        ineqs = list(set(ineqs_raw))
        
        rows = cache_rows[N]
        cols = cache_cols[N]
        peers = cache_peers[N]
        
        full_mask = (1 << (N + 1)) - 2 # bits 1..N
        
        # Build adjacency for inequalities
        # adj_lt[u] contains v such that u < v
        # adj_gt[v] contains u such that u < v
        adj_lt = [[] for _ in range(N * N)]
        adj_gt = [[] for _ in range(N * N)]
        for u, v in ineqs:
            adj_lt[u].append(v)
            adj_gt[v].append(u)
            
        # Initial domains
        domains = [full_mask] * (N * N)
        for i, val in enumerate(grid):
            if val != 0:
                domains[i] = 1 << val
                
        # Queue for propagation: list of cells
        # We can use a queue and an in_queue bitset / boolean array
        
        def propagate(doms, queue):
            # queue is a list of cell indices
            in_q = [False] * (N * N)
            for x in queue:
                in_q[x] = True
            
            head = 0
            while head < len(queue):
                u = queue[head]
                head += 1
                in_q[u] = False
                
                du = doms[u]
                if du == 0:
                    return False
                
                # If u is a singleton, remove its value from peers
                if (du & (du - 1)) == 0:
                    val_bit = du
                    for p in peers[u]:
                        if doms[p] & val_bit:
                            doms[p] ^= val_bit
                            if doms[p] == 0:
                                return False
                            if not in_q[p]:
                                in_q[p] = True
                                queue.append(p)
                                
                # Propagate inequalities
                # u < v means max(u) < max(v), min(u) < min(v)
                # Specifically: doms[u] can only contain values < max(doms[v])
                # and doms[v] can only contain values > min(doms[u])
                
                # Find min and max of du
                if du:
                    min_u = du.bit_length() - 1
                    # max of du is highest set bit
                    max_u = du.bit_length() - 1 # wait, bit_length() gives 1-based index of highest bit
                    # Let's write helper for min and max bit
                
                # Faster min/max for bitmasks 1..8:
                # We can precompute or use bit operations.
                # Since N <= 8, max bit is <= 8.
                
                # Let's do inequality propagation for u < v (v in adj_lt[u])
                for v in adj_lt[u]:
                    dv = doms[v]
                    if dv == 0 or du == 0:
                        return False
                    
                    # max value in v
                    max_v = dv.bit_length() - 1
                    # min value in u
                    min_u = (du & -du).bit_length() - 1
                    
                    # u must be < max_v -> u can only have bits < max_v
                    # mask for values < max_v: (1 << max_v) - 2 & ... wait
                    # Values are 1..N. Bit k corresponds to value k.
                    # Mask for values strictly less than max_v:
                    allowed_u = (1 << max_v) - 2 # bits 1 to max_v - 1
                    # Actually, max_v is the index of the highest set bit of dv.
                    # Any value in u must be strictly less than max_v. So value < max_v.
                    # Bit mask for < max_v is (1 << max_v) - 2?
                    # Let's check: if max_v = 3 (value 3), bits < 3 are 1 and 2.
                    # (1 << 3) - 2 = 8 - 2 = 6 = binary 110 (bits 1 and 2). Correct!
                    # Wait, bit 0 is always 0. Bit 1 is value 1.
                    # If max_v = 2, (1 << 2) - 2 = 4 - 2 = 2 (bit 1). Correct (value < 2 means value 1).
                    
                    new_du = du & ((1 << max_v) - 2)
                    if new_du != du:
                        doms[u] = new_du
                        if new_du == 0:
                            return False
                        if not in_q[u]:
                            in_q[u] = True
                            queue.append(u)
                        du = new_du
                        
                    # Similarly for v: v must be > min_u -> v can only have bits > min_u
                    # Mask for values > min_u: all bits from min_u + 1 to N.
                    # (full_mask) & ~((1 << (min_u + 1)) - 2)
                    # Let's test min_u = 1 (value 1). values > 1 are >= 2.
                    # (1 << 2) - 2 = 2 (bit 1). Negated: all bits except bit 1.
                    # Wait, let's use exact bitmask:
                    # Values > min_u means bit >= min_u + 1.
                    # Since N <= 8, we can just use a precomputed mask or shift:
                    # bits > min_u: full_mask & ~((1 << (min_u + 1)) - 2)
                    # Let's check min_u = 1: (1 << 2) - 2 = 2. ~2 & full_mask ... wait, bitwise NOT in python has infinite width.
                    # Safer: mask for values from min_u + 1 to N:
                    # (full_mask) & ~((1 << (min_u + 1)) - 2)
                    # Let's test min_u = 1, N = 3 (full_mask = 14: bits 1,2,3 -> 2+4+8 = 14).
                    # min_u + 1 = 2. (1 << 2) - 2 = 2.
                    # We want bits >= 2, which are 2 and 3 (values 2,3 -> masks 4, 8 -> sum 12).
                    # 14 & ~2 -> in python -3 & 14 = 12. Correct.
                    
                    mask_gt = full_mask & ~((1 << (min_u + 1)) - 2)
                    new_dv = dv & mask_gt
                    if new_dv != dv:
                        doms[v] = new_dv
                        if new_dv == 0:
                            return False
                        if not in_q[v]:
                            in_q[v] = True
                            queue.append(v)
                            
                # Also for u > v (u in adj_gt[u] -> v in adj_gt[u], meaning v < u)
                for v in adj_gt[u]:
                    dv = doms[v]
                    if dv == 0 or du == 0:
                        return False
                    
                    min_v = (dv & -dv).bit_length() - 1
                    max_u = du.bit_length() - 1
                    
                    # u > min_v -> u must be > min_v
                    mask_gt = full_mask & ~((1 << (min_v + 1)) - 2)
                    new_du = du & mask_gt
                    if new_du != du:
                        doms[u] = new_du
                        if new_du == 0:
                            return False
                        if not in_q[u]:
                            in_q[u] = True
                            queue.append(u)
                        du = new_du
                        
                    # v < max_u -> v must be < max_u
                    new_dv = dv & ((1 << max_u) - 2)
                    if new_dv != dv:
                        doms[v] = new_dv
                        if new_dv == 0:
                            return False
                        if not in_q[v]:
                            in_q[v] = True
                            queue.append(v)
                            
            return True

        # Initial queue: all cells
        init_q = list(range(N * N))
        if not propagate(domains, init_q):
            # Should not happen per problem statement (unique solution exists)
            pass
            
        # DFS search
        def search(doms):
            # Find MRV cell (smallest domain > 1)
            min_size = 999
            best_cell = -1
            
            for i in range(N * N):
                d = doms[i]
                # popcount
                # Since N <= 8, int.bit_count() is very fast in Python 3.10+
                sz = d.bit_count()
                if sz == 1:
                    continue
                if sz == 0:
                    return None
                if sz < min_size:
                    min_size = sz
                    best_cell = i
                    
            if best_cell == -1:
                # All assigned
                return doms
                
            # Try values in ascending order
            d = doms[best_cell]
            # Iterate over set bits
            while d:
                # lowest set bit
                lsb = d & -d
                d ^= lsb
                
                # Copy domains
                new_doms = doms.copy()
                new_doms[best_cell] = lsb
                
                if propagate(new_doms, [best_cell]):
                    res = search(new_doms)
                    if res is not None:
                        return res
                        
            return None

        sol_doms = search(domains)
        
        # Extract solution
        ans = []
        for i in range(N * N):
            d = sol_doms[i]
            val = d.bit_length() - 1
            ans.append(val)
            
        for r in range(N):
            out_lines.append(" ".join(map(str, ans[r * N : (r + 1) * N])))
            
    return "\n".join(out_lines) + "\n"

if __name__ == "__main__":
    solve()
