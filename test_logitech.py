"""
Unit Tests for LogisTech Warehouse System
Run with: python -m pytest test_logitech.py
Or simply: python test_logitech.py
"""

import unittest
import os
from logimaster import LogiMaster, get_warehouse_controller
from storage_unit import StorageBin, DeliveryTruck
from package import Package
from algorithms import BinSelector, CargoLoader
from database import DatabaseManager


class TestSingletonPattern(unittest.TestCase):
    """Test Singleton Pattern Implementation"""
    
    def setUp(self):
        """Reset singleton before each test"""
        LogiMaster.reset_instance()
    
    def test_singleton_same_instance(self):
        """Test that only one instance exists"""
        controller1 = get_warehouse_controller("test_singleton.db")
        controller2 = get_warehouse_controller("test_singleton.db")
        
        self.assertIs(controller1, controller2)
        self.assertEqual(id(controller1), id(controller2))
    
    def test_singleton_initialization_once(self):
        """Test that initialization happens only once"""
        controller1 = get_warehouse_controller("test_init.db")
        initial_bins = len(controller1.bin_inventory)
        
        controller1.add_storage_bin(999, 1000, "TEST-LOC")
        
        controller2 = get_warehouse_controller("test_init.db")
        self.assertEqual(len(controller2.bin_inventory), initial_bins + 1)
    
    def tearDown(self):
        """Clean up test databases"""
        for db in ["test_singleton.db", "test_init.db"]:
            if os.path.exists(db):
                os.remove(db)


class TestStorageUnit(unittest.TestCase):
    """Test Storage Unit Classes"""
    
    def test_storage_bin_creation(self):
        """Test StorageBin creation"""
        bin = StorageBin(1, 100, "A-01-1")
        self.assertEqual(bin.bin_id, 1)
        self.assertEqual(bin.capacity, 100)
        self.assertEqual(bin.location_code, "A-01-1")
        self.assertEqual(bin.occupied, 0)
        self.assertEqual(bin.available, 100)
    
    def test_storage_bin_comparison(self):
        """Test StorageBin comparison operators"""
        bin1 = StorageBin(1, 100, "A-01")
        bin2 = StorageBin(2, 200, "A-02")
        bin3 = StorageBin(3, 100, "A-03")
        
        self.assertLess(bin1, bin2)
        self.assertGreater(bin2, bin1)
        self.assertLessEqual(bin1, bin3)
    
    def test_occupy_space(self):
        """Test space occupation"""
        bin = StorageBin(1, 100, "A-01")
        
        self.assertTrue(bin.occupy_space(50))
        self.assertEqual(bin.occupied, 50)
        self.assertEqual(bin.available, 50)
        
        self.assertTrue(bin.occupy_space(30))
        self.assertEqual(bin.occupied, 80)
        
        # Cannot exceed capacity
        self.assertFalse(bin.occupy_space(30))
        self.assertEqual(bin.occupied, 80)
    
    def test_free_space(self):
        """Test space freeing"""
        bin = StorageBin(1, 100, "A-01")
        bin.occupy_space(80)
        
        self.assertTrue(bin.free_space(30))
        self.assertEqual(bin.occupied, 50)
        
        # Cannot free more than occupied
        self.assertFalse(bin.free_space(60))
        self.assertEqual(bin.occupied, 50)


class TestPackage(unittest.TestCase):
    """Test Package Class"""
    
    def test_package_creation(self):
        """Test package creation"""
        pkg = Package("PKG-001", 50, "New York", is_fragile=True, category="electronics")
        
        self.assertEqual(pkg.tracking_id, "PKG-001")
        self.assertEqual(pkg.size, 50)
        self.assertEqual(pkg.destination, "New York")
        self.assertTrue(pkg.is_fragile)
        self.assertEqual(pkg.category, "electronics")
    
    def test_package_invalid_size(self):
        """Test that invalid size raises error"""
        with self.assertRaises(ValueError):
            Package("PKG-001", -10, "New York")
        
        with self.assertRaises(ValueError):
            Package("PKG-001", 0, "New York")
    
    def test_package_assignment(self):
        """Test package bin and truck assignment"""
        pkg = Package("PKG-001", 50, "New York")
        
        self.assertIsNone(pkg.assigned_bin)
        self.assertIsNone(pkg.assigned_truck)
        
        pkg.assign_to_bin(5)
        self.assertEqual(pkg.assigned_bin, 5)
        
        pkg.assign_to_truck("TRUCK-001")
        self.assertEqual(pkg.assigned_truck, "TRUCK-001")


