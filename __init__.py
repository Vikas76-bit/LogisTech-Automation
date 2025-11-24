"""
LogisTech: Automated Warehouse System
A centralized warehouse orchestration system for efficient inventory management

Core Components:
- LogiMaster: Singleton warehouse controller
- StorageUnit: Abstract base class for bins and trucks
- Package: Item/package model
- DatabaseManager: SQL persistence layer
- Algorithms: Binary search, backtracking, optimization

Author: Vikas Babu
Email: b24bs1409@iitj.ac.in
"""

__version__ = "1.0.0"
__author__ = "Vikas Babu"
__email__ = "b24bs1409@iitj.ac.in"

from .logimaster import LogiMaster, get_warehouse_controller
from .storage_unit import StorageUnit, StorageBin, DeliveryTruck
from .package import Package
from .database import DatabaseManager
from .algorithms import BinSelector, CargoLoader, SpaceOptimizer

__all__ = [
    'LogiMaster',
    'get_warehouse_controller',
    'StorageUnit',
    'StorageBin',
    'DeliveryTruck',
    'Package',
    'DatabaseManager',
    'BinSelector',
    'CargoLoader',
    'SpaceOptimizer',
]
