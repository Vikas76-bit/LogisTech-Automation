"""
Abstract Base Class for Storage Units
This module defines the base class for all storage units (Bins, Trucks, etc.)
"""

from abc import ABC, abstractmethod


class StorageUnit(ABC):
    """
    Abstract base class for all storage units in the warehouse.
    Provides common interface for space management.
    """
    
    def __init__(self, unit_id: str, capacity: int):
        """
        Initialize a storage unit.
        
        Args:
            unit_id: Unique identifier for the storage unit
            capacity: Maximum capacity in arbitrary units
        """
        self._unit_id = unit_id
        self._capacity = capacity
        self._occupied = 0
    
    @property
    def unit_id(self) -> str:
        """Get the unit ID"""
        return self._unit_id
    
    @property
    def capacity(self) -> int:
        """Get the total capacity"""
        return self._capacity
    
    @property
    def occupied(self) -> int:
        """Get the currently occupied space"""
        return self._occupied
    
    @property
    def available(self) -> int:
        """Get the available space"""
        return self._capacity - self._occupied
    
    def occupy_space(self, amount: int) -> bool:
        """
        Occupy space in this storage unit.
        
        Args:
            amount: Amount of space to occupy
            
        Returns:
            True if successful, False if insufficient space
        """
        if amount <= 0:
            raise ValueError("Amount must be positive")
        
        if self._occupied + amount <= self._capacity:
            self._occupied += amount
            return True
        return False
    
    def free_space(self, amount: int) -> bool:
        """
        Free up space in this storage unit.
        
        Args:
            amount: Amount of space to free
            
        Returns:
            True if successful, False if invalid amount
        """
        if amount <= 0:
            raise ValueError("Amount must be positive")
        
        if amount <= self._occupied:
            self._occupied -= amount
            return True
        return False
    
    @abstractmethod
    def get_info(self) -> dict:
        """Get detailed information about this storage unit"""
        pass


class StorageBin(StorageUnit):
    """
    Concrete implementation of a storage bin.
    Supports comparison operations for binary search.
    """
    
    def __init__(self, bin_id: int, capacity: int, location_code: str):
        """
        Initialize a storage bin.
        
        Args:
            bin_id: Unique bin identifier
            capacity: Maximum capacity
            location_code: Physical location code (e.g., "A-12-3")
        """
        super().__init__(f"BIN-{bin_id}", capacity)
        self.bin_id = bin_id
        self.location_code = location_code
    
    def __lt__(self, other):
        """Less than comparison based on capacity (for sorting)"""
        if not isinstance(other, StorageBin):
            return NotImplemented
        return self.capacity < other.capacity
    
    def __le__(self, other):
        """Less than or equal comparison"""
        if not isinstance(other, StorageBin):
            return NotImplemented
        return self.capacity <= other.capacity
    
    def __gt__(self, other):
        """Greater than comparison"""
        if not isinstance(other, StorageBin):
            return NotImplemented
        return self.capacity > other.capacity
    
    def __ge__(self, other):
        """Greater than or equal comparison"""
        if not isinstance(other, StorageBin):
            return NotImplemented
        return self.capacity >= other.capacity
    
    def __eq__(self, other):
        """Equality comparison"""
        if not isinstance(other, StorageBin):
            return NotImplemented
        return self.bin_id == other.bin_id
    
    def __repr__(self):
        return f"StorageBin(id={self.bin_id}, capacity={self.capacity}, location={self.location_code}, occupied={self.occupied})"
    
    def get_info(self) -> dict:
        """Get detailed information about this bin"""
        return {
            'bin_id': self.bin_id,
            'capacity': self.capacity,
            'occupied': self.occupied,
            'available': self.available,
            'location_code': self.location_code,
            'utilization': round((self.occupied / self.capacity) * 100, 2) if self.capacity > 0 else 0
        }


class DeliveryTruck(StorageUnit):
    """
    Concrete implementation of a delivery truck.
    """
    
    def __init__(self, truck_id: str, capacity: int, destination: str):
        """
        Initialize a delivery truck.
        
        Args:
            truck_id: Unique truck identifier
            capacity: Maximum cargo capacity
            destination: Destination address/code
        """
        super().__init__(truck_id, capacity)
        self.destination = destination
    
    def __repr__(self):
        return f"DeliveryTruck(id={self.unit_id}, capacity={self.capacity}, destination={self.destination}, occupied={self.occupied})"
    
    def get_info(self) -> dict:
        """Get detailed information about this truck"""
        return {
            'truck_id': self.unit_id,
            'capacity': self.capacity,
            'occupied': self.occupied,
            'available': self.available,
            'destination': self.destination,
            'load_percentage': round((self.occupied / self.capacity) * 100, 2) if self.capacity > 0 else 0
        }