class TestBinarySearch(unittest.TestCase):
    """Test Binary Search Algorithm"""
    
    def setUp(self):
        """Create sorted bins for testing"""
        self.bins = [
            StorageBin(1, 50, "A-01"),
            StorageBin(2, 100, "A-02"),
            StorageBin(3, 150, "A-03"),
            StorageBin(4, 200, "B-01"),
            StorageBin(5, 500, "B-02"),
        ]
        self.selector = BinSelector()
    
    def test_find_best_fit_exact(self):
        """Test finding exact fit"""
        result = self.selector.find_best_fit_bin(self.bins, 100)
        self.assertIsNotNone(result)
        self.assertEqual(result.capacity, 100)
    
    def test_find_best_fit_smallest(self):
        """Test finding smallest suitable bin"""
        result = self.selector.find_best_fit_bin(self.bins, 75)
        self.assertIsNotNone(result)
        self.assertEqual(result.capacity, 100)  # Smallest that fits
    
    def test_find_best_fit_none(self):
        """Test when no bin fits"""
        result = self.selector.find_best_fit_bin(self.bins, 600)
        self.assertIsNone(result)
    
    def test_binary_search_with_occupied_space(self):
        """Test binary search with partially filled bins"""
        # Occupy space in the 100-capacity bin
        self.bins[1].occupy_space(50)  # 50 available
        
        # Package of size 60 should skip bin 2 and go to bin 3
        result = self.selector.find_best_fit_bin(self.bins, 60)
        self.assertIsNotNone(result)
        self.assertEqual(result.capacity, 150)


class TestBacktracking(unittest.TestCase):
    """Test Backtracking Algorithm"""
    
    def setUp(self):
        """Create packages for testing"""
        self.loader = CargoLoader()
    
    def test_all_packages_fit(self):
        """Test when all packages can fit"""
        packages = [
            Package("P1", 100, "NY"),
            Package("P2", 150, "NY"),
            Package("P3", 200, "NY"),
        ]
        
        can_fit, selected = self.loader.can_fit_packages(packages, 500, must_ship_together=True)
        
        self.assertTrue(can_fit)
        self.assertEqual(len(selected), 3)
    
    def test_packages_dont_fit(self):
        """Test when packages cannot fit together"""
        packages = [
            Package("P1", 300, "NY"),
            Package("P2", 250, "NY"),
            Package("P3", 200, "NY"),
        ]
        
        can_fit, selected = self.loader.can_fit_packages(packages, 500, must_ship_together=True)
        
        self.assertFalse(can_fit)
        self.assertEqual(len(selected), 0)
    
    def test_partial_fit(self):
        """Test finding maximum subset that fits"""
        packages = [
            Package("P1", 200, "NY"),
            Package("P2", 250, "NY"),
            Package("P3", 150, "NY"),
        ]
        
        can_fit, selected = self.loader.can_fit_packages(packages, 400, must_ship_together=False)
        
        self.assertTrue(can_fit)
        # Should select P2 + P3 = 400 or P1 + P3 = 350
        total_size = sum(p.size for p in selected)
        self.assertLessEqual(total_size, 400)


class TestConveyorBelt(unittest.TestCase):
    """Test FIFO Queue (Conveyor Belt)"""
    
    def setUp(self):
        """Set up controller"""
        LogiMaster.reset_instance()
        self.controller = get_warehouse_controller("test_conveyor.db")
        self.controller.db.clear_all_data()
    
    def test_fifo_order(self):
        """Test FIFO processing order"""
        packages = [
            Package("P1", 50, "NY"),
            Package("P2", 60, "LA"),
            Package("P3", 70, "CHI"),
        ]
        
        # Add to queue
        for pkg in packages:
            self.controller.receive_package(pkg)
        
        # Process should be in FIFO order
        p1 = self.controller.process_conveyor_belt()
        self.assertEqual(p1.tracking_id, "P1")
        
        p2 = self.controller.process_conveyor_belt()
        self.assertEqual(p2.tracking_id, "P2")
        
        p3 = self.controller.process_conveyor_belt()
        self.assertEqual(p3.tracking_id, "P3")
    
    def tearDown(self):
        """Clean up"""
        if os.path.exists("test_conveyor.db"):
            os.remove("test_conveyor.db")


