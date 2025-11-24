# LogisTech - Quick Reference

Quick commands and examples for running the project.

## Running the Demo

### Easiest Way
```bash
# Just double-click:
run_demo.bat
```

### Manual Way
```powershell
# Windows PowerShell
$env:PYTHONIOENCODING='utf-8'
python demo.py
```

## Running Tests

```bash
# One-click
run_tests.bat

# Or manual
python test_logitech.py
```

Expected: 21/21 tests pass [OK]

---

## Quick Code Examples

### Basic Usage

```python
from logimaster import get_warehouse_controller
from package import Package

# Get the warehouse controller (singleton)
warehouse = get_warehouse_controller()

# Add some storage bins
warehouse.add_storage_bin(1, capacity=100, location_code="A-01-1")
warehouse.add_storage_bin(2, capacity=500, location_code="B-01-1")

# Receive a package
pkg = Package("PKG-001", size=75, destination="New York")
warehouse.receive_package(pkg)

# Process it (FIFO queue)
pkg = warehouse.process_conveyor_belt()

# Assign to bin (uses binary search!)
warehouse.assign_package_to_bin(pkg)

# Check status
warehouse.print_status()
```

### Truck Loading

```python
# Add a delivery truck
warehouse.add_truck("TRUCK-001", capacity=1000, destination="East Coast")

# Load package
warehouse.load_package_to_truck(pkg, "TRUCK-001")

# Made a mistake? Rollback! (LIFO stack)
unloaded = warehouse.rollback_load("TRUCK-001", count=2)
```

---

## Key Concepts

### Why Singleton?
Can't have two different controllers managing the same warehouse - would cause conflicts when assigning bins.

### Binary Search - Why O(log N) matters
- Linear search: Check every bin = slow for large warehouses
- Binary search: Halve the search space each time = super fast

Example: For 1 million bins
- Linear: ~1,000,000 comparisons
- Binary: ~20 comparisons

That's 50,000x faster!

### FIFO vs LIFO
- **Conveyor Belt (FIFO)**: First package in = First package out
- **Loading Dock (LIFO)**: Last package loaded = First package unloaded

Makes sense because you can't reach packages at the back of the truck without unloading the front ones first.

### Backtracking for Cargo
Tries different combinations of packages to see if they fit in truck:
1. Try including package A
2. If it fits, recurse to package B  
3. If truck overflows, backtrack (remove A) and try different combo

Drew some trees on paper to visualize this - helped a lot!

### SQL Persistence
Everything gets logged to SQLite database:
- Bins configuration
- Package tracking
- Shipment logs (audit trail)

If system crashes and restarts, all data is still there.

---

## Performance

| Operation | Time | Why? |
|-----------|------|------|
| Find Bin | O(log N) | Binary search on sorted bins |
| Queue | O(1) | Using deque (fast!) |
| Stack | O(1) | Python lists |
| Backtrack | O(2^N) | Tries all combos (but N is small) |

---

## Common Operations

### Check Package History
```python
history = warehouse.db.get_package_history("PKG-001")
for entry in history:
    print(f"{entry['timestamp']}: {entry['action']}")
```

### View Statistics
```python
stats = warehouse.get_statistics()
print(f"Utilization: {stats['bin_utilization']['utilization_percentage']}%")
```

### Inspect Database
```bash
sqlite3 logistech.db
SELECT * FROM shipment_logs;
```

---

## Troubleshooting

### Unicode/Emoji Errors
```powershell
# Run with UTF-8 encoding
$env:PYTHONIOENCODING='utf-8'
python demo.py
```

### Database Locked
```python
from logimaster import LogiMaster
LogiMaster.reset_instance()
```

---

## Project Files

- `logimaster.py` - Main controller
- `algorithms.py` - Binary search + backtracking
- `database.py` - SQLite stuff
- `demo.py` - Shows everything working
- `test_logitech.py` - Unit tests

---

That's pretty much it! Run the demo to see it all in action.
