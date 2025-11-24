"""
Algorithmic Modules for LogisTech
Contains binary search, backtracking, and optimization algorithms
"""

from typing import List, Optional, Tuple
from storage_unit import StorageBin
from package import Package


class BinSelector:
    """
    Module A: Best-Fit Bin Selector using Binary Search
    Finds the smallest bin that can fit a package in O(log N) time
    """
    
    @staticmethod
    def find_best_fit_bin(sorted_bins: List[StorageBin], package_size: int) -> Optional[StorageBin]:
        """
        Find the smallest bin that can accommodate the package.
        
        Uses binary search on sorted bins (by capacity).
        Time Complexity: O(log N)
        
        Args:
            sorted_bins: List of StorageBins sorted by capacity
            package_size: Size of the package to fit
            
        Returns:
            StorageBin if found, None if no suitable bin exists
        """
        if not sorted_bins or package_size <= 0:
            return None
        
        # Binary search to find the smallest bin with enough capacity
        left, right = 0, len(sorted_bins) - 1
        result = None
        
        while left <= right:
            mid = (left + right) // 2
            bin_available = sorted_bins[mid].available
            
            if bin_available >= package_size:
                # This bin can fit the package
                result = sorted_bins[mid]
                # Try to find a smaller bin
                right = mid - 1
            else:
                # Need a larger bin
                left = mid + 1
        
        return result
    
    @staticmethod
    def find_best_fit_with_index(sorted_bins: List[StorageBin], package_size: int) -> Tuple[Optional[StorageBin], int]:
        """
        Find the best fit bin and return both the bin and its index.
        
        Args:
            sorted_bins: List of StorageBins sorted by capacity
            package_size: Size of the package to fit
            
        Returns:
            Tuple of (StorageBin, index) if found, (None, -1) otherwise
        """
        if not sorted_bins or package_size <= 0:
            return None, -1
        
        left, right = 0, len(sorted_bins) - 1
        result_bin = None
        result_index = -1
        
        while left <= right:
            mid = (left + right) // 2
            bin_available = sorted_bins[mid].available
            
            if bin_available >= package_size:
                result_bin = sorted_bins[mid]
                result_index = mid
                right = mid - 1
            else:
                left = mid + 1
        
        return result_bin, result_index


