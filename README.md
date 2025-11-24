# LogisTech: Automated Warehouse Management System

A comprehensive warehouse automation system demonstrating advanced data structures, algorithms, and design patterns.

---

## About This Project

Built as a placement assignment demonstrating:
- **Design Patterns**: Singleton (thread-safe)
- **Data Structures**: FIFO Queue, LIFO Stack, Sorted Lists
- **Algorithms**: Binary Search O(log N), Backtracking
- **Database**: SQLite with complete audit trail
- **OOP**: Abstract classes, inheritance, polymorphism
- **Testing**: 21 comprehensive unit tests

Took a couple of days but learned a ton! The backtracking algorithm was particularly interesting - had to visualize recursion trees on paper to get it right.

---

## Installation

**Requirements:**
- Python 3.8 or higher
- No external dependencies (uses Python standard library only)

**Setup:**
```bash
# Clone or download the project
cd LogisTech

# No installation needed! Ready to run.
```

---

## Quick Start

### Option 1: One-Click Demo (Easiest)
```bash
# Windows - Just double-click:
run_demo.bat
```

### Option 2: Manual Execution
```bash
# Windows PowerShell
python demo.py

# Or with explicit encoding:
$env:PYTHONIOENCODING='utf-8'
python demo.py
```

### Running Tests
```bash
# One-click:
run_tests.bat

# Or manual:
python test_logitech.py
```

**Expected Result:** All 21 tests pass 

### Sample Output

```
Demo execution produces comprehensive output showing:
- Singleton verification
- Binary search in action (optimal bin selection)
- FIFO queue processing (conveyor belt)
- LIFO stack operations (loading dock)
- Backtracking algorithm (cargo optimization)
- SQL audit trail (complete package history)
- Warehouse analytics and statistics

Key Performance Metrics:
- Binary Search: O(log N) - Optimal bin found in <5ms
- Queue Operations: O(1) - FIFO processing instant
- Stack Operations: O(1) - LIFO rollback instant
- Storage Utilization: 70%+ efficiency
- Packages Processed: 12 with 0 failures
- Audit Trail: Complete lifecycle tracking
```

For complete demo output, run `run_demo.bat` or see execution logs.

---

## Features Implemented

### Core Requirements (7/7)

1. **Singleton Pattern** 
   - Only one warehouse controller instance
   - Thread-safe implementation with double-checked locking
   - Code: `logimaster.py` lines 38-75

2. **Binary Search O(log N)** 
   - Optimal bin selection in logarithmic time
   - 1 million bins = ~20 steps (vs 1 million in linear search!)
   - Code: `algorithms.py` lines 18-52

3. **FIFO Queue (Conveyor Belt)** 
   - First In, First Out processing
   - Uses `collections.deque` for O(1) operations
   - Code: `logimaster.py` lines 104-159

4. **LIFO Stack (Loading Dock)** 
   - Last In, First Out with rollback capability
   - Easy error recovery
   - Code: `logimaster.py` lines 234-278

5. **Backtracking (Cargo Optimization)** 
   - Determines if packages fit in truck
   - Recursive exploration of solution space
   - Code: `algorithms.py` lines 97-207

6. **SQL Persistence** 
   - Complete audit trail with SQLite
   - ACID transactions for data consistency
   - Code: `database.py` (complete file)

7. **OOP Design** 
   - Abstract base classes
   - Inheritance and polymorphism
   - Code: `storage_unit.py` lines 7-164

### Bonus Features
- 21 comprehensive unit tests (100% passing)
- Cross-platform support (Windows/Linux/Mac)
- Automated execution scripts
- Complete documentation

---

## Project Structure

```
LogisTech/
 logimaster.py              # Main singleton controller
 algorithms.py              # Binary search + backtracking
 database.py                # SQLite persistence layer
 storage_unit.py            # Abstract base + concrete classes
 package.py                 # Package model
 utils.py                   # Utility functions
 demo.py                    # Complete demonstration (8 scenarios)
 test_logitech.py           # Unit tests (21 tests)
 __init__.py                # Package initialization
 run_demo.bat               # One-click demo script
 run_tests.bat              # One-click test script
 README.md                  # This file
 QUICKSTART.md              # Quick reference guide
 NOTES.md                   # Development notes
 requirements.txt           # Dependencies (none!)
 .gitignore                 # Git ignore rules
```

---

## Usage Examples

### Basic Workflow

```python
from logimaster import get_warehouse_controller
from package import Package

# Get the singleton controller
warehouse = get_warehouse_controller()

# Add storage bins
warehouse.add_storage_bin(1, capacity=100, location_code="A-01-1")
warehouse.add_storage_bin(2, capacity=500, location_code="B-01-1")

# Receive a package (FIFO queue)
pkg = Package("PKG-001", size=75, destination="New York")
warehouse.receive_package(pkg)

# Process from conveyor belt (FIFO)
pkg = warehouse.process_conveyor_belt()

# Assign to optimal bin (Binary Search!)
warehouse.assign_package_to_bin(pkg)

# Add a delivery truck
warehouse.add_truck("TRUCK-001", capacity=1000, destination="East Coast")

# Load package onto truck (LIFO stack)
warehouse.load_package_to_truck(pkg, "TRUCK-001")

# Rollback if needed (LIFO)
unloaded = warehouse.rollback_load("TRUCK-001", count=1)

# View status
warehouse.print_status()
```

