# Development Notes

## Initial Thoughts (22 Nov)

Started analyzing requirements:
- Need Singleton for warehouse controller
- Binary search for bin selection (sorting required!)
- Queue for FIFO, Stack for LIFO
- Backtracking for cargo optimization

## Challenges Faced

### Binary Search Implementation
Initially tried linear search, but realized for 1M bins it would be too slow.
Switched to binary search - had to ensure bins stay sorted.

### Backtracking Algorithm
This was tricky! Had to think through:
- When to include a package?
- When to backtrack?
- How to avoid infinite loops?

Drew some recursion trees on paper to visualize it.

### Database Design
Had to decide between:
- One big table vs normalized tables
- Went with 4 tables for better organization
- Added foreign keys for referential integrity

### Testing
Wrote tests as I went along. Some edge cases:
- What if bin is full?
- What if truck has no space?
- What if backtracking finds no solution?

## Future Improvements
- Add multi-threading for concurrent processing
- Implement truck route optimization
- Add ML for demand prediction
- Create REST API
- Build real-time dashboard

## Key Learnings
- Design patterns are powerful but need careful implementation
- Testing catches bugs early (saved me multiple times!)
- Documentation helps organize thoughts
- Breaking down complex problems into smaller parts works!

---
Personal project for Software Engineering Placement