class CargoLoader:
    """
    Module B: Cargo Loader using Backtracking
    Determines if a set of packages can fit into a truck using backtracking
    """
    
    def __init__(self):
        self.solutions = []
        self.current_solution = []
    
    def can_fit_packages(self, packages: List[Package], truck_capacity: int, 
                         must_ship_together: bool = True) -> Tuple[bool, List[Package]]:
        """
        Determine if packages can fit in the truck using backtracking.
        
        Args:
            packages: List of packages to fit
            truck_capacity: Available capacity in the truck
            must_ship_together: If True, all packages must fit; if False, find maximum subset
            
        Returns:
            Tuple of (can_fit: bool, selected_packages: List[Package])
        """
        if must_ship_together:
            # All packages must fit
            total_size = sum(pkg.size for pkg in packages)
            if total_size <= truck_capacity:
                return True, packages
            return False, []
        else:
            # Find maximum subset that can fit
            self.solutions = []
            self.current_solution = []
            self._backtrack_optimize(packages, 0, truck_capacity, 0)
            
            if self.solutions:
                # Return the solution with maximum packages
                best_solution = max(self.solutions, key=lambda x: len(x))
                return True, best_solution
            return False, []
    
    def _backtrack_optimize(self, packages: List[Package], index: int, 
                           remaining_capacity: int, current_size: int):
        """
        Backtracking helper to find optimal package combinations.
        
        Args:
            packages: All available packages
            index: Current package index
            remaining_capacity: Remaining truck capacity
            current_size: Current total size
        """
        # Base case: we've considered all packages
        if index == len(packages):
            if self.current_solution:
                self.solutions.append(self.current_solution[:])
            return
        
        # Try including current package
        if packages[index].size <= remaining_capacity:
            self.current_solution.append(packages[index])
            self._backtrack_optimize(
                packages, 
                index + 1, 
                remaining_capacity - packages[index].size,
                current_size + packages[index].size
            )
            self.current_solution.pop()  # Backtrack - this part took me a while to understand!
        
        # Try excluding current package
        self._backtrack_optimize(packages, index + 1, remaining_capacity, current_size)
    
    def find_fragile_bundle_fit(self, fragile_bundles: List[List[Package]], 
                                truck_capacity: int) -> Tuple[bool, List[List[Package]]]:
        """
        Determine which fragile bundles can fit together.
        Bundles must be shipped together (all or nothing).
        
        Args:
            fragile_bundles: List of package bundles (each bundle must ship together)
            truck_capacity: Available truck capacity
            
        Returns:
            Tuple of (can_fit: bool, selected_bundles: List[List[Package]])
        """
        self.solutions = []
        self.current_solution = []
        self._backtrack_bundles(fragile_bundles, 0, truck_capacity)
        
        if self.solutions:
            # Find the solution with maximum total packages
            best_solution = max(self.solutions, key=lambda x: sum(len(bundle) for bundle in x))
            return True, best_solution
        return False, []
    
    def _backtrack_bundles(self, bundles: List[List[Package]], index: int, remaining_capacity: int):
        """
        Backtracking for bundle selection.
        
        Args:
            bundles: List of package bundles
            index: Current bundle index
            remaining_capacity: Remaining capacity
        """
        # Always save current solution (even if empty)
        self.solutions.append(self.current_solution[:])
        
        # Base case
        if index == len(bundles):
            return
        
        # Try including current bundle
        bundle_size = sum(pkg.size for pkg in bundles[index])
        if bundle_size <= remaining_capacity:
            self.current_solution.append(bundles[index])
            self._backtrack_bundles(bundles, index + 1, remaining_capacity - bundle_size)
            self.current_solution.pop()  # Backtrack
        
        # Try excluding current bundle
        self._backtrack_bundles(bundles, index + 1, remaining_capacity)


class SpaceOptimizer:
    """
    Additional optimization algorithms for warehouse space management
    """
    
    @staticmethod
    def calculate_bin_utilization(bins: List[StorageBin]) -> dict:
        """
        Calculate utilization statistics for all bins.
        
        Returns:
            Dictionary with utilization metrics
        """
        if not bins:
            return {
                'total_capacity': 0,
                'total_occupied': 0,
                'utilization_percentage': 0,
                'wasted_space': 0
            }
        
        total_capacity = sum(bin.capacity for bin in bins)
        total_occupied = sum(bin.occupied for bin in bins)
        
        return {
            'total_capacity': total_capacity,
            'total_occupied': total_occupied,
            'utilization_percentage': round((total_occupied / total_capacity) * 100, 2) if total_capacity > 0 else 0,
            'wasted_space': total_capacity - total_occupied,
            'average_bin_utilization': round(
                sum((bin.occupied / bin.capacity) * 100 for bin in bins if bin.capacity > 0) / len(bins), 2
            ) if bins else 0
        }
    
    @staticmethod
    def suggest_bin_reallocation(bins: List[StorageBin], threshold: float = 20.0) -> List[dict]:
        """
        Suggest bin reallocations for underutilized bins.
        
        Args:
            bins: List of storage bins
            threshold: Minimum utilization percentage threshold
            
        Returns:
            List of suggestions for reallocation
        """
        suggestions = []
        
        for bin in bins:
            if bin.capacity > 0:
                utilization = (bin.occupied / bin.capacity) * 100
                if 0 < utilization < threshold:
                    suggestions.append({
                        'bin_id': bin.bin_id,
                        'current_utilization': round(utilization, 2),
                        'occupied': bin.occupied,
                        'capacity': bin.capacity,
                        'suggestion': f"Consider reallocating {bin.occupied} units to smaller bin"
                    })
        
        return suggestions