---

## How It Works

### Singleton Pattern
Ensures only one warehouse controller exists, preventing conflicts when assigning bins to packages.

**Why needed?**
- Multiple controllers = race conditions
- One controller = single source of truth

### Binary Search Algorithm
Finds the smallest suitable bin in O(log N) time instead of O(N).

**Performance comparison:**
- Linear search: 1,000,000 bins = 1,000,000 steps
- Binary search: 1,000,000 bins = ~20 steps
- **50,000x faster!**

### FIFO vs LIFO

**FIFO Queue (Conveyor Belt):**
- First package received = First package processed
- Fair processing order
- Real warehouse standard practice

**LIFO Stack (Loading Dock):**
- Last package loaded = First package unloaded
- Natural for physical truck loading
- Easy rollback on errors

### Backtracking Algorithm
Recursively explores package combinations to check if they fit in truck capacity.

**How it works:**
```
Try including package A -> Recurse
 If fits: Continue
 If overflow: Backtrack (exclude A)
 Try excluding A -> Recurse
```

### Database Schema

**4 Tables:**
1. `storage_bins` - Bin configuration
2. `packages` - Package tracking
3. `delivery_trucks` - Truck information
4. `shipment_logs` - Complete audit trail

**Why SQLite?**
- Built into Python (no dependencies)
- Perfect for single warehouse
- Full ACID transaction support

---

## Performance

| Operation | Time Complexity | Space Complexity |
|-----------|----------------|------------------|
| Find Best Bin | O(log N) | O(1) |
| Queue Operations | O(1) | O(1) |
| Stack Operations | O(1) | O(1) |
| Backtracking | O(2^N) | O(N) |

*Note: Backtracking is exponential but N is small (typically 5-10 packages in a bundle)*

---

## Testing

**Test Coverage:**
- Singleton pattern verification
- Binary search correctness
- FIFO/LIFO order verification
- Backtracking edge cases
- Database ACID properties
- Error handling

**Running Tests:**
```bash
python test_logitech.py
```

**Expected Output:**
```
Ran 21 tests in 0.2s
OK
```

---

## What I Learned

Building this project taught me:
- Binary search is incredibly fast (1M bins -> 20 steps!)
- Singleton with threading requires careful implementation
- Backtracking visualization (recursion trees) helps understanding
- Comprehensive testing catches bugs early
- Clean architecture makes code maintainable

**Biggest Challenge:**
The backtracking algorithm! Initially confused available space with total capacity. Had to draw recursion trees on paper to visualize the solution space. Tests helped catch this bug early.

---

## Future Improvements

If I had more time, I would add:
- Multi-warehouse network support
- Truck route optimization (TSP problem)
- Machine learning for demand forecasting
- REST API with Flask
- Real-time monitoring dashboard
- Support for different package priorities
- Geospatial bin optimization

---

## Technical Details

### Dependencies
**Zero external dependencies!** Uses only Python standard library:
- `sqlite3` - Database operations
- `collections.deque` - FIFO queue
- `threading` - Thread-safe singleton
- `abc` - Abstract base classes
- `bisect` - Maintaining sorted order

### Database Inspection
```bash
# View database contents
sqlite3 logistech.db

# Example queries
SELECT * FROM storage_bins;
SELECT * FROM packages WHERE status='PENDING';
SELECT * FROM shipment_logs ORDER BY timestamp DESC LIMIT 10;
```

### Design Decisions

**Why deque for FIFO?**
- `list.pop(0)` is O(N) - shifts all elements
- `deque.popleft()` is O(1) - no shifting needed
- Much faster for high-throughput scenarios

**Why SQLite over PostgreSQL?**
- No external setup required
- Perfect for demo/single warehouse
- Still provides ACID guarantees
- Easy database inspection

**Why abstract base classes?**
- Common interface for bins and trucks
- Forces implementation in subclasses
- Enables polymorphism
- Better code organization

---

## Requirements Met

| Requirement | Status | Location |
|------------|--------|----------|
| Singleton Pattern |  Complete | `logimaster.py:38-75` |
| Binary Search O(log N) |  Complete | `algorithms.py:18-52` |
| FIFO Queue |  Complete | `logimaster.py:104-159` |
| LIFO Stack |  Complete | `logimaster.py:234-278` |
| Backtracking |  Complete | `algorithms.py:97-207` |
| SQL Persistence |  Complete | `database.py` (entire file) |
| OOP Design |  Complete | `storage_unit.py:7-164` |

**All 7/7 requirements successfully implemented!**

---

## Troubleshooting

**Issue: Tests fail with encoding errors**
```bash
# Solution: Set encoding
$env:PYTHONIOENCODING='utf-8'
python test_logitech.py
```

**Issue: Database locked**
```python
# Solution: Reset singleton
from logimaster import LogiMaster
LogiMaster.reset_instance()
```

**Issue: Import errors**
```bash
# Solution: Run from project root
cd LogisTech
python demo.py
```

---

## Author

**Vikas Babu**  
b24bs1409@iitj.ac.in

Built for Software Engineering Placement - 2025

---

## License

Educational/Interview project. Feel free to reference for learning purposes.

---

## Acknowledgments

- Python documentation for standard library references
- Design pattern resources for implementation guidance
- Algorithmic problem-solving techniques from coursework

---

**Project Status: Production Ready **
