# LogisTech - Quick Commands Reference
# For Demo and Testing

## Demo Commands

### Windows PowerShell (Recommended)
```powershell
# Navigate to project
cd c:\Users\vikas\Desktop\Placement\LogisTech

# Run demo (with UTF-8 encoding)
$env:PYTHONIOENCODING='utf-8'; python demo.py

# Run tests
$env:PYTHONIOENCODING='utf-8'; python test_logitech.py
```

### One-Click Scripts (EASIEST!)
```
Double-click: run_demo.bat    -> Runs complete demo
Double-click: run_tests.bat   -> Runs all tests
```

---

## Quick Usage Examples

### Example 1: Custom Warehouse Setup
```python
from logimaster import get_warehouse_controller
from package import Package

# Get controller
warehouse = get_warehouse_controller()

# Add bins
warehouse.add_storage_bin(1, capacity=100, location_code="A-01-1")
warehouse.add_storage_bin(2, capacity=500, location_code="B-01-1")

# Add package
pkg = Package("PKG-001", size=75, destination="New York")
warehouse.receive_package(pkg)

# Process
pkg = warehouse.process_conveyor_belt()
warehouse.assign_package_to_bin(pkg)

# View status
warehouse.print_status()
```

### Example 2: Truck Loading Demo
```python
# Add truck
warehouse.add_truck("TRUCK-001", capacity=1000, destination="East Coast")

# Load packages
warehouse.load_package_to_truck(pkg, "TRUCK-001")

# Rollback if needed
unloaded = warehouse.rollback_load("TRUCK-001", count=2)
```

---

## Testing Commands

### Run All Tests
```powershell
python test_logitech.py
```

### Run Specific Test Class
```powershell
python test_logitech.py TestBinarySearch
```

---

## Database Inspection

### View Database (SQLite Browser)
```powershell
sqlite3 logistech.db
```

### SQL Queries
```sql
-- View all packages
SELECT * FROM packages;

-- View shipment logs
SELECT * FROM shipment_logs ORDER BY timestamp DESC;

-- View bin utilization
SELECT bin_id, capacity, occupied, 
       ROUND((occupied * 100.0 / capacity), 2) as utilization
FROM storage_bins
ORDER BY utilization DESC;
```

---

## Project Structure Quick Reference

```
LogisTech/
 logimaster.py       - Main controller
 algorithms.py       - Binary Search + Backtracking
 database.py         - SQL persistence
 demo.py            - Complete demo
 test_logitech.py   - Unit tests
 run_demo.bat       - One-click demo
 run_tests.bat      - One-click tests
```

---

## Presentation Flow

1. **Start with one-click**: Use `run_demo.bat`
2. **Show tests**: Use `run_tests.bat`
3. **Code walkthrough**: Open `logimaster.py` in VS Code
4. **Explain design**: Reference QUICKSTART.md


---

## Troubleshooting

### If encoding error:
```powershell
$env:PYTHONIOENCODING='utf-8'
```

### If database locked:
```python
from logimaster import LogiMaster
LogiMaster.reset_instance()
```

### Clear database:
```python
warehouse.db.clear_all_data()
```

---

## Performance Metrics

| Operation | Time | Space |
|-----------|------|-------|
| Find Bin | O(log N) | O(1) |
| Queue Op | O(1) | O(1) |
| Stack Op | O(1) | O(1) |
| Backtrack | O(2^N) | O(N) |

---

**Quick Copy-Paste Ready!** [OK]
