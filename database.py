"""
Database Manager for LogisTech
Handles all SQL operations for warehouse tracking and persistence
"""

import sqlite3
from datetime import datetime
from contextlib import contextmanager
from typing import List, Dict, Optional


class DatabaseManager:
    """
    Manages SQLite database operations for the warehouse system.
    Ensures data persistence and audit trail.
    """
    
    def __init__(self, db_path: str = "logistech.db"):
        """
        Initialize the database manager.
        
        Args:
            db_path: Path to the SQLite database file
        """
        self.db_path = db_path
        self._initialize_database()
    
    @contextmanager
    def get_connection(self):
        """
        Context manager for database connections.
        Ensures proper connection handling and automatic commit/rollback.
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Enable column access by name
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    def _initialize_database(self):
        """Create tables if they don't exist"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Storage Bins Configuration Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS storage_bins (
                    bin_id INTEGER PRIMARY KEY,
                    capacity INTEGER NOT NULL,
                    location_code TEXT NOT NULL,
                    occupied INTEGER DEFAULT 0,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Shipment Logs Table (Audit Trail)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS shipment_logs (
                    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tracking_id TEXT NOT NULL,
                    bin_id INTEGER,
                    truck_id TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    status TEXT NOT NULL,
                    action TEXT,
                    package_size INTEGER,
                    destination TEXT,
                    FOREIGN KEY (bin_id) REFERENCES storage_bins(bin_id)
                )
            """)
            
            # Delivery Trucks Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS delivery_trucks (
                    truck_id TEXT PRIMARY KEY,
                    capacity INTEGER NOT NULL,
                    destination TEXT NOT NULL,
                    occupied INTEGER DEFAULT 0,
                    status TEXT DEFAULT 'IDLE',
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Package Tracking Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS packages (
                    tracking_id TEXT PRIMARY KEY,
                    size INTEGER NOT NULL,
                    destination TEXT NOT NULL,
                    is_fragile INTEGER DEFAULT 0,
                    category TEXT DEFAULT 'general',
                    assigned_bin INTEGER,
                    assigned_truck TEXT,
                    status TEXT DEFAULT 'PENDING',
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (assigned_bin) REFERENCES storage_bins(bin_id),
                    FOREIGN KEY (assigned_truck) REFERENCES delivery_trucks(truck_id)
                )
            """)
            
            conn.commit()
    
    # ========== Storage Bin Operations ==========
    
    def insert_bin(self, bin_id: int, capacity: int, location_code: str) -> bool:
        """Insert a new storage bin into the database"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO storage_bins (bin_id, capacity, location_code)
                    VALUES (?, ?, ?)
                """, (bin_id, capacity, location_code))
                return True
        except sqlite3.IntegrityError:
            # Bin already exists
            return False
    
    def load_bins(self) -> List[Dict]:
        """Load all storage bins from the database"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT bin_id, capacity, location_code, occupied
                FROM storage_bins
                ORDER BY capacity ASC
            """)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
    
    def update_bin_occupancy(self, bin_id: int, occupied: int) -> bool:
        """Update the occupied space for a bin"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE storage_bins
                    SET occupied = ?
                    WHERE bin_id = ?
                """, (occupied, bin_id))
                return cursor.rowcount > 0
        except Exception:
            return False
    
    # ========== Package Operations ==========
    
    def insert_package(self, tracking_id: str, size: int, destination: str,
                       is_fragile: bool = False, category: str = "general") -> bool:
        """Insert a new package into the database"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO packages (tracking_id, size, destination, is_fragile, category)
                    VALUES (?, ?, ?, ?, ?)
                """, (tracking_id, size, destination, 1 if is_fragile else 0, category))
                return True
        except sqlite3.IntegrityError:
            return False
    
    def update_package_bin_assignment(self, tracking_id: str, bin_id: int) -> bool:
        """Update package bin assignment"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE packages
                    SET assigned_bin = ?, status = 'STORED', updated_at = ?
                    WHERE tracking_id = ?
                """, (bin_id, datetime.now().isoformat(), tracking_id))
                return cursor.rowcount > 0
        except Exception:
            return False
    
    def update_package_truck_assignment(self, tracking_id: str, truck_id: str) -> bool:
        """Update package truck assignment"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE packages
                    SET assigned_truck = ?, status = 'LOADED', updated_at = ?
                    WHERE tracking_id = ?
                """, (truck_id, datetime.now().isoformat(), tracking_id))
                return cursor.rowcount > 0
        except Exception:
            return False
    
    # ========== Shipment Logs (Audit Trail) ==========
    
    def log_shipment(self, tracking_id: str, status: str, action: str,
                     bin_id: Optional[int] = None, truck_id: Optional[str] = None,
                     package_size: Optional[int] = None, destination: Optional[str] = None) -> bool:
        """
        Log a shipment event for audit trail.
        
        Args:
            tracking_id: Package tracking ID
            status: Current status (ARRIVED, STORED, LOADED, SHIPPED, ERROR, etc.)
            action: Action taken (ASSIGNED_TO_BIN, LOADED_TO_TRUCK, etc.)
            bin_id: Associated bin ID (if applicable)
            truck_id: Associated truck ID (if applicable)
            package_size: Size of the package
            destination: Destination address
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO shipment_logs 
                    (tracking_id, bin_id, truck_id, status, action, package_size, destination)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (tracking_id, bin_id, truck_id, status, action, package_size, destination))
                return True
        except Exception as e:
            print(f"Error logging shipment: {e}")
            return False
    
    def get_package_history(self, tracking_id: str) -> List[Dict]:
        """Get the complete history of a package"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM shipment_logs
                WHERE tracking_id = ?
                ORDER BY timestamp ASC
            """, (tracking_id,))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
    
    # ========== Truck Operations ==========
    
    def insert_truck(self, truck_id: str, capacity: int, destination: str) -> bool:
        """Insert a new delivery truck"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO delivery_trucks (truck_id, capacity, destination)
                    VALUES (?, ?, ?)
                """, (truck_id, capacity, destination))
                return True
        except sqlite3.IntegrityError:
            return False
    
    def update_truck_occupancy(self, truck_id: str, occupied: int, status: str = None) -> bool:
        """Update truck occupancy and optionally status"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                if status:
                    cursor.execute("""
                        UPDATE delivery_trucks
                        SET occupied = ?, status = ?
                        WHERE truck_id = ?
                    """, (occupied, status, truck_id))
                else:
                    cursor.execute("""
                        UPDATE delivery_trucks
                        SET occupied = ?
                        WHERE truck_id = ?
                    """, (occupied, truck_id))
                return cursor.rowcount > 0
        except Exception:
            return False
    
    # ========== Analytics & Reporting ==========
    
    def get_warehouse_stats(self) -> Dict:
        """Get overall warehouse statistics"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Total bins and capacity
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_bins,
                    SUM(capacity) as total_capacity,
                    SUM(occupied) as total_occupied
                FROM storage_bins
            """)
            bin_stats = dict(cursor.fetchone())
            
            # Total packages
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_packages,
                    SUM(CASE WHEN status = 'STORED' THEN 1 ELSE 0 END) as stored,
                    SUM(CASE WHEN status = 'LOADED' THEN 1 ELSE 0 END) as loaded,
                    SUM(CASE WHEN status = 'PENDING' THEN 1 ELSE 0 END) as pending
                FROM packages
            """)
            package_stats = dict(cursor.fetchone())
            
            # Total trucks
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_trucks,
                    SUM(capacity) as truck_capacity,
                    SUM(occupied) as truck_occupied
                FROM delivery_trucks
            """)
            truck_stats = dict(cursor.fetchone())
            
            return {
                **bin_stats,
                **package_stats,
                **truck_stats
            }
    
    def clear_all_data(self):
        """Clear all data from tables (for testing purposes)"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM shipment_logs")
            cursor.execute("DELETE FROM packages")
            cursor.execute("DELETE FROM delivery_trucks")
            cursor.execute("DELETE FROM storage_bins")
            conn.commit()
