"""
Package Model
Represents an item/package that needs to be stored and shipped
"""


class Package:
    """
    Represents a package in the warehouse system.
    """
    
    def __init__(self, tracking_id: str, size: int, destination: str, 
                 is_fragile: bool = False, category: str = "general"):
        """
        Initialize a package.
        
        Args:
            tracking_id: Unique tracking identifier
            size: Size/volume of the package in arbitrary units
            destination: Delivery destination
            is_fragile: Whether the package is fragile
            category: Package category (electronics, clothing, fragile, etc.)
        """
        if size <= 0:
            raise ValueError("Package size must be positive")
        
        self.tracking_id = tracking_id
        self.size = size
        self.destination = destination
        self.is_fragile = is_fragile
        self.category = category
        self.assigned_bin = None  # Will be set when package is stored
        self.assigned_truck = None  # Will be set when loaded onto truck
        
    def __repr__(self):
        return (f"Package(tracking_id='{self.tracking_id}', "
                f"size={self.size}, destination='{self.destination}', "
                f"fragile={self.is_fragile})")
    
    def get_info(self) -> dict:
        """Get detailed information about this package"""
        return {
            'tracking_id': self.tracking_id,
            'size': self.size,
            'destination': self.destination,
            'is_fragile': self.is_fragile,
            'category': self.category,
            'assigned_bin': self.assigned_bin,
            'assigned_truck': self.assigned_truck
        }
    
    def assign_to_bin(self, bin_id: int):
        """Assign this package to a storage bin"""
        self.assigned_bin = bin_id
    
    def assign_to_truck(self, truck_id: str):
        """Assign this package to a delivery truck"""
        self.assigned_truck = truck_id