class TestLoadingStack(unittest.TestCase):
    """Test LIFO Stack (Loading Dock)"""
    
    def setUp(self):
        """Set up controller and truck"""
        LogiMaster.reset_instance()
        self.controller = get_warehouse_controller("test_stack.db")
        self.controller.db.clear_all_data()
        self.controller.add_truck("TRUCK-001", 1000, "Test Destination")
    
    def test_lifo_rollback(self):
        """Test LIFO rollback order"""
        packages = [
            Package("P1", 100, "NY"),
            Package("P2", 150, "NY"),
            Package("P3", 200, "NY"),
        ]
        
        # Load packages
        for pkg in packages:
            self.controller.loading_stack.append(pkg)
        
        # Rollback 2 packages (should be P3, P2)
        unloaded = []
        for _ in range(2):
            if self.controller.loading_stack:
                unloaded.append(self.controller.loading_stack.pop())
        
        self.assertEqual(len(unloaded), 2)
        self.assertEqual(unloaded[0].tracking_id, "P3")  # Last in
        self.assertEqual(unloaded[1].tracking_id, "P2")  # First out
    
    def tearDown(self):
        """Clean up"""
        if os.path.exists("test_stack.db"):
            os.remove("test_stack.db")


class TestDatabase(unittest.TestCase):
    """Test Database Operations"""
    
    def setUp(self):
        """Create test database"""
        self.db = DatabaseManager("test_db.db")
        self.db.clear_all_data()
    
    def test_insert_bin(self):
        """Test bin insertion"""
        result = self.db.insert_bin(1, 100, "A-01")
        self.assertTrue(result)
        
        # Cannot insert duplicate
        result = self.db.insert_bin(1, 100, "A-01")
        self.assertFalse(result)
    
    def test_load_bins(self):
        """Test loading bins"""
        self.db.insert_bin(1, 100, "A-01")
        self.db.insert_bin(2, 200, "A-02")
        
        bins = self.db.load_bins()
        self.assertEqual(len(bins), 2)
        # Should be sorted by capacity
        self.assertEqual(bins[0]['capacity'], 100)
        self.assertEqual(bins[1]['capacity'], 200)
    
    def test_shipment_log(self):
        """Test audit logging"""
        self.db.insert_package("PKG-001", 50, "NY")
        
        result = self.db.log_shipment(
            tracking_id="PKG-001",
            status="ARRIVED",
            action="PLACED_ON_CONVEYOR",
            package_size=50,
            destination="NY"
        )
        
        self.assertTrue(result)
        
        # Get history
        history = self.db.get_package_history("PKG-001")
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]['status'], "ARRIVED")
    
    def tearDown(self):
        """Clean up"""
        if os.path.exists("test_db.db"):
            os.remove("test_db.db")


def run_tests():
    """Run all unit tests"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestSingletonPattern))
    suite.addTests(loader.loadTestsFromTestCase(TestStorageUnit))
    suite.addTests(loader.loadTestsFromTestCase(TestPackage))
    suite.addTests(loader.loadTestsFromTestCase(TestBinarySearch))
    suite.addTests(loader.loadTestsFromTestCase(TestBacktracking))
    suite.addTests(loader.loadTestsFromTestCase(TestConveyorBelt))
    suite.addTests(loader.loadTestsFromTestCase(TestLoadingStack))
    suite.addTests(loader.loadTestsFromTestCase(TestDatabase))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    
    if result.wasSuccessful():
        print("\n[OK] ALL TESTS PASSED!")
    else:
        print("\n[X] SOME TESTS FAILED")
    
    return result.wasSuccessful()


if __name__ == "__main__":
    run_tests()
