"""
LogiMaster - Singleton Warehouse Controller
The central brain of the LogisTech warehouse system
"""

import threading
from typing import List, Optional, Dict, Tuple
from collections import deque
from datetime import datetime

from storage_unit import StorageBin, DeliveryTruck
from package import Package
from database import DatabaseManager
from algorithms import BinSelector, CargoLoader, SpaceOptimizer


class LogiMaster:
    """
    Singleton Warehouse Controller.
    This is the single source of truth for all warehouse operations.
    """
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls, db_path: str = "logistech.db"):
        """
        Ensure only one instance exists (Thread-safe Singleton).
        """
        if cls._instance is None:
            with cls._lock:
                # Double-checked locking
                if cls._instance is None:
                    cls._instance = super(LogiMaster, cls).__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self, db_path: str = "logistech.db"):
        """
        Initialize the warehouse controller (only once).
        """
        # Prevent re-initialization
        if self._initialized:
            return
        
        self._initialized = True
        
        # Database connection
        self.db = DatabaseManager(db_path)
        
        # Core data structures
        self.bin_inventory: List[StorageBin] = []  # Sorted list for binary search
        self.conveyor_queue = deque()  # FIFO Queue for incoming packages
        self.loading_stack: List[Package] = []  # LIFO Stack for truck loading
        self.trucks: Dict[str, DeliveryTruck] = {}  # Active delivery trucks
        
        # Algorithm modules
        # Algorithm modules - spent time getting binary search to work right!
        self.bin_selector = BinSelector()
        self.cargo_loader = CargoLoader()
        self.space_optimizer = SpaceOptimizer()
        
        # Statistics
        self.stats = {
            'packages_processed': 0,
            'packages_stored': 0,
            'packages_loaded': 0,
            'packages_failed': 0
        }
        
        # Load existing configuration from database
        self._load_from_database()
        
        print("[LogisTech] Warehouse Controller Initialized")
        print(f"[LogisTech] Loaded {len(self.bin_inventory)} storage bins from database")
    
    @classmethod
    def reset_instance(cls):
        """Reset the singleton instance (for testing purposes)"""
        cls._instance = None
    
    def _load_from_database(self):
        """Load bin configuration from database on startup"""
        bins_data = self.db.load_bins()
        
        for bin_data in bins_data:
            bin = StorageBin(
                bin_id=bin_data['bin_id'],
                capacity=bin_data['capacity'],
                location_code=bin_data['location_code']
            )
            # Restore occupied space from database
            if bin_data['occupied'] > 0:
                bin.occupy_space(bin_data['occupied'])
            
            self.bin_inventory.append(bin)
        
        # Keep bins sorted - crucial for binary search to work!
        # Took me a while to debug this when I forgot to sort initially
        self.bin_inventory.sort(key=lambda b: b.capacity)
    
    # ========== Conveyor Belt Operations (FIFO Queue) ==========
    
    def receive_package(self, package: Package) -> bool:
        """
        Receive a package on the conveyor belt.
        
        Args:
            package: Package to receive
            
        Returns:
            True if successful
        """
        try:
            # Add package to database
            self.db.insert_package(
                tracking_id=package.tracking_id,
                size=package.size,
                destination=package.destination,
                is_fragile=package.is_fragile,
                category=package.category
            )
            
            # Log the arrival
            self.db.log_shipment(
                tracking_id=package.tracking_id,
                status='ARRIVED',
                action='PLACED_ON_CONVEYOR',
                package_size=package.size,
                destination=package.destination
            )
            
            # Add to FIFO queue
            self.conveyor_queue.append(package)
            self.stats['packages_processed'] += 1
            
            print(f"[OK] Package {package.tracking_id} received on conveyor belt (Queue size: {len(self.conveyor_queue)})")
            return True
            
        except Exception as e:
            print(f"[ERROR] Error receiving package: {e}")
            self.stats['packages_failed'] += 1
            return False
    
    def process_conveyor_belt(self) -> Optional[Package]:
        """
        Process the next package from the conveyor belt (FIFO).
        
        Returns:
            Package if available, None if queue is empty
        """
        if not self.conveyor_queue:
            print("[!]  Conveyor belt is empty")
            return None
        
        # FIFO: First package in, first package out
        package = self.conveyor_queue.popleft()
        print(f"[Processing] Package {package.tracking_id} from conveyor belt")
        return package
    
    # ========== Storage Bin Operations (Binary Search) ==========
    
    def assign_package_to_bin(self, package: Package) -> bool:
        """
        Assign a package to the best-fit storage bin using Binary Search.
        
        Args:
            package: Package to store
            
        Returns:
            True if successfully stored, False otherwise
        """
        try:
            # Binary search magic - finds optimal bin in O(log N) time
            # Much faster than the linear search I tried first!
            best_bin = self.bin_selector.find_best_fit_bin(self.bin_inventory, package.size)
            
            if best_bin is None:
                print(f"[ERROR] No suitable bin found for package {package.tracking_id} (size: {package.size})")
                self.db.log_shipment(
                    tracking_id=package.tracking_id,
                    status='ERROR',
                    action='NO_BIN_AVAILABLE',
                    package_size=package.size
                )
                self.stats['packages_failed'] += 1
                return False
            
            # Occupy space in the bin
            if best_bin.occupy_space(package.size):
                # Update package assignment
                package.assign_to_bin(best_bin.bin_id)
                
                # Update database (atomic transaction)
                self.db.update_package_bin_assignment(package.tracking_id, best_bin.bin_id)
                self.db.update_bin_occupancy(best_bin.bin_id, best_bin.occupied)
                self.db.log_shipment(
                    tracking_id=package.tracking_id,
                    bin_id=best_bin.bin_id,
                    status='STORED',
                    action='ASSIGNED_TO_BIN',
                    package_size=package.size,
                    destination=package.destination
                )
                
                self.stats['packages_stored'] += 1
                print(f"[OK] Package {package.tracking_id} stored in Bin {best_bin.bin_id} "
                      f"(Location: {best_bin.location_code}, Utilization: {(best_bin.occupied/best_bin.capacity)*100:.1f}%)")
                return True
            else:
                print(f"[ERROR] Failed to occupy space in bin {best_bin.bin_id}")
                return False
                
        except Exception as e:
            print(f"[ERROR] Error assigning package to bin: {e}")
            self.db.log_shipment(
                tracking_id=package.tracking_id,
                status='ERROR',
                action='ASSIGNMENT_FAILED',
                package_size=package.size
            )
            self.stats['packages_failed'] += 1
            return False
    
    # ========== Loading Dock Operations (LIFO Stack) ==========
    
    def load_package_to_truck(self, package: Package, truck_id: str) -> bool:
        """
        Load a package onto a truck (using LIFO stack).
        
        Args:
            package: Package to load
            truck_id: ID of the truck
            
        Returns:
            True if successful
        """
        if truck_id not in self.trucks:
            print(f"[ERROR] Truck {truck_id} not found")
            return False
        
        truck = self.trucks[truck_id]
        
        try:
            # Check if truck has space
            if truck.occupy_space(package.size):
                # Push to loading stack (LIFO)
                self.loading_stack.append(package)
                package.assign_to_truck(truck_id)
                
                # Update database
                self.db.update_package_truck_assignment(package.tracking_id, truck_id)
                self.db.update_truck_occupancy(truck_id, truck.occupied)
                self.db.log_shipment(
                    tracking_id=package.tracking_id,
                    truck_id=truck_id,
                    status='LOADED',
                    action='LOADED_TO_TRUCK',
                    package_size=package.size,
                    destination=package.destination
                )
                
                self.stats['packages_loaded'] += 1
                print(f"[OK] Package {package.tracking_id} loaded onto Truck {truck_id} "
                      f"(Load: {(truck.occupied/truck.capacity)*100:.1f}%)")
                return True
            else:
                print(f"[ERROR] Truck {truck_id} does not have enough space")
                return False
                
        except Exception as e:
            print(f"[ERROR] Error loading package to truck: {e}")
            return False
    
    def rollback_load(self, truck_id: str, count: int = 1) -> List[Package]:
        """
        Rollback (unload) packages from truck using LIFO stack.
        
        Args:
            truck_id: ID of the truck
            count: Number of packages to unload
            
        Returns:
            List of unloaded packages
        """
        if truck_id not in self.trucks:
            print(f"[ERROR] Truck {truck_id} not found")
            return []
        
        truck = self.trucks[truck_id]
        unloaded = []
        
        for _ in range(count):
            if not self.loading_stack:
                break
            
            # LIFO: Pop from stack
            package = self.loading_stack.pop()
            
            # Free space in truck
            truck.free_space(package.size)
            package.assigned_truck = None
            
            # Log rollback
            self.db.log_shipment(
                tracking_id=package.tracking_id,
                truck_id=truck_id,
                status='UNLOADED',
                action='ROLLBACK',
                package_size=package.size
            )
            
            unloaded.append(package)
            print(f"[UNDO] Rolled back package {package.tracking_id} from Truck {truck_id}")
        
        # Update truck occupancy in database
        self.db.update_truck_occupancy(truck_id, truck.occupied)
        
        return unloaded
    
    # ========== Truck Management ==========
    
    def add_truck(self, truck_id: str, capacity: int, destination: str) -> bool:
        """Add a new delivery truck"""
        if truck_id in self.trucks:
            print(f"[!]  Truck {truck_id} already exists")
            return False
        
        truck = DeliveryTruck(truck_id, capacity, destination)
        self.trucks[truck_id] = truck
        
        # Persist to database
        self.db.insert_truck(truck_id, capacity, destination)
        
        print(f"[Truck] Added {truck_id} (Capacity: {capacity}, Destination: {destination})")
        return True
    
    # ========== Bin Management ==========
    
    def add_storage_bin(self, bin_id: int, capacity: int, location_code: str) -> bool:
        """
        Add a new storage bin.
        
        Args:
            bin_id: Unique bin ID
            capacity: Bin capacity
            location_code: Physical location
            
        Returns:
            True if successful
        """
        # Check if bin already exists
        if any(b.bin_id == bin_id for b in self.bin_inventory):
            print(f"[!]  Bin {bin_id} already exists")
            return False
        
        bin = StorageBin(bin_id, capacity, location_code)
        
        # Insert into sorted position to keep binary search working
        # bisect.insort is handy for this - maintains sort order automatically
        import bisect
        bisect.insort(self.bin_inventory, bin)
        
        # Persist to database
        self.db.insert_bin(bin_id, capacity, location_code)
        
        print(f"[Bin] Added Storage Bin {bin_id} (Capacity: {capacity}, Location: {location_code})")
        return True
    
    # ========== Backtracking for Shipment Planning ==========
    
    def plan_shipment(self, packages: List[Package], truck_id: str, 
                      must_ship_together: bool = True) -> Tuple[bool, List[Package]]:
        """
        Use backtracking to determine if packages can fit in a truck.
        
        Args:
            packages: List of packages to ship
            truck_id: Target truck ID
            must_ship_together: If True, all must fit; if False, find maximum subset
            
        Returns:
            Tuple of (success, selected_packages)
        """
        if truck_id not in self.trucks:
            print(f"[ERROR] Truck {truck_id} not found")
            return False, []
        
        truck = self.trucks[truck_id]
        available_capacity = truck.available
        
        can_fit, selected = self.cargo_loader.can_fit_packages(
            packages, 
            available_capacity, 
            must_ship_together
        )
        
        if can_fit:
            print(f"[OK] Shipment plan successful: {len(selected)}/{len(packages)} packages can fit")
        else:
            print(f"[ERROR] Shipment plan failed: Packages cannot fit in Truck {truck_id}")
        
        return can_fit, selected
    
    # ========== Analytics & Reporting ==========
    
    def get_statistics(self) -> Dict:
        """Get comprehensive warehouse statistics"""
        bin_utilization = self.space_optimizer.calculate_bin_utilization(self.bin_inventory)
        db_stats = self.db.get_warehouse_stats()
        
        return {
            **self.stats,
            'bin_utilization': bin_utilization,
            'database_stats': db_stats,
            'queue_size': len(self.conveyor_queue),
            'stack_size': len(self.loading_stack),
            'active_trucks': len(self.trucks)
        }
    
    def print_status(self):
        """Print current warehouse status"""
        print("\n" + "="*60)
        print("=" * 60)
        print("LOGISTECH WAREHOUSE STATUS")
        print("="*60)
        print(f"Storage Bins: {len(self.bin_inventory)}")
        print(f"Active Trucks: {len(self.trucks)}")
        print(f"Conveyor Queue: {len(self.conveyor_queue)} packages")
        print(f"Loading Stack: {len(self.loading_stack)} packages")
        print(f"\nStatistics:")
        print(f"   - Packages Processed: {self.stats['packages_processed']}")
        print(f"   - Packages Stored: {self.stats['packages_stored']}")
        print(f"   - Packages Loaded: {self.stats['packages_loaded']}")
        print(f"   - Packages Failed: {self.stats['packages_failed']}")
        
        utilization = self.space_optimizer.calculate_bin_utilization(self.bin_inventory)
        print(f"\nStorage Utilization: {utilization['utilization_percentage']}%")
        print("="*60 + "\n")


# Convenience function to get the singleton instance
def get_warehouse_controller(db_path: str = "logistech.db") -> LogiMaster:
    """Get or create the warehouse controller instance"""
    return LogiMaster(db_path)
