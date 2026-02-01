# Project Explainer: Community Feed & Leaderboard

## 1. The Tree (Efficient Comments)

### Data Modeling
We modeled comments using an **Adjacency List** pattern with a critical optimization:
- `parent`: Self-referential ForeignKey (Standard).
- `root_post`: ForeignKey to the top-level Post (Optimization).

### The "N+1" Solution
A standard recursive fetch would trigger 1 query per comment (N+1 problem). **Recursive CTEs** are complex in Django.
Instead, we use the `root_post` ID to fetch **all** nested comments in exactly **one** database query:

```python
# O(1) Database Queries
comments = Comment.objects.filter(root_post=post_id).select_related('author')
```

### Tree Reconstruction
We reconstruct the hierarchy in Python using a robust **Two-Pass O(N)** algorithm:
1.  **Pass 1**: Map all comments by ID (`{id: comment_node}`).
2.  **Pass 2**: Iterate the list, accessing `parent_id` from the map to append children to their parent's `replies` list.

**Complexity**:
- **Time**: O(N) (Linear scan).
- **Space**: O(N) (In-memory dict).
- **DB**: Constant (2 queries total for Post + Tree).

---

## 2. The Math (Dynamic Leaderboard)

### Logic
The leaderboard demands the **Top 5 users** by karma earned in the **Last 24 Hours** only.
- **Post Like**: +5 Karma to Content Author.
- **Comment Like**: +1 Karma to Content Author.

### Why no "Daily Karma" field?
Storing `daily_karma` on the `User` model is an anti-pattern here because the window ("last 24 hours") is **sliding**. A field updated at 10:00 AM becomes stale at 10:01 AM. Storing it would require complex cron jobs to "decay" scores every minute. Calculating it on-the-fly is cleaner and consistent.

### Aggregation Strategy
We avoided a massive, expensive SQL JOIN. Instead, we used a **5-Query Optimized Approach**:
1.  **Filter**: `Like` table by `created_at >= 24h_ago` (Uses DB Index).
2.  **Batch**: Group likes by `object_id` (Post/Comment IDs) in Python.
3.  **Map**: Fetch Authors for those specific Posts/Comments (2 lookups).
4.  **Sum**: `karma += count * Weight`.
5.  **Sort**: Top 5 in Python.

This heavily utilizes the `Like(created_at)` index, avoiding full-table scans.

---

## 3. The AI Audit (Self-Correction)

### The Mistake: String-based Filtering
Initial AI code proposed filtering likes using the model name string:
```python
# Risky AI Code
Like.objects.filter(content_type__model='post', ...)
```

### Why it was wrong
1.  **Performance**: Querying by string (`model='post'`) prevents efficient use of Foreign Key indexes on `ContentType`.
2.  **Fragility**: If the internal model name changes or conflicts (e.g., `feed.Post` vs `blog.Post`), the query breaks silently or returns wrong data.

### The Fix
We explicitly resolved the `ContentType` ID first, which is standard Django best practice:
```python
# Corrected Code
post_ct = ContentType.objects.get_for_model(Post)
Like.objects.filter(content_type=post_ct, ...)
```
This ensures we filter by an integer ID, which is faster and type-safe.
