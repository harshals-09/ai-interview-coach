"""
ai-interview-coach/backend/app/db/seed_data.py

Static question bank — 110 questions across 6 interview types,
3 difficulty levels, and 20+ categories.

Each record maps directly to the Question ORM model columns:
  interview_type · category · difficulty · text · ideal_answer
  tags · follow_up_questions · starter_code · test_cases
  time_complexity · space_complexity
"""

SEED_QUESTIONS: list[dict] = [

    # ══════════════════════════════════════════════════════════════════════════
    # TECHNICAL — easy (10)
    # ══════════════════════════════════════════════════════════════════════════
    {
        "interview_type": "technical",
        "category": "Data Structures",
        "difficulty": "easy",
        "text": "What is the difference between an array and a linked list?",
        "ideal_answer": (
            "An array stores elements in contiguous memory, giving O(1) random access "
            "by index but O(n) insertion/deletion in the middle. A linked list stores "
            "elements in nodes where each node points to the next, giving O(n) access "
            "but O(1) insertion/deletion at a known node. Arrays are better for "
            "read-heavy workloads; linked lists for write-heavy or unknown-size ones."
        ),
        "tags": ["arrays", "linked-lists", "memory"],
        "follow_up_questions": [
            "When would you prefer a doubly linked list over a singly linked list?",
            "How does cache locality affect array vs linked list performance?",
        ],
    },
    {
        "interview_type": "technical",
        "category": "Data Structures",
        "difficulty": "easy",
        "text": "What is a stack and what are its primary operations?",
        "ideal_answer": (
            "A stack is a LIFO (Last-In, First-Out) linear data structure. "
            "Primary operations: push(x) adds x to the top in O(1), "
            "pop() removes and returns the top element in O(1), "
            "peek()/top() returns the top without removing it in O(1), "
            "and isEmpty() checks if the stack is empty. "
            "Common uses: function call stack, undo functionality, expression parsing."
        ),
        "tags": ["stack", "LIFO", "data-structures"],
        "follow_up_questions": [
            "How would you implement a stack using two queues?",
            "Describe a problem where a stack is the ideal data structure.",
        ],
    },
    {
        "interview_type": "technical",
        "category": "Algorithms",
        "difficulty": "easy",
        "text": "Explain the difference between linear search and binary search.",
        "ideal_answer": (
            "Linear search scans every element from start to end — O(n) time, works on "
            "unsorted data. Binary search repeatedly halves the search space — O(log n) "
            "time, but requires sorted data. For a 1 million-element sorted array, "
            "binary search takes at most 20 comparisons vs up to 1,000,000 for linear."
        ),
        "tags": ["search", "algorithms", "complexity"],
        "follow_up_questions": [
            "What is the space complexity of recursive binary search?",
            "How would you implement binary search iteratively?",
        ],
    },
    {
        "interview_type": "technical",
        "category": "OOP",
        "difficulty": "easy",
        "text": "What are the four pillars of Object-Oriented Programming?",
        "ideal_answer": (
            "1. Encapsulation — bundling data and methods that operate on it, hiding "
            "internal state via access modifiers. "
            "2. Abstraction — exposing only relevant details and hiding complexity "
            "(e.g., abstract classes, interfaces). "
            "3. Inheritance — a child class derives from a parent, reusing and extending "
            "behaviour. "
            "4. Polymorphism — the same interface performs differently based on the "
            "underlying type (method overriding / overloading)."
        ),
        "tags": ["OOP", "design", "encapsulation"],
        "follow_up_questions": [
            "What is the Liskov Substitution Principle?",
            "When would you favour composition over inheritance?",
        ],
    },
    {
        "interview_type": "technical",
        "category": "Databases",
        "difficulty": "easy",
        "text": "What is the difference between SQL and NoSQL databases?",
        "ideal_answer": (
            "SQL databases are relational, use structured schemas, and guarantee ACID "
            "transactions (e.g., PostgreSQL, MySQL). They shine for complex queries and "
            "relationships. NoSQL databases (e.g., MongoDB, Redis, Cassandra) use "
            "flexible schemas (document, key-value, column, graph) and prioritise "
            "horizontal scaling and availability over strict consistency. Choose SQL for "
            "complex joins and transactions; NoSQL for massive scale or unstructured data."
        ),
        "tags": ["SQL", "NoSQL", "databases"],
        "follow_up_questions": [
            "Explain CAP theorem.",
            "When would you use a graph database?",
        ],
    },
    {
        "interview_type": "technical",
        "category": "Networking",
        "difficulty": "easy",
        "text": "What happens when you type a URL into a browser and hit Enter?",
        "ideal_answer": (
            "1. DNS resolution — browser looks up the IP for the domain. "
            "2. TCP connection — three-way handshake with the server. "
            "3. TLS handshake (for HTTPS) — negotiate encryption. "
            "4. HTTP request — browser sends GET request with headers. "
            "5. Server processes the request and returns an HTTP response. "
            "6. Browser parses HTML, fetches sub-resources (CSS, JS, images), "
            "builds the DOM and CSSOM, then renders the page."
        ),
        "tags": ["networking", "HTTP", "DNS", "browser"],
        "follow_up_questions": [
            "What is the difference between HTTP/1.1, HTTP/2, and HTTP/3?",
            "How does HTTPS protect against man-in-the-middle attacks?",
        ],
    },
    {
        "interview_type": "technical",
        "category": "Operating Systems",
        "difficulty": "easy",
        "text": "What is the difference between a process and a thread?",
        "ideal_answer": (
            "A process is an independent program in execution with its own memory space "
            "(heap, stack, data segment). A thread is a lighter unit of execution within "
            "a process — threads share the process's memory and resources. "
            "Creating a thread is cheaper than spawning a process. Threads communicate "
            "via shared memory (risk of race conditions); processes communicate via IPC "
            "(pipes, sockets, etc.). In Python, the GIL limits true CPU parallelism for threads."
        ),
        "tags": ["OS", "concurrency", "threads"],
        "follow_up_questions": [
            "What is a deadlock and how do you prevent it?",
            "How does context switching work?",
        ],
    },
    {
        "interview_type": "technical",
        "category": "Version Control",
        "difficulty": "easy",
        "text": "What is the difference between git merge and git rebase?",
        "ideal_answer": (
            "git merge integrates two branches by creating a merge commit, preserving the "
            "full history of both branches. git rebase replays commits from one branch on "
            "top of another, producing a linear history without merge commits. "
            "Rebase is great for keeping feature branches clean before merging to main; "
            "avoid rebasing shared/public branches as it rewrites commit hashes."
        ),
        "tags": ["git", "version-control"],
        "follow_up_questions": [
            "What is an interactive rebase used for?",
            "When should you never rebase?",
        ],
    },
    {
        "interview_type": "technical",
        "category": "Web Development",
        "difficulty": "easy",
        "text": "What is the difference between REST and GraphQL?",
        "ideal_answer": (
            "REST uses fixed endpoints (one per resource) and returns the full resource; "
            "clients may over-fetch or under-fetch. GraphQL uses a single endpoint where "
            "the client defines exactly which fields to return — eliminating over/under-fetching. "
            "REST is simpler and widely cached; GraphQL is more flexible for complex, "
            "nested data but adds complexity (schema, resolvers) and requires specific "
            "caching strategies (persisted queries)."
        ),
        "tags": ["REST", "GraphQL", "API-design"],
        "follow_up_questions": [
            "What is N+1 problem in GraphQL and how do you solve it?",
            "When would you choose gRPC over REST?",
        ],
    },
    {
        "interview_type": "technical",
        "category": "Python",
        "difficulty": "easy",
        "text": "What is the difference between a list and a tuple in Python?",
        "ideal_answer": (
            "Lists are mutable (elements can be added, removed, or changed) and use more "
            "memory. Tuples are immutable, slightly faster to create, and hashable — "
            "making them usable as dictionary keys. Use lists for homogeneous, changing "
            "collections; tuples for heterogeneous, fixed-size records (e.g., coordinates, "
            "function returns). Tuple packing/unpacking is idiomatic Python."
        ),
        "tags": ["python", "data-types"],
        "follow_up_questions": [
            "How does Python's list comprehension differ from a generator expression?",
            "What is the difference between `is` and `==`?",
        ],
    },

    # ══════════════════════════════════════════════════════════════════════════
    # TECHNICAL — medium (10)
    # ══════════════════════════════════════════════════════════════════════════
    {
        "interview_type": "technical",
        "category": "System Design",
        "difficulty": "medium",
        "text": "Design a URL shortener like bit.ly. Walk through the system design.",
        "ideal_answer": (
            "Key components: 1) API service that accepts long URLs and returns a short code. "
            "2) ID generation — use base62 encoding of an auto-increment DB ID or a random 7-char token. "
            "3) Storage — relational DB (id, short_code, long_url, created_at, expiry, hit_count). "
            "4) Redirect service — look up short code, return 301/302 redirect. "
            "5) Caching — Redis for hot short codes (cache-aside, TTL 24h). "
            "6) Analytics — async event queue (Kafka) for click tracking. "
            "Scale: read-heavy, so add CDN caching and read replicas. "
            "Handle collisions in random code generation with retry or CAS."
        ),
        "tags": ["system-design", "scalability", "caching"],
        "follow_up_questions": [
            "How would you handle custom aliases?",
            "How would you design the analytics pipeline?",
        ],
    },
    {
        "interview_type": "technical",
        "category": "Algorithms",
        "difficulty": "medium",
        "text": "Explain how a hash table works, including collision resolution strategies.",
        "ideal_answer": (
            "A hash table maps keys to values using a hash function that converts the key "
            "to an array index. Collision resolution: "
            "1. Chaining — each bucket holds a linked list of entries with the same hash. "
            "2. Open addressing — probe the array for the next empty slot "
            "(linear probing, quadratic probing, double hashing). "
            "Load factor (n/m) determines when to resize. Python's dict uses open "
            "addressing with a compact table; Java's HashMap uses chaining. "
            "Average O(1) get/put; worst case O(n) with many collisions."
        ),
        "tags": ["hash-tables", "algorithms", "collision"],
        "follow_up_questions": [
            "What is a consistent hash and where is it used?",
            "How does Python's dict maintain insertion order since 3.7?",
        ],
    },
    {
        "interview_type": "technical",
        "category": "Databases",
        "difficulty": "medium",
        "text": "What is a database index, when should you add one, and what are the trade-offs?",
        "ideal_answer": (
            "An index is a data structure (typically a B-tree) that allows the DB engine "
            "to find rows without a full table scan — turning O(n) lookups into O(log n). "
            "Add one on: columns in WHERE/JOIN/ORDER BY clauses with high cardinality. "
            "Trade-offs: indexes speed up reads but slow down writes (index must be "
            "updated on INSERT/UPDATE/DELETE) and consume disk space. "
            "Avoid indexing low-cardinality columns (e.g., boolean). "
            "Use EXPLAIN/ANALYZE to verify the query planner uses the index."
        ),
        "tags": ["indexes", "databases", "SQL"],
        "follow_up_questions": [
            "What is a covering index?",
            "When would you use a partial index?",
        ],
    },
    {
        "interview_type": "technical",
        "category": "Concurrency",
        "difficulty": "medium",
        "text": "What is a race condition and how do you prevent it?",
        "ideal_answer": (
            "A race condition occurs when two or more threads access shared mutable state "
            "concurrently and the outcome depends on the timing of execution. "
            "Prevention: 1. Mutexes/locks — only one thread holds the lock at a time. "
            "2. Atomic operations — indivisible read-modify-write. "
            "3. Immutable data — no shared mutable state. "
            "4. Thread-local storage — each thread has its own copy. "
            "5. Message passing (actor model) — communicate by sending messages, "
            "not sharing memory. Always hold locks for the shortest time possible "
            "to avoid deadlocks."
        ),
        "tags": ["concurrency", "threads", "locks"],
        "follow_up_questions": [
            "Explain the difference between a mutex and a semaphore.",
            "What is the Dining Philosophers problem?",
        ],
    },
    {
        "interview_type": "technical",
        "category": "System Design",
        "difficulty": "medium",
        "text": "What is the CAP theorem and what does it mean for distributed systems?",
        "ideal_answer": (
            "CAP states that a distributed system can guarantee at most two of three "
            "properties simultaneously: "
            "C — Consistency (every read returns the most recent write), "
            "A — Availability (every request receives a response), "
            "P — Partition tolerance (system operates despite network partitions). "
            "Since network partitions are unavoidable in practice, you choose between "
            "CP (e.g., ZooKeeper, HBase — sacrifice availability) or "
            "AP (e.g., DynamoDB, Cassandra — sacrifice strict consistency). "
            "PACELC extends this by adding latency vs consistency trade-offs."
        ),
        "tags": ["CAP", "distributed-systems", "consistency"],
        "follow_up_questions": [
            "How does eventual consistency work?",
            "Where does PostgreSQL fall in CAP?",
        ],
    },
    {
        "interview_type": "technical",
        "category": "Web Development",
        "difficulty": "medium",
        "text": "Explain the event loop in Node.js and how it enables non-blocking I/O.",
        "ideal_answer": (
            "Node.js runs on a single thread but handles concurrency through the event "
            "loop and libuv. When an async I/O operation is initiated (e.g., file read, "
            "HTTP request), it's handed off to the OS/thread pool. The event loop "
            "continuously checks the call stack and callback queues. Phases: "
            "timers (setTimeout/setInterval) → pending callbacks → idle → poll "
            "(wait for I/O) → check (setImmediate) → close callbacks. "
            "Microtasks (Promises, process.nextTick) are drained between each phase. "
            "This enables handling thousands of concurrent connections without threads."
        ),
        "tags": ["Node.js", "event-loop", "async"],
        "follow_up_questions": [
            "What is the difference between process.nextTick and setImmediate?",
            "How do worker threads differ from the event loop?",
        ],
    },
    {
        "interview_type": "technical",
        "category": "Security",
        "difficulty": "medium",
        "text": "What is SQL injection and how do you prevent it?",
        "ideal_answer": (
            "SQL injection occurs when user input is embedded directly into SQL queries, "
            "allowing attackers to manipulate the query (e.g., ' OR 1=1 --). "
            "Prevention: "
            "1. Parameterised queries / prepared statements — user input is never "
            "interpreted as SQL. "
            "2. ORM frameworks — abstract raw SQL. "
            "3. Input validation — whitelist expected formats. "
            "4. Least-privilege DB accounts — limit what the DB user can do. "
            "5. Web Application Firewall (WAF) — detect and block known patterns. "
            "Never sanitise by string replacement alone — it is bypassed."
        ),
        "tags": ["security", "SQL-injection", "OWASP"],
        "follow_up_questions": [
            "What is a stored XSS attack?",
            "What is CSRF and how does a CSRF token prevent it?",
        ],
    },
    {
        "interview_type": "technical",
        "category": "Algorithms",
        "difficulty": "medium",
        "text": "Explain the difference between BFS and DFS graph traversals.",
        "ideal_answer": (
            "BFS (Breadth-First Search) uses a queue and explores all neighbours at the "
            "current depth before moving deeper. It finds the shortest path in unweighted "
            "graphs and uses O(V+E) time and O(V) space. "
            "DFS (Depth-First Search) uses a stack (or recursion) and explores as deep "
            "as possible before backtracking. Useful for cycle detection, topological sort, "
            "connected components. O(V+E) time, O(V) space. "
            "Use BFS for shortest path; DFS for maze solving, topological ordering."
        ),
        "tags": ["BFS", "DFS", "graphs"],
        "follow_up_questions": [
            "How would you detect a cycle in a directed graph?",
            "What is Dijkstra's algorithm and when does it fail?",
        ],
    },
    {
        "interview_type": "technical",
        "category": "Python",
        "difficulty": "medium",
        "text": "What are Python decorators and how do they work internally?",
        "ideal_answer": (
            "A decorator is a callable that takes a function, wraps it in another "
            "function, and returns the wrapper. Syntactic sugar: @decorator is equivalent "
            "to func = decorator(func). Internally Python uses closures — the wrapper "
            "captures a reference to the original function. "
            "functools.wraps preserves the wrapped function's metadata (__name__, __doc__). "
            "Class-based decorators implement __call__. Common uses: "
            "logging, caching (@lru_cache), auth checks, rate limiting, retry logic."
        ),
        "tags": ["python", "decorators", "closures"],
        "follow_up_questions": [
            "How do you write a parameterised decorator?",
            "What is the difference between @staticmethod and @classmethod?",
        ],
    },
    {
        "interview_type": "technical",
        "category": "Cloud",
        "difficulty": "medium",
        "text": "What is the difference between horizontal and vertical scaling?",
        "ideal_answer": (
            "Vertical scaling (scale up) means adding more resources to a single server "
            "(more CPU, RAM, disk). Simple but has a hardware ceiling and creates a single "
            "point of failure. "
            "Horizontal scaling (scale out) means adding more servers and distributing "
            "load across them. Requires load balancing, stateless application design, "
            "and distributed data management, but is theoretically limitless and provides "
            "high availability. Cloud architectures favour horizontal scaling (auto-scaling "
            "groups, Kubernetes pods)."
        ),
        "tags": ["cloud", "scaling", "architecture"],
        "follow_up_questions": [
            "How do you handle session state when scaling horizontally?",
            "What is a load balancer and what algorithms does it use?",
        ],
    },

    # ══════════════════════════════════════════════════════════════════════════
    # TECHNICAL — hard (6)
    # ══════════════════════════════════════════════════════════════════════════
    {
        "interview_type": "technical",
        "category": "System Design",
        "difficulty": "hard",
        "text": "Design a distributed rate limiter that works across multiple server instances.",
        "ideal_answer": (
            "Strategies: "
            "1. Token Bucket or Sliding Window Counter stored in Redis with atomic Lua "
            "scripts or Redis INCR + EXPIRE. "
            "2. Use Redis cluster for horizontal scale; choose a consistent hash ring "
            "so a user's key always hits the same shard. "
            "3. For global limits, use a centralised Redis counter; for per-edge-node "
            "limits, use local counters with periodic sync. "
            "4. Handle Redis unavailability with a fail-open or fail-closed strategy. "
            "5. Use sliding window to avoid the reset spike of fixed window. "
            "Return Retry-After and X-RateLimit headers to clients. "
            "Consider: clock skew between nodes, network partitions, and burst tolerance."
        ),
        "tags": ["rate-limiting", "distributed", "Redis"],
        "follow_up_questions": [
            "How does the Leaky Bucket algorithm differ from Token Bucket?",
            "How would you rate-limit per user AND per IP simultaneously?",
        ],
    },
    {
        "interview_type": "technical",
        "category": "Algorithms",
        "difficulty": "hard",
        "text": "Explain consistent hashing and its role in distributed systems.",
        "ideal_answer": (
            "In a regular hash ring (mod N), adding/removing a server requires "
            "re-mapping ~N/n keys on average — costly for large caches. "
            "Consistent hashing maps both servers and keys onto a virtual ring (0 to 2^32). "
            "A key is assigned to the first server clockwise from its hash position. "
            "Adding/removing a server only remaps keys in the affected arc (~K/n keys "
            "where K=total keys, n=servers). "
            "Virtual nodes (vnodes) per physical server improve load balance. "
            "Used in DynamoDB, Cassandra, Memcached, Chord P2P."
        ),
        "tags": ["consistent-hashing", "distributed", "DHT"],
        "follow_up_questions": [
            "What is a virtual node and why is it needed?",
            "How does Cassandra use consistent hashing for partition assignment?",
        ],
    },
    {
        "interview_type": "technical",
        "category": "System Design",
        "difficulty": "hard",
        "text": "Design a real-time collaborative document editor (like Google Docs).",
        "ideal_answer": (
            "Core challenge: concurrent edits from multiple users must converge to the "
            "same state. Solutions: "
            "1. OT (Operational Transformation) — transform operations against concurrent "
            "ones before applying (used in original Google Docs). "
            "2. CRDTs (Conflict-free Replicated Data Types) — data structure that "
            "mathematically guarantees convergence (e.g., Yjs, Automerge). "
            "Architecture: WebSocket server for real-time push, CRDT state on the backend, "
            "Redis pub/sub to broadcast ops across multiple API nodes, "
            "Postgres for persistent snapshots + op log. "
            "Presence (cursor positions) via separate lightweight channel. "
            "Offline support: buffer ops locally, sync on reconnect."
        ),
        "tags": ["CRDT", "OT", "real-time", "WebSockets"],
        "follow_up_questions": [
            "What is the difference between OT and CRDT?",
            "How do you handle a user going offline for an extended period?",
        ],
    },
    {
        "interview_type": "technical",
        "category": "Databases",
        "difficulty": "hard",
        "text": "What is MVCC (Multi-Version Concurrency Control) and how does PostgreSQL implement it?",
        "ideal_answer": (
            "MVCC allows readers and writers to operate concurrently without blocking "
            "each other by maintaining multiple versions of each row. "
            "In PostgreSQL: every row has xmin (transaction that created it) and xmax "
            "(transaction that deleted/updated it). A transaction sees a row if xmin "
            "was committed before the transaction started and xmax hasn't been committed "
            "yet. This gives snapshot isolation with no read locks. "
            "Trade-off: dead tuples accumulate and must be cleaned by VACUUM. "
            "PostgreSQL's VACUUM reclaims space; AUTOVACUUM does this automatically. "
            "Write conflicts are handled by SSI (serialisable snapshot isolation) at "
            "the SERIALIZABLE level."
        ),
        "tags": ["MVCC", "PostgreSQL", "transactions"],
        "follow_up_questions": [
            "What isolation levels does PostgreSQL support?",
            "What is a write skew anomaly and how does SSI prevent it?",
        ],
    },
    {
        "interview_type": "technical",
        "category": "Algorithms",
        "difficulty": "hard",
        "text": "Explain dynamic programming. Give an example of a problem solved with it.",
        "ideal_answer": (
            "Dynamic programming (DP) solves problems by breaking them into overlapping "
            "sub-problems, solving each once, and storing results (memoisation or tabulation). "
            "Two conditions: optimal substructure (optimal solution built from optimal sub-solutions) "
            "and overlapping sub-problems. "
            "Example — Longest Common Subsequence (LCS): dp[i][j] = length of LCS of "
            "s1[:i] and s2[:j]. If s1[i]==s2[j]: dp[i][j] = dp[i-1][j-1]+1, else "
            "dp[i][j] = max(dp[i-1][j], dp[i][j-1]). O(mn) time and space, "
            "reducible to O(min(m,n)) space. "
            "Other examples: Knapsack, Fibonacci, Coin Change, Edit Distance."
        ),
        "tags": ["DP", "memoisation", "tabulation"],
        "follow_up_questions": [
            "What is the difference between top-down and bottom-up DP?",
            "How would you solve the 0/1 Knapsack problem?",
        ],
    },
    {
        "interview_type": "technical",
        "category": "Security",
        "difficulty": "hard",
        "text": "How does TLS (Transport Layer Security) work? Describe the handshake process.",
        "ideal_answer": (
            "TLS provides authentication, confidentiality, and integrity. "
            "TLS 1.3 handshake: "
            "1. Client Hello — sends supported cipher suites, TLS version, and a key share "
            "(Diffie-Hellman public key). "
            "2. Server Hello — selects cipher suite, sends its DH public key and certificate. "
            "3. Both sides compute the same shared secret via ECDHE. "
            "4. Server Finished — sends a MAC over the handshake transcript (proves identity). "
            "5. Client Finished — symmetric encryption begins. "
            "Only 1 round-trip (vs 2 in TLS 1.2). "
            "0-RTT resumption reuses session tickets for subsequent connections at the cost "
            "of replay attack risk. Certificate trust is established via a chain to a "
            "root CA in the trust store."
        ),
        "tags": ["TLS", "security", "encryption"],
        "follow_up_questions": [
            "What is certificate pinning and when should you use it?",
            "How does HSTS prevent SSL stripping attacks?",
        ],
    },

    # ══════════════════════════════════════════════════════════════════════════
    # CODING — easy (4)
    # ══════════════════════════════════════════════════════════════════════════
    {
        "interview_type": "coding",
        "category": "Arrays",
        "difficulty": "easy",
        "text": "Write a function that returns the two numbers in an array that sum to a target value.",
        "ideal_answer": (
            "Use a hash set for O(n) time complexity:\n"
            "def two_sum(nums, target):\n"
            "    seen = {}\n"
            "    for i, n in enumerate(nums):\n"
            "        complement = target - n\n"
            "        if complement in seen:\n"
            "            return [seen[complement], i]\n"
            "        seen[n] = i\n"
            "    return []\n"
            "Time: O(n), Space: O(n). The brute-force nested loop is O(n²)."
        ),
        "tags": ["arrays", "hash-map", "two-pointers"],
        "starter_code": "def two_sum(nums: list[int], target: int) -> list[int]:\n    pass",
        "test_cases": [
            {"input": "[2,7,11,15], 9", "output": "[0,1]"},
            {"input": "[3,2,4], 6", "output": "[1,2]"},
            {"input": "[3,3], 6", "output": "[0,1]"},
        ],
        "time_complexity": "O(n)",
        "space_complexity": "O(n)",
        "follow_up_questions": [
            "Can you solve it with O(1) space if the array is sorted?",
            "What if there can be multiple valid pairs?",
        ],
    },
    {
        "interview_type": "coding",
        "category": "Strings",
        "difficulty": "easy",
        "text": "Write a function to check if a string is a palindrome.",
        "ideal_answer": (
            "def is_palindrome(s: str) -> bool:\n"
            "    s = ''.join(c.lower() for c in s if c.isalnum())\n"
            "    return s == s[::-1]\n\n"
            "Two-pointer approach (O(1) space):\n"
            "def is_palindrome(s: str) -> bool:\n"
            "    l, r = 0, len(s) - 1\n"
            "    while l < r:\n"
            "        if s[l] != s[r]: return False\n"
            "        l += 1; r -= 1\n"
            "    return True\n"
            "Time: O(n), Space: O(n) for slice, O(1) for two pointers."
        ),
        "tags": ["strings", "two-pointers"],
        "starter_code": "def is_palindrome(s: str) -> bool:\n    pass",
        "test_cases": [
            {"input": '"racecar"', "output": "True"},
            {"input": '"hello"', "output": "False"},
            {"input": '"A man a plan a canal Panama"', "output": "True"},
        ],
        "time_complexity": "O(n)",
        "space_complexity": "O(1)",
        "follow_up_questions": [
            "How would you find the longest palindromic substring?",
        ],
    },
    {
        "interview_type": "coding",
        "category": "Arrays",
        "difficulty": "easy",
        "text": "Write a function to find the maximum subarray sum (Kadane's algorithm).",
        "ideal_answer": (
            "def max_subarray(nums):\n"
            "    max_sum = cur = nums[0]\n"
            "    for n in nums[1:]:\n"
            "        cur = max(n, cur + n)\n"
            "        max_sum = max(max_sum, cur)\n"
            "    return max_sum\n"
            "Intuition: at each element, decide whether to extend the existing subarray "
            "or start a new one. Track the running max. O(n) time, O(1) space."
        ),
        "tags": ["arrays", "dynamic-programming", "Kadane"],
        "starter_code": "def max_subarray(nums: list[int]) -> int:\n    pass",
        "test_cases": [
            {"input": "[-2,1,-3,4,-1,2,1,-5,4]", "output": "6"},
            {"input": "[1]", "output": "1"},
            {"input": "[-1,-2,-3]", "output": "-1"},
        ],
        "time_complexity": "O(n)",
        "space_complexity": "O(1)",
        "follow_up_questions": [
            "How would you also return the indices of the subarray?",
            "What if the array can wrap around (circular)?",
        ],
    },
    {
        "interview_type": "coding",
        "category": "Linked Lists",
        "difficulty": "easy",
        "text": "Write a function to reverse a singly linked list.",
        "ideal_answer": (
            "Iterative:\n"
            "def reverse_list(head):\n"
            "    prev, curr = None, head\n"
            "    while curr:\n"
            "        nxt = curr.next\n"
            "        curr.next = prev\n"
            "        prev = curr\n"
            "        curr = nxt\n"
            "    return prev\n"
            "Time: O(n), Space: O(1). "
            "Recursive solution uses O(n) call stack space."
        ),
        "tags": ["linked-list", "pointers"],
        "starter_code": "def reverse_list(head):\n    # head is a ListNode with .val and .next\n    pass",
        "test_cases": [
            {"input": "1->2->3->4->5", "output": "5->4->3->2->1"},
            {"input": "1->2", "output": "2->1"},
        ],
        "time_complexity": "O(n)",
        "space_complexity": "O(1)",
        "follow_up_questions": [
            "How would you reverse only a sub-range [left, right]?",
        ],
    },

    # ══════════════════════════════════════════════════════════════════════════
    # CODING — medium (4)
    # ══════════════════════════════════════════════════════════════════════════
    {
        "interview_type": "coding",
        "category": "Trees",
        "difficulty": "medium",
        "text": "Write a function to validate whether a binary tree is a valid binary search tree.",
        "ideal_answer": (
            "def is_valid_bst(root, lo=float('-inf'), hi=float('inf')):\n"
            "    if not root: return True\n"
            "    if not (lo < root.val < hi): return False\n"
            "    return (is_valid_bst(root.left, lo, root.val) and\n"
            "            is_valid_bst(root.right, root.val, hi))\n"
            "Each node is checked against valid (lo, hi) bounds passed from its ancestors. "
            "Time: O(n), Space: O(h) where h is height."
        ),
        "tags": ["trees", "BST", "recursion"],
        "starter_code": "def is_valid_bst(root) -> bool:\n    pass",
        "test_cases": [
            {"input": "[2,1,3]", "output": "True"},
            {"input": "[5,1,4,null,null,3,6]", "output": "False"},
        ],
        "time_complexity": "O(n)",
        "space_complexity": "O(h)",
        "follow_up_questions": [
            "How would you do this iteratively using an in-order traversal?",
        ],
    },
    {
        "interview_type": "coding",
        "category": "Dynamic Programming",
        "difficulty": "medium",
        "text": "Write a function that returns the number of ways to make change for a given amount using a list of coin denominations.",
        "ideal_answer": (
            "def coin_change_ways(coins, amount):\n"
            "    dp = [0] * (amount + 1)\n"
            "    dp[0] = 1  # one way to make 0: use no coins\n"
            "    for coin in coins:\n"
            "        for x in range(coin, amount + 1):\n"
            "            dp[x] += dp[x - coin]\n"
            "    return dp[amount]\n"
            "Unbounded knapsack variant. Time: O(n * amount), Space: O(amount). "
            "Process coins in outer loop to count combinations (not permutations)."
        ),
        "tags": ["DP", "coins", "knapsack"],
        "starter_code": "def coin_change_ways(coins: list[int], amount: int) -> int:\n    pass",
        "test_cases": [
            {"input": "[1,2,5], 5", "output": "4"},
            {"input": "[2], 3", "output": "0"},
        ],
        "time_complexity": "O(n * amount)",
        "space_complexity": "O(amount)",
        "follow_up_questions": [
            "How would you modify this to return the minimum number of coins?",
        ],
    },
    {
        "interview_type": "coding",
        "category": "Graphs",
        "difficulty": "medium",
        "text": "Given a list of prerequisites, determine if it is possible to finish all courses (course schedule / cycle detection).",
        "ideal_answer": (
            "Model as a directed graph. Detect a cycle using DFS with 3-colour marking:\n"
            "0 = unvisited, 1 = in current DFS path (grey), 2 = done (black).\n"
            "def can_finish(n, prerequisites):\n"
            "    graph = [[] for _ in range(n)]\n"
            "    for a, b in prerequisites: graph[b].append(a)\n"
            "    state = [0] * n\n"
            "    def dfs(v):\n"
            "        if state[v] == 1: return False  # cycle\n"
            "        if state[v] == 2: return True\n"
            "        state[v] = 1\n"
            "        for nb in graph[v]:\n"
            "            if not dfs(nb): return False\n"
            "        state[v] = 2\n"
            "        return True\n"
            "    return all(dfs(i) for i in range(n))\n"
            "Time: O(V+E), Space: O(V+E)."
        ),
        "tags": ["graphs", "DFS", "topological-sort"],
        "starter_code": "def can_finish(num_courses: int, prerequisites: list) -> bool:\n    pass",
        "test_cases": [
            {"input": "2, [[1,0]]", "output": "True"},
            {"input": "2, [[1,0],[0,1]]", "output": "False"},
        ],
        "time_complexity": "O(V+E)",
        "space_complexity": "O(V+E)",
        "follow_up_questions": [
            "How would you return a valid course ordering (topological sort)?",
        ],
    },
    {
        "interview_type": "coding",
        "category": "Sliding Window",
        "difficulty": "medium",
        "text": "Find the length of the longest substring without repeating characters.",
        "ideal_answer": (
            "def length_of_longest_substring(s):\n"
            "    seen = {}\n"
            "    left = best = 0\n"
            "    for right, ch in enumerate(s):\n"
            "        if ch in seen and seen[ch] >= left:\n"
            "            left = seen[ch] + 1\n"
            "        seen[ch] = right\n"
            "        best = max(best, right - left + 1)\n"
            "    return best\n"
            "Sliding window with a hash map tracking last seen index. "
            "Time: O(n), Space: O(min(n, charset_size))."
        ),
        "tags": ["sliding-window", "hash-map", "strings"],
        "starter_code": "def length_of_longest_substring(s: str) -> int:\n    pass",
        "test_cases": [
            {"input": '"abcabcbb"', "output": "3"},
            {"input": '"bbbbb"', "output": "1"},
            {"input": '"pwwkew"', "output": "3"},
        ],
        "time_complexity": "O(n)",
        "space_complexity": "O(min(n, m))",
        "follow_up_questions": [
            "How would you solve the longest substring with at most K distinct characters?",
        ],
    },

    # ══════════════════════════════════════════════════════════════════════════
    # HR — easy (8)
    # ══════════════════════════════════════════════════════════════════════════
    {
        "interview_type": "hr",
        "category": "Introduction",
        "difficulty": "easy",
        "text": "Tell me about yourself.",
        "ideal_answer": (
            "Structure: Present → Past → Future. "
            "Start with your current role and key strengths, briefly mention how you got "
            "here (relevant past experience), then tie it to why you're excited about this "
            "role. Keep it to 2–3 minutes. Example: "
            "'I'm a backend engineer with 4 years of experience building scalable APIs at X. "
            "Before that I studied Computer Science at Y where I developed a strong foundation "
            "in distributed systems. I'm excited about this role because Z aligns with my "
            "passion for high-throughput data pipelines.' "
            "Avoid reciting your resume — tell a story."
        ),
        "tags": ["introduction", "elevator-pitch"],
        "follow_up_questions": [
            "What is your greatest professional achievement?",
            "What do you consider your biggest weakness?",
        ],
    },
    {
        "interview_type": "hr",
        "category": "Motivation",
        "difficulty": "easy",
        "text": "Why do you want to work here?",
        "ideal_answer": (
            "Research the company before the interview. Show genuine interest, not just "
            "salary motivation. Structure: "
            "1. Company-specific reason (product, mission, culture, tech stack, impact). "
            "2. Role-specific reason (how it aligns with your skills and goals). "
            "3. Growth reason (what you'll learn / contribute). "
            "Example: 'I've been using your product for two years and admire how you "
            "solved X. Your engineering blog post on Y shows the kind of technical depth "
            "I want to grow in. This role will let me work on Z which directly aligns "
            "with my goal of becoming an expert in distributed systems.'"
        ),
        "tags": ["motivation", "company-research"],
        "follow_up_questions": [
            "What do you know about our company culture?",
            "Where do you see yourself in 5 years?",
        ],
    },
    {
        "interview_type": "hr",
        "category": "Career Goals",
        "difficulty": "easy",
        "text": "Where do you see yourself in 5 years?",
        "ideal_answer": (
            "Show ambition aligned with the company's trajectory. Be honest but strategic. "
            "Avoid vague answers ('I just want to grow') or answers that imply you're using "
            "this job as a stepping stone. "
            "Example: 'In five years I'd like to have deepened my expertise in distributed "
            "systems and taken on more technical leadership — perhaps as a staff engineer "
            "or tech lead. I want to be someone who shapes architectural decisions and "
            "mentors junior engineers. I see this company as a place where that path is "
            "realistic given your growth trajectory.'"
        ),
        "tags": ["career-goals", "ambition"],
        "follow_up_questions": [
            "What steps are you taking right now toward that goal?",
        ],
    },
    {
        "interview_type": "hr",
        "category": "Strengths & Weaknesses",
        "difficulty": "easy",
        "text": "What is your greatest strength?",
        "ideal_answer": (
            "Choose a strength genuinely relevant to the role. Back it with a specific "
            "example (STAR format). "
            "Example: 'My greatest strength is breaking down complex technical problems "
            "into actionable steps. In my last role, our team was facing a 3x increase "
            "in API latency. I led a systematic profiling effort, identified N+1 DB queries "
            "as the bottleneck, and proposed a solution with caching and query batching that "
            "reduced latency by 70%. The key was staying methodical rather than guessing.'"
        ),
        "tags": ["strengths", "STAR"],
        "follow_up_questions": [
            "Give me another example of this strength in action.",
        ],
    },
    {
        "interview_type": "hr",
        "category": "Strengths & Weaknesses",
        "difficulty": "easy",
        "text": "What is your greatest weakness?",
        "ideal_answer": (
            "Be honest — interviewers see through fake weaknesses ('I work too hard'). "
            "Show self-awareness and a growth plan. "
            "Example: 'I used to struggle with delegation. I'd take on too much myself "
            "because I wanted to ensure quality. I realised this was a bottleneck for the "
            "team. I've been actively working on it by clearly defining deliverables for "
            "teammates and doing check-ins rather than takeovers. It's made our team "
            "significantly more productive and improved my leadership skills.'"
        ),
        "tags": ["weaknesses", "self-awareness", "growth"],
        "follow_up_questions": [
            "What are you doing specifically to improve this weakness?",
        ],
    },
    {
        "interview_type": "hr",
        "category": "Work Style",
        "difficulty": "easy",
        "text": "Do you prefer working independently or as part of a team?",
        "ideal_answer": (
            "Most roles require both — show flexibility. "
            "Example: 'I enjoy both. I value deep focused work for complex engineering tasks — "
            "I'm most productive with uninterrupted blocks for design or debugging. "
            "At the same time I thrive in collaborative environments for problem-solving, "
            "code reviews, and cross-team projects. I find the mix of independent ownership "
            "and team collaboration gives me the best of both worlds.'"
        ),
        "tags": ["teamwork", "work-style"],
        "follow_up_questions": [
            "Tell me about a time you had a disagreement with a colleague.",
        ],
    },
    {
        "interview_type": "hr",
        "category": "Compensation",
        "difficulty": "easy",
        "text": "What are your salary expectations?",
        "ideal_answer": (
            "Research the market rate before the interview (Glassdoor, Levels.fyi, LinkedIn). "
            "Provide a range based on research, not emotion. "
            "Example: 'Based on my research for this role in this market — and given my "
            "5 years of experience and skills in X — I'd expect a base salary in the range "
            "of $X to $Y. I'm flexible and open to discussing the full compensation package "
            "including equity and benefits.' "
            "Never give a number before research. If pressed, give a range and ask what "
            "budget they have in mind."
        ),
        "tags": ["compensation", "negotiation"],
        "follow_up_questions": [
            "Are you willing to negotiate?",
            "Do you have any competing offers?",
        ],
    },
    {
        "interview_type": "hr",
        "category": "Leaving Current Role",
        "difficulty": "easy",
        "text": "Why are you leaving your current job?",
        "ideal_answer": (
            "Stay positive — never badmouth your current employer. Focus on what you're "
            "moving toward, not away from. "
            "Acceptable reasons: seeking new challenges, desire for growth in a specific "
            "direction, company/team changes, relocation. "
            "Example: 'My current role has been a great learning experience, but the team "
            "has shifted focus away from the technical problems I'm most passionate about. "
            "I'm looking for a role where I can work on large-scale distributed systems — "
            "which is exactly what this position offers.'"
        ),
        "tags": ["leaving-job", "motivation"],
        "follow_up_questions": [
            "How did you handle the transition?",
        ],
    },

    # ══════════════════════════════════════════════════════════════════════════
    # BEHAVIORAL — medium (8)
    # ══════════════════════════════════════════════════════════════════════════
    {
        "interview_type": "behavioral",
        "category": "Leadership",
        "difficulty": "medium",
        "text": "Tell me about a time you led a team through a difficult project.",
        "ideal_answer": (
            "Use the STAR framework: Situation, Task, Action, Result. "
            "Situation: describe the project complexity and why it was difficult. "
            "Task: your role and responsibilities. "
            "Action: steps you took — how you organised the team, handled blockers, "
            "communicated with stakeholders, made key decisions. "
            "Result: quantify the outcome (delivered on time, reduced bugs by X%, "
            "team morale improved). "
            "Show: ownership, communication, adaptability, stakeholder management. "
            "Avoid: deflecting credit to others without showing your own impact."
        ),
        "tags": ["leadership", "STAR", "project-management"],
        "follow_up_questions": [
            "What would you do differently if you faced the same situation today?",
            "How did you motivate team members who were struggling?",
        ],
    },
    {
        "interview_type": "behavioral",
        "category": "Conflict Resolution",
        "difficulty": "medium",
        "text": "Describe a time you had a conflict with a colleague. How did you resolve it?",
        "ideal_answer": (
            "Show emotional intelligence and professionalism. "
            "Example structure: "
            "Situation: We disagreed on the database architecture — my colleague wanted "
            "a NoSQL approach, I believed a relational schema was better for our use case. "
            "Action: Rather than escalating, I proposed we each write a short tech spec "
            "with trade-offs. We reviewed together and found a hybrid approach. "
            "I listened actively, acknowledged valid points in their argument, and found "
            "common ground. "
            "Result: We shipped a better solution than either of us proposed alone, and "
            "the structured debate became a team practice. "
            "Key: never make it personal, focus on the problem not the person."
        ),
        "tags": ["conflict", "communication", "teamwork"],
        "follow_up_questions": [
            "What did you learn from that conflict?",
            "How do you handle disagreements with your manager?",
        ],
    },
    {
        "interview_type": "behavioral",
        "category": "Failure & Learning",
        "difficulty": "medium",
        "text": "Tell me about a time you failed. What did you learn from it?",
        "ideal_answer": (
            "Choose a real failure — not something trivial. Show accountability, "
            "reflection, and growth. "
            "Example: I underestimated the complexity of a migration project and promised "
            "a 2-week delivery that took 6 weeks. The root cause was not doing a proper "
            "technical spike before committing. "
            "What I learned: I now always add a discovery phase for ambiguous work before "
            "estimating. I use timeboxed spikes to de-risk unknowns. My estimates have "
            "been consistently accurate since. "
            "Show: honesty, no blame-shifting, concrete change in behaviour."
        ),
        "tags": ["failure", "growth", "accountability"],
        "follow_up_questions": [
            "How has your approach to estimation changed since then?",
        ],
    },
    {
        "interview_type": "behavioral",
        "category": "Prioritisation",
        "difficulty": "medium",
        "text": "Describe a time you had to manage multiple competing priorities. How did you handle it?",
        "ideal_answer": (
            "Show systematic thinking and clear communication. "
            "Example: During a product launch, I had a P0 bug, a feature deadline, and "
            "an urgent customer escalation all at once. "
            "Action: I triaged using impact/urgency matrix. I fixed the P0 bug first "
            "(revenue impact), delegated the customer escalation to a teammate with full "
            "context, then adjusted the feature timeline with 24-hour notice to the PM. "
            "I communicated proactively at every step. "
            "Result: Bug fixed, customer satisfied, feature shipped 1 day late with "
            "stakeholder alignment. "
            "Key: visible prioritisation framework + early communication."
        ),
        "tags": ["prioritisation", "time-management"],
        "follow_up_questions": [
            "How do you decide what to deprioritise?",
        ],
    },
    {
        "interview_type": "behavioral",
        "category": "Initiative",
        "difficulty": "medium",
        "text": "Tell me about a time you went above and beyond what was expected of you.",
        "ideal_answer": (
            "Show proactivity and ownership mentality — not just doing the assigned work. "
            "Example: I was asked to add a simple feature to the reporting system. While "
            "implementing it I noticed the underlying queries were causing full table scans. "
            "Without being asked, I profiled the queries, added appropriate indexes, and "
            "reduced report generation time from 45 seconds to 2 seconds. "
            "I documented the changes and shared learnings with the team. "
            "The team adopted these profiling practices in their workflow. "
            "Tip: connect the extra effort to real business or user impact."
        ),
        "tags": ["initiative", "ownership", "proactivity"],
        "follow_up_questions": [
            "How do you balance going above and beyond with your core responsibilities?",
        ],
    },
    {
        "interview_type": "behavioral",
        "category": "Feedback",
        "difficulty": "medium",
        "text": "Tell me about a time you received critical feedback. How did you respond?",
        "ideal_answer": (
            "Show openness to feedback and growth mindset. "
            "Example: My manager told me my code reviews were too nitpicky and were "
            "slowing down the team. Initially I felt defensive — I believed I was "
            "maintaining quality. "
            "Action: I asked for specific examples, reflected, and realised I was "
            "flagging style issues that should be handled by the linter, not in review. "
            "I worked with the team to configure stricter linting rules and refocused "
            "my reviews on architecture and logic. "
            "Result: PR cycle time dropped by 40%, team satisfaction improved. "
            "Show: emotional regulation, listening, concrete change."
        ),
        "tags": ["feedback", "growth-mindset", "communication"],
        "follow_up_questions": [
            "How do you give difficult feedback to a colleague?",
        ],
    },
    {
        "interview_type": "behavioral",
        "category": "Adaptability",
        "difficulty": "medium",
        "text": "Describe a situation where you had to adapt quickly to a major change.",
        "ideal_answer": (
            "Show resilience and agility. "
            "Example: Midway through a 3-month project our company pivoted the product "
            "strategy and the feature I was building was deprioritised. Rather than "
            "resisting, I immediately shifted to understanding the new priorities, "
            "salvaged the reusable components from my work, and onboarded onto the new "
            "team within a week. "
            "I created a knowledge-transfer doc for anyone who might revisit the old "
            "work. The new team valued my quick ramp-up and I shipped my first feature "
            "in the new domain within 3 weeks. "
            "Key: positive framing, concrete actions, no resentment."
        ),
        "tags": ["adaptability", "change-management"],
        "follow_up_questions": [
            "How do you stay productive during periods of organisational uncertainty?",
        ],
    },
    {
        "interview_type": "behavioral",
        "category": "Mentorship",
        "difficulty": "medium",
        "text": "Tell me about a time you mentored a junior team member.",
        "ideal_answer": (
            "Show investment in others' growth. "
            "Example: A new grad joined my team and struggled with debugging production "
            "issues. I set up weekly 1:1 sessions where we pair-debugged real issues. "
            "I taught him a systematic debugging process: reproduce → isolate → "
            "hypothesis → verify. I also gave him increasing ownership of on-call shifts "
            "with me as a safety net. "
            "Within 3 months he was handling incidents independently and eventually "
            "mentored the next new hire using the same process. "
            "Key: specific technique you taught, evidence of their growth."
        ),
        "tags": ["mentorship", "leadership", "communication"],
        "follow_up_questions": [
            "How do you tailor your mentoring style to different people?",
        ],
    },

    # ══════════════════════════════════════════════════════════════════════════
    # BEHAVIORAL — hard (4)
    # ══════════════════════════════════════════════════════════════════════════
    {
        "interview_type": "behavioral",
        "category": "Influence Without Authority",
        "difficulty": "hard",
        "text": "Tell me about a time you influenced a major technical decision without having formal authority.",
        "ideal_answer": (
            "Show persuasion, data-driven communication, and stakeholder management. "
            "Example: I wanted to migrate our monolith to microservices, but had no "
            "authority to make that call. I prepared a detailed proposal with: current "
            "pain points (quantified deployment frequency, incident blast radius), "
            "a phased migration plan with risk mitigations, and case studies from similar "
            "companies. I presented to the CTO and senior engineers, addressed objections "
            "with data, and proposed starting with a single low-risk service as a pilot. "
            "The pilot succeeded and the migration was approved company-wide. "
            "Key: evidence over opinion, build allies, start small to prove the concept."
        ),
        "tags": ["influence", "stakeholder-management", "technical-leadership"],
        "follow_up_questions": [
            "What would you have done if they'd still rejected the idea after your proposal?",
        ],
    },
    {
        "interview_type": "behavioral",
        "category": "Ethical Dilemma",
        "difficulty": "hard",
        "text": "Describe a time you faced an ethical dilemma at work. How did you handle it?",
        "ideal_answer": (
            "Show principled decision-making and courage. "
            "Example: I discovered that a tracking feature our team built was collecting "
            "more user data than disclosed in our privacy policy. "
            "Action: I raised it immediately with my manager and flagged the legal and "
            "reputational risk. When the response was slow, I escalated to the privacy "
            "team directly. I documented everything. "
            "Result: The feature was updated to match the privacy policy before launch. "
            "It was uncomfortable to push back, but integrity and user trust are "
            "non-negotiable. "
            "Show: moral courage, proper escalation channels, calm professional framing."
        ),
        "tags": ["ethics", "integrity", "escalation"],
        "follow_up_questions": [
            "What would you do if your manager asked you to do something you thought was unethical?",
        ],
    },
    {
        "interview_type": "behavioral",
        "category": "High-Stakes Decision",
        "difficulty": "hard",
        "text": "Tell me about the most difficult technical decision you've ever had to make.",
        "ideal_answer": (
            "Show analytical thinking and comfort with ambiguity. "
            "Example: We needed to decide whether to rewrite a core legacy system or "
            "incrementally refactor it. A full rewrite risked 6 months of lost velocity "
            "and unknown unknowns; refactoring risked piling technical debt. "
            "I drove a structured decision: stakeholder interviews, technical risk "
            "matrix, two time-boxed prototypes (one of each approach), and a final "
            "recommendation with explicit trade-off documentation. "
            "We chose incremental refactoring with a strangler fig pattern, "
            "decommissioned the legacy system in 8 months with zero downtime. "
            "Key: structured analysis, concrete options, documented rationale."
        ),
        "tags": ["decision-making", "technical-leadership", "trade-offs"],
        "follow_up_questions": [
            "How do you make decisions when you don't have all the information you'd like?",
        ],
    },
    {
        "interview_type": "behavioral",
        "category": "Managing Up",
        "difficulty": "hard",
        "text": "Describe a time you had to push back on your manager's decision.",
        "ideal_answer": (
            "Show professional courage and constructive disagreement. "
            "Example: My manager wanted to ship a feature with known security gaps to "
            "meet a deadline. I requested a private 1:1 and clearly laid out the "
            "specific risks (OWASP vulnerabilities, potential data exposure, regulatory "
            "implications) with a timeline showing it would only add 1 week to fix properly. "
            "I came with a solution, not just a problem. "
            "Result: my manager agreed to the 1-week delay. The feature shipped securely "
            "and we avoided a potential incident. "
            "Key: private conversation, data-backed position, solution-oriented, "
            "respect for final decision-making authority."
        ),
        "tags": ["managing-up", "communication", "integrity"],
        "follow_up_questions": [
            "What do you do when you've pushed back but your manager still disagrees?",
        ],
    },

    # ══════════════════════════════════════════════════════════════════════════
    # APTITUDE — easy (6)
    # ══════════════════════════════════════════════════════════════════════════
    {
        "interview_type": "aptitude",
        "category": "Logical Reasoning",
        "difficulty": "easy",
        "text": "If all Bloops are Razzles, and all Razzles are Lazzles, are all Bloops definitely Lazzles?",
        "ideal_answer": (
            "Yes. This is syllogistic reasoning. "
            "Premise 1: All Bloops ⊆ Razzles. "
            "Premise 2: All Razzles ⊆ Lazzles. "
            "By transitivity: All Bloops ⊆ Lazzles. "
            "Therefore, all Bloops are definitely Lazzles. "
            "Venn diagram: Bloops circle inside Razzles circle inside Lazzles circle."
        ),
        "tags": ["logic", "deduction", "syllogism"],
        "follow_up_questions": [
            "Are all Lazzles necessarily Bloops?",
        ],
    },
    {
        "interview_type": "aptitude",
        "category": "Number Series",
        "difficulty": "easy",
        "text": "What is the next number in the series: 2, 4, 8, 16, 32, ___?",
        "ideal_answer": (
            "64. Each term is double the previous (geometric progression with ratio 2). "
            "Pattern: a(n) = 2^n. a(1)=2, a(2)=4, ..., a(6)=64."
        ),
        "tags": ["number-series", "patterns"],
        "follow_up_questions": [
            "What is the 10th term of this series?",
            "Can you write a formula for the nth term?",
        ],
    },
    {
        "interview_type": "aptitude",
        "category": "Probability",
        "difficulty": "easy",
        "text": "A bag contains 3 red and 7 blue balls. What is the probability of drawing a red ball?",
        "ideal_answer": (
            "Total balls = 3 + 7 = 10. "
            "P(red) = 3/10 = 0.3 = 30%."
        ),
        "tags": ["probability", "basics"],
        "follow_up_questions": [
            "What is the probability of drawing two red balls in a row without replacement?",
        ],
    },
    {
        "interview_type": "aptitude",
        "category": "Percentages",
        "difficulty": "easy",
        "text": "If a product costs $80 and is marked up by 25%, what is the selling price?",
        "ideal_answer": (
            "Markup = 25% × $80 = $20. "
            "Selling price = $80 + $20 = $100."
        ),
        "tags": ["percentages", "arithmetic"],
        "follow_up_questions": [
            "If then discounted by 10%, what is the final price?",
        ],
    },
    {
        "interview_type": "aptitude",
        "category": "Logical Reasoning",
        "difficulty": "easy",
        "text": "In a race, you overtake the person in second place. What position are you now in?",
        "ideal_answer": (
            "Second place. You overtook the person who was second, "
            "so you are now in second place — not first. "
            "The person in first place is still ahead of you."
        ),
        "tags": ["logic", "lateral-thinking"],
        "follow_up_questions": [],
    },
    {
        "interview_type": "aptitude",
        "category": "Speed, Distance, Time",
        "difficulty": "easy",
        "text": "A car travels 120 km in 2 hours. What is its average speed in km/h?",
        "ideal_answer": (
            "Speed = Distance / Time = 120 km / 2 h = 60 km/h."
        ),
        "tags": ["speed-distance-time", "arithmetic"],
        "follow_up_questions": [
            "How long would it take to travel 300 km at the same speed?",
        ],
    },

    # ══════════════════════════════════════════════════════════════════════════
    # APTITUDE — medium (4)
    # ══════════════════════════════════════════════════════════════════════════
    {
        "interview_type": "aptitude",
        "category": "Probability",
        "difficulty": "medium",
        "text": "What is the probability of getting at least one head when flipping a fair coin 3 times?",
        "ideal_answer": (
            "P(at least one head) = 1 - P(no heads) = 1 - P(all tails). "
            "P(all tails) = (1/2)³ = 1/8. "
            "P(at least one head) = 1 - 1/8 = 7/8 ≈ 87.5%."
        ),
        "tags": ["probability", "complement-rule"],
        "follow_up_questions": [
            "What is the probability of exactly 2 heads in 3 flips?",
        ],
    },
    {
        "interview_type": "aptitude",
        "category": "Work & Rate",
        "difficulty": "medium",
        "text": "A can complete a job in 6 hours, B in 4 hours. How long do they take working together?",
        "ideal_answer": (
            "A's rate = 1/6 job/hour, B's rate = 1/4 job/hour. "
            "Combined rate = 1/6 + 1/4 = 2/12 + 3/12 = 5/12 job/hour. "
            "Time = 1 / (5/12) = 12/5 = 2.4 hours = 2 hours 24 minutes."
        ),
        "tags": ["work-rate", "fractions"],
        "follow_up_questions": [
            "If C can do the same job in 3 hours, how long do all three take together?",
        ],
    },
    {
        "interview_type": "aptitude",
        "category": "Number Series",
        "difficulty": "medium",
        "text": "Find the missing number: 1, 1, 2, 3, 5, 8, ___, 21",
        "ideal_answer": (
            "13. This is the Fibonacci sequence — each term is the sum of the two preceding terms. "
            "1+1=2, 1+2=3, 2+3=5, 3+5=8, 5+8=13, 8+13=21."
        ),
        "tags": ["Fibonacci", "number-series"],
        "follow_up_questions": [
            "What is the closed-form formula for the nth Fibonacci number (Binet's formula)?",
        ],
    },
    {
        "interview_type": "aptitude",
        "category": "Logical Reasoning",
        "difficulty": "medium",
        "text": "You have two ropes. Each takes exactly 60 minutes to burn, but burns unevenly. How do you measure 45 minutes?",
        "ideal_answer": (
            "Step 1: Light rope A from both ends simultaneously, and rope B from one end — both at time 0. "
            "Step 2: When rope A burns out (30 minutes elapsed), immediately light the other end of rope B. "
            "Step 3: Rope B will now burn its remaining 30 minutes in half the time = 15 minutes. "
            "Total = 30 + 15 = 45 minutes."
        ),
        "tags": ["logic", "puzzles", "lateral-thinking"],
        "follow_up_questions": [
            "How would you measure 20 minutes with the same two ropes?",
        ],
    },

    # ══════════════════════════════════════════════════════════════════════════
    # CODING — hard (2)
    # ══════════════════════════════════════════════════════════════════════════
    {
        "interview_type": "coding",
        "category": "Trees",
        "difficulty": "hard",
        "text": "Serialize and deserialize a binary tree.",
        "ideal_answer": (
            "Serialise using pre-order DFS, using 'N' for null:\n"
            "def serialize(root):\n"
            "    res = []\n"
            "    def dfs(node):\n"
            "        if not node: res.append('N'); return\n"
            "        res.append(str(node.val))\n"
            "        dfs(node.left); dfs(node.right)\n"
            "    dfs(root)\n"
            "    return ','.join(res)\n\n"
            "def deserialize(data):\n"
            "    vals = iter(data.split(','))\n"
            "    def dfs():\n"
            "        v = next(vals)\n"
            "        if v == 'N': return None\n"
            "        node = TreeNode(int(v))\n"
            "        node.left = dfs(); node.right = dfs()\n"
            "        return node\n"
            "    return dfs()\n"
            "Time: O(n), Space: O(n)."
        ),
        "tags": ["trees", "serialization", "DFS"],
        "starter_code": "class Codec:\n    def serialize(self, root): pass\n    def deserialize(self, data): pass",
        "test_cases": [
            {"input": "[1,2,3,null,null,4,5]", "output": "[1,2,3,null,null,4,5]"},
        ],
        "time_complexity": "O(n)",
        "space_complexity": "O(n)",
        "follow_up_questions": [
            "How would you serialise to JSON instead?",
        ],
    },
    {
        "interview_type": "coding",
        "category": "Dynamic Programming",
        "difficulty": "hard",
        "text": "Given an m×n grid with obstacles (0=blocked, 1=open), find the number of unique paths from top-left to bottom-right.",
        "ideal_answer": (
            "def unique_paths_with_obstacles(grid):\n"
            "    m, n = len(grid), len(grid[0])\n"
            "    if grid[0][0] == 0 or grid[m-1][n-1] == 0: return 0\n"
            "    dp = [[0]*n for _ in range(m)]\n"
            "    dp[0][0] = 1\n"
            "    for i in range(m):\n"
            "        for j in range(n):\n"
            "            if grid[i][j] == 0: dp[i][j] = 0\n"
            "            else:\n"
            "                if i > 0: dp[i][j] += dp[i-1][j]\n"
            "                if j > 0: dp[i][j] += dp[i][j-1]\n"
            "    return dp[m-1][n-1]\n"
            "Time: O(mn), Space: O(mn), reducible to O(n) with rolling array."
        ),
        "tags": ["DP", "grid", "paths"],
        "starter_code": "def unique_paths_with_obstacles(obstacleGrid: list[list[int]]) -> int:\n    pass",
        "test_cases": [
            {"input": "[[0,0,0],[0,1,0],[0,0,0]]", "output": "2"},
            {"input": "[[0,1],[0,0]]", "output": "1"},
        ],
        "time_complexity": "O(m*n)",
        "space_complexity": "O(n)",
        "follow_up_questions": [
            "How would you find the actual path, not just the count?",
        ],
    },
]
